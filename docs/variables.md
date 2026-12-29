# Variables and Vault

The playbooks read deployment settings from HashiCorp Vault KV v2. They
authenticate with AppRole credentials supplied by the process running Ansible;
those AppRole credentials must not be stored in the Vault record they unlock.

## Vault records

### NetBird configuration

The config record is `upcloud/se-dev/infra/netbird/config`. Field names match
the uppercase environment-variable names used by the earlier interface.

| Field | Classification | Notes |
| --- | --- | --- |
| `NETBIRD_DOMAIN` | Configuration | Public NetBird DNS name. |
| `NETBIRD_ADMIN_EMAIL` | Configuration / personal data | Initial owner email. |
| `NETBIRD_ADMIN_NAME` | Configuration / personal data | Initial owner name. |
| `NETBIRD_ADMIN_PASSWORD` | Secret | Used only for first-time bootstrap. |
| `NETBIRD_LETSENCRYPT_EMAIL` | Configuration / personal data | Certificate contact address. |
| `NETBIRD_VERSION` | Pinned configuration | Keep aligned with the installer checksum. |
| `NETBIRD_INSTALLER_CHECKSUM` | Integrity value | SHA-256 checksum matching `NETBIRD_VERSION`. |
| `NETBIRD_ENTRA_TENANT_ID` | Identifier | Entra tenant ID. |
| `NETBIRD_ENTRA_CLIENT_ID` | Identifier | Entra application client ID. |
| `NETBIRD_ENTRA_CLIENT_SECRET` | Secret | Entra application credential. |
| `NETBIRD_BACKUP_S3_ENDPOINT` | Configuration | S3-compatible endpoint. |
| `NETBIRD_BACKUP_S3_REGION` | Configuration | S3 region. |
| `NETBIRD_BACKUP_S3_BUCKET` | Configuration | Backup bucket. |
| `NETBIRD_BACKUP_S3_PREFIX` | Configuration | Optional; defaults to `netbird`. |
| `NETBIRD_BACKUP_S3_ACCESS_KEY` | Secret | S3 access key. |
| `NETBIRD_BACKUP_S3_SECRET_KEY` | Secret | S3 secret key. |

`NETBIRD_RESTORE_S3_KEY` is deliberately not stored in this record. Supply it
for each restore so a stale value cannot select the wrong backup.

### NetBird PAT

The PAT record is `upcloud/se-dev/infra/netbird/pat`, with the generated token
stored in the `ACCESS-TOKEN` field. On an existing server, seed this field with
the current PAT before switching to Vault reads. For a new deployment, the
record can contain `[placeholder for PAT]`; Ansible replaces only that
placeholder with the PAT returned by `/api/setup`, using a Vault version check.
It refuses to overwrite any other existing PAT. A root-only local copy is
retained for backup compatibility.

### Route-peer setup keys

The management playbook writes one record per peer under
`upcloud/se-dev/infra/netbird/route-peer-setup-keys/<peer-name>`. Each record
contains `ROUTE_PEER_SETUP_KEY` and `CREATED_AT`. Keys are one-off and expire
after 24 hours; management replaces them after 23 hours, and enrollment
permanently deletes the peer's Vault record.

## AppRole credentials and access

These are environment variables for the Ansible controller, not values in the
config record:

| Environment variable | Purpose |
| --- | --- |
| `VAULT_APPROLE_ID` | AppRole ID with read access to the config record. |
| `VAULT_APPROLE_SECRET` | Secret ID for the config AppRole. |
| `NETBIRD_APPROLE_ID` | AppRole ID for PAT and route-peer key operations. |
| `NETBIRD_APPROLE_SECRET` | Secret ID for the PAT/key AppRole. |

Keep the roles path-scoped. The config role needs `read` on the config data
path. The PAT/key role needs to read the PAT, create it during initial
bootstrap, inspect its metadata, and read/create/update the per-peer setup-key
data plus read/delete its metadata. It also needs `update` on
`sys/capabilities-self` for the capability check before PAT bootstrap. If the
same role is used for both purposes, grant only the combined paths required
by these tasks.

The Vault URL, namespace, KV mount, and record paths are non-secret Ansible
configuration in
[`ansible/inventory/group_vars/all.yml`](../ansible/inventory/group_vars/all.yml).

## Other runtime inputs

| Environment variable | Purpose |
| --- | --- |
| `NETBIRD_ROUTE_PEER_NAME` | Selects which configured peer's Vault setup key to consume. |
| `NETBIRD_RESTORE_S3_KEY` | Exact S3 backup object key for one restore run. |
| `HOME` | Controller path used for the local PAT copy and backup credentials directory. |

AWS CLI task environment values (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
`AWS_DEFAULT_REGION`, and `AWS_EC2_METADATA_DISABLED`) are populated from the
Vault config fields during the run.

## NetBird desired-state configuration

These variables describe resources managed in NetBird. They are defined under
[`ansible/configuration/`](../ansible/configuration/):

- Account and access control: `netbird_settings`, `netbird_groups`,
  `netbird_posture_checks`, `netbird_policies`, `netbird_users`
- Networks and setup keys: `netbird_networks`, `netbird_setup_keys`,
  `netbird_route_peer_names`
- DNS: `netbird_dns_disabled_management_groups`,
  `netbird_dns_nameserver_groups`, `netbird_dns_zones`
- Services: `netbird_services`, `netbird_service_domains`
- Agent Network: `netbird_an_settings`, `netbird_an_providers`,
  `netbird_an_guardrails`, `netbird_an_policies`,
  `netbird_an_budget_rules`
- Identity provider: `netbird_identity_providers`

These are generally ordinary configuration, not secrets. `netbird_users` may
contain names and email addresses, so consider your organization's rules for
personal data. Entra credentials are loaded from the Vault config record.

## Other playbook variables

These are operational values and are not normally Vault secrets:

- Ansible and behavior: `ansible_connection`,
  `ansible_python_interpreter`, `commit`, `strict`,
  `netbird_restore_confirm`
- Installation: `netbird_release`, `netbird_install_dir`,
  `netbird_install_marker`, `netbird_installer_path`,
  `netbird_compose_override_file`, `netbird_setup_marker`
- API and local credentials: `netbird_api_url`, `netbird_pat_file`,
  `netbird_credentials_dir`
- Backup and restore: `netbird_backup_filename`,
  `netbird_backup_local_dir`, `netbird_backup_s3_object`
- Route-peer setup: `netbird_management_url`,
  `route_peer_setup_keys_config`
- Docker APT settings: `docker_apt_key_path`, `docker_apt_key_url`,
  `docker_apt_repository`, `docker_packages`
- Docker RPM settings: `docker_rpm_repository_path`,
  `docker_rpm_repository_url`
- NetBird APT settings: `netbird_apt_deb822_source_path`,
  `netbird_apt_key_armor_path`, `netbird_apt_key_path`,
  `netbird_apt_key_url`, `netbird_apt_source_path`
- Other paths: `config_dir`, `configuration_dir`, `entra_config_file`

## Runtime-only Ansible values

Registered task results and facts exist only during a playbook run. They are
not inputs to create in Vault. Treat registered results or facts containing a
PAT or setup key as secrets and keep them out of logs:

- PAT-related: `netbird_setup`, `netbird_api_token`,
  `netbird_vault_netbird_token`, `netbird_vault_pat`,
  `netbird_vault_config`, `netbird_vault_config_login`,
  `netbird_vault_pat_capabilities`
- Route-peer setup keys: `netbird_route_peer_vault_key`,
  `netbird_route_peer_vault_key_metadata`,
  `netbird_new_route_peer_setup_key`, `netbird_route_peer_setup_key`
- Other registered results: `cloud_init_check`, `docker_apt_update`,
  `docker_architecture`, `netbird_admin_pat`, `netbird_api`,
  `netbird_apt_key_download`, `netbird_apt_keyring_status`,
  `netbird_apt_pinned_package`, `netbird_backup_archive`,
  `netbird_backup_temp`, `netbird_client_status_command`,
  `netbird_compose_apply`, `netbird_compose_file`, `netbird_config_groups`,
  `netbird_dns_lookup`, `netbird_existing_containers`,
  `netbird_existing_credentials`, `netbird_existing_install_dir`,
  `netbird_existing_volumes`, `netbird_install`,
  `netbird_restore_archive`, `netbird_restore_contents`,
  `netbird_restore_expected_checksum`, `netbird_restore_temp`,
  `netbird_route_peer_status`, `netbird_setup_complete`,
  `route_peer_group`

Other `set_fact` values include `netbird_client_status`,
`netbird_current_management_url`, `netbird_expected_management_url`,
`route_peer_names`, `netbird_route_peer_key_needs_rotation`, and
`netbird_vault_config_loaded`.
