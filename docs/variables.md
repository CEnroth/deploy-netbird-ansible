# Ansible variables and Vault inventory

This document lists the custom variables defined or consumed by this
repository's playbooks and configuration. It excludes Ansible built-ins,
collection-internal variables, and the generic loop variable `item`.

The project does not yet read secrets from HashiCorp Vault. Some values are
currently supplied through environment variables, and the NetBird PAT and
route-peer setup keys are stored in local files.

## Recommended Vault contents

| Secret | Current variable or source | Notes |
| --- | --- | --- |
| Initial admin password | `NETBIRD_ADMIN_PASSWORD` → `netbird_admin_password` | Used for first-time bootstrap. |
| NetBird admin PAT | `netbird_pat` → `netbird_api_token`; `~/.config/netbird/admin.pat` | Created by bootstrap, then read from the local file for API calls. |
| Entra client secret | `NETBIRD_ENTRA_CLIENT_SECRET` → `netbird_identity_providers[0].client_secret` | A credential. |
| S3 access and secret keys | `NETBIRD_BACKUP_S3_ACCESS_KEY`, `NETBIRD_BACKUP_S3_SECRET_KEY` → `netbird_backup_s3_access_key`, `netbird_backup_s3_secret_key` | Passed to AWS CLI as `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`. |
| Route-peer setup keys | `ROUTE_PEER_SETUP_KEY` → `netbird_route_peer_setup_key`; generated `*-setup.key` files | Short-lived credentials; currently valid for 24 hours. |
| Optional AI provider API key | `vault_openai_api_key` | Example only; commented out in configuration. |
| Optional service password or PIN | `vault_service_password`, `vault_service_pin` | Examples only; commented out in configuration. |

The optional AI and service credentials are documented in
[`agent_network.yml`](../ansible/configuration/agent_network.yml) and
[`services.yml`](../ansible/configuration/services.yml); they are not active
settings.

The runtime results `netbird_setup`, `netbird_pat`, and
`route_peer_setup_keys` can contain newly issued PATs or setup-key values.
They must remain protected from logs as well as being stored securely.

## Environment variables

| Environment variable | Used as | Vault classification |
| --- | --- | --- |
| `NETBIRD_DOMAIN` | `netbird_domain` | Non-secret deployment configuration |
| `NETBIRD_ADMIN_EMAIL` | `netbird_admin_email` | Non-secret deployment configuration |
| `NETBIRD_ADMIN_NAME` | `netbird_admin_name` | Non-secret deployment configuration |
| `NETBIRD_LETSENCRYPT_EMAIL` | `netbird_letsencrypt_email` | Non-secret deployment configuration |
| `NETBIRD_VERSION` | `netbird_version` | Non-secret deployment configuration |
| `NETBIRD_INSTALLER_CHECKSUM` | `netbird_installer_checksum` | Non-secret integrity value; must match the selected release |
| `NETBIRD_ADMIN_PASSWORD` | `netbird_admin_password` | Secret |
| `NETBIRD_ENTRA_TENANT_ID` | `netbird_identity_providers[0].tenant_id` | Identifier; not normally secret |
| `NETBIRD_ENTRA_CLIENT_ID` | `netbird_identity_providers[0].client_id` | Identifier; not normally secret |
| `NETBIRD_ENTRA_CLIENT_SECRET` | `netbird_identity_providers[0].client_secret` | Secret |
| `NETBIRD_BACKUP_S3_ENDPOINT` | `netbird_backup_s3_endpoint` | Configuration; may reveal infrastructure details |
| `NETBIRD_BACKUP_S3_REGION` | `netbird_backup_s3_region` | Configuration |
| `NETBIRD_BACKUP_S3_BUCKET` | `netbird_backup_s3_bucket` | Configuration |
| `NETBIRD_BACKUP_S3_PREFIX` | `netbird_backup_s3_prefix` | Configuration; defaults to `netbird` |
| `NETBIRD_BACKUP_S3_ACCESS_KEY` | `netbird_backup_s3_access_key` | Secret |
| `NETBIRD_BACKUP_S3_SECRET_KEY` | `netbird_backup_s3_secret_key` | Secret |
| `NETBIRD_RESTORE_S3_KEY` | `netbird_restore_s3_key` | Backup object path; sensitive metadata, but not a credential |
| `ROUTE_PEER_SETUP_KEY` | `netbird_route_peer_setup_key` | Secret, expires after 24 hours |
| `HOME` | Credentials directory and PAT file path | System-provided path; not a secret |

## Deployment environment variables

The inventory maps these environment variables to Ansible names in
[`ansible/inventory/group_vars/all.yml`](../ansible/inventory/group_vars/all.yml):

These values are configuration, not credentials. Export them in the shell
running Ansible and preserve them through `sudo`. The version and checksum
must remain aligned.

## NetBird desired-state configuration

These variables describe the resources managed in NetBird. They are defined
under [`ansible/configuration/`](../ansible/configuration/):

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
personal data. The Entra identity-provider configuration references its
credentials through environment variables.

## Other playbook variables

These are paths, package/repository settings, derived URLs, flags, and other
operational values. They are not normally Vault secrets.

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
  `route_peer_setup_keys_config`, `route_peer_setup_keys_ttl_marker`
- Docker APT settings: `docker_apt_key_path`, `docker_apt_key_url`,
  `docker_apt_repository`, `docker_packages`
- Docker RPM settings: `docker_rpm_repository_path`,
  `docker_rpm_repository_url`
- NetBird APT settings: `netbird_apt_deb822_source_path`,
  `netbird_apt_key_armor_path`, `netbird_apt_key_path`,
  `netbird_apt_key_url`, `netbird_apt_source_path`
- Other paths: `config_dir`, `configuration_dir`, `entra_config_file`,
  `netbird_admin_email`, `netbird_admin_name`

The deployment and environment-derived variables are listed in the sections
above. Secret aliases such as `netbird_admin_password`,
`netbird_backup_s3_access_key`, `netbird_backup_s3_secret_key`,
`netbird_route_peer_setup_key`, and `netbird_api_token` should use the Vault
values rather than being duplicated as separate secrets.

## Environment passed to commands

These names are task-process environment variables, not additional Vault
values. Where applicable, they are populated from the variables above:

- AWS CLI: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`,
  `AWS_DEFAULT_REGION`, `AWS_EC2_METADATA_DISABLED`
- NetBird installer: `NETBIRD_DOMAIN`, `NETBIRD_LETSENCRYPT_EMAIL`,
  `NETBIRD_NON_INTERACTIVE`
- Docker Compose: `COMPOSE_FILE`

## Runtime-only Ansible variables

These are registered task results or `set_fact` values. They exist only during
a playbook run and should not be stored in Vault. The PAT value `netbird_pat`
is sensitive despite being runtime-only.

**Registered results:**

`cloud_init_check`, `docker_apt_update`, `docker_architecture`,
`netbird_admin_pat`, `netbird_api`, `netbird_apt_key_download`,
`netbird_apt_keyring_status`, `netbird_apt_pinned_package`,
`netbird_apt_update`, `netbird_backup_archive`, `netbird_backup_temp`,
`netbird_client_status_command`, `netbird_compose_apply`,
`netbird_compose_file`, `netbird_config_groups`, `netbird_dns_lookup`,
`netbird_existing_containers`, `netbird_existing_credentials`,
`netbird_existing_install_dir`, `netbird_existing_volumes`, `netbird_install`,
`netbird_pat_status`, `netbird_restore_archive`, `netbird_restore_contents`,
`netbird_restore_expected_checksum`, `netbird_restore_temp`,
`netbird_route_peer_setup_key_temp`, `netbird_route_peer_status`,
`netbird_setup`, `netbird_setup_complete`, `route_peer_group`,
`route_peer_setup_key_files`, `route_peer_setup_keys`,
`route_peer_setup_keys_ttl_migration`

**Values created with `set_fact`:**

`_declared_group_names`, `_declared_route_peer_key_names`,
`_expected_route_peer_key_names`, `_netbird_group_ids_by_name`,
`_netbird_preview_group_names`, `_network_group_references`,
`_setup_key_group_references`, `netbird_client_status`,
`netbird_current_management_url`, `netbird_expected_management_url`,
`netbird_pat`, `route_peer_names`, `route_peer_names_missing`
