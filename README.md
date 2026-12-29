# deploy-netbird-ansible
Deploy Netbird via Ansible

## Manual
```bash
export NETBIRD_ADMIN_PASSWORD="my_secret_password"
cd ~
git clone https://github.com/CEnroth/deploy-netbird-ansible.git
cd deploy-netbird-ansible

sudo ansible-galaxy collection install -r ansible/requirements.yml

sudo env \
  NETBIRD_ADMIN_PASSWORD="$NETBIRD_ADMIN_PASSWORD" \
  ANSIBLE_STDOUT_CALLBACK=default \
  ansible-playbook -i localhost, -c local \
  -e ansible_python_interpreter=/usr/bin/python3 -vv \
  ansible/playbooks/management-server/management.yaml

```

## CI validation

The management-server prerequisite playbook supports Ubuntu 26.04 and Rocky
Linux 10. It configures Docker's APT repository on Ubuntu and the official
Docker RHEL repository using DNF5 on Rocky; Rocky requires ansible-core 2.15
or newer.

GitHub Actions runs YAML and Ansible linting, syntax-checks every playbook,
expands the management and route-peer playbooks, and runs an offline Ansible
test for configuration loading and group/key references. It does not apply
changes to a NetBird server or install packages on a route-peer host.

## Backup and restore

The separate `backup-netbird.yaml` and `restore-netbird.yaml` playbooks handle
the NetBird installation files, the `netbird-server` data volume, and the local
PAT/setup-key files. The backup stops the Compose stack briefly so its SQLite
data is copied consistently, then uploads a timestamped archive and SHA-256
checksum to S3-compatible storage. The archive is also kept locally under
`/var/backups/netbird` with root-only permissions.

Install AWS CLI v2 on the management server. Provide these values through the
environment (later they can be populated from HashiCorp Vault):

- `NETBIRD_BACKUP_S3_ENDPOINT`
- `NETBIRD_BACKUP_S3_REGION`
- `NETBIRD_BACKUP_S3_BUCKET`
- `NETBIRD_BACKUP_S3_PREFIX` (optional; defaults to `netbird`)
- `NETBIRD_BACKUP_S3_ACCESS_KEY`
- `NETBIRD_BACKUP_S3_SECRET_KEY`

Configure the bucket separately with private access, encryption, versioning,
and an appropriate retention policy. The backup contains credentials and
database encryption keys; do not commit it or expose it publicly.

Run a backup with:

```bash
sudo --preserve-env=NETBIRD_BACKUP_S3_ENDPOINT,NETBIRD_BACKUP_S3_REGION,NETBIRD_BACKUP_S3_BUCKET,NETBIRD_BACKUP_S3_PREFIX,NETBIRD_BACKUP_S3_ACCESS_KEY,NETBIRD_BACKUP_S3_SECRET_KEY \
  ansible-playbook -i localhost, -c local \
  ansible/playbooks/management-server/backup-restore/backup-netbird.yaml
```

For restore, prepare a clean host with Docker and Docker Compose, set
`NETBIRD_RESTORE_S3_KEY` to the exact archive object key (including the
prefix), and explicitly confirm the operation:

```bash
sudo --preserve-env=NETBIRD_BACKUP_S3_ENDPOINT,NETBIRD_BACKUP_S3_REGION,NETBIRD_BACKUP_S3_BUCKET,NETBIRD_BACKUP_S3_ACCESS_KEY,NETBIRD_BACKUP_S3_SECRET_KEY,NETBIRD_RESTORE_S3_KEY \
  ansible-playbook -i localhost, -c local \
  -e netbird_restore_confirm=true \
  ansible/playbooks/management-server/backup-restore/restore-netbird.yaml
```

Restore refuses a host with an existing NetBird Compose file, container, or
Docker volume. Run `install-prerequisites.yaml` first, but do not run the full
management playbook or initialize a fresh NetBird instance before restoring.
Point the existing NetBird domain to the restored server and verify peers and
users after startup. If the Management database is moved to external PostgreSQL,
back it up separately; this procedure covers the project's default SQLite
volume.

## Future: Migrate to a new NetBird version

The planned version change is a blue/green migration to a new management host,
not an in-place upgrade. This procedure is not automated yet: the current
restore playbook restores the Compose files from the backup and does not select
a new image version.

1. Review the [NetBird release notes](https://github.com/netbirdio/netbird/releases)
   and the [self-hosted upgrade guide](https://docs.netbird.io/selfhosted/maintenance/upgrade)
   for supported database migration paths. Pin the target server, dashboard,
   and optional proxy image versions.
2. Prepare a clean host with a supported OS and Docker. Create the Compose
   configuration for the target version without exposing the new instance.
3. Test a restore from a recent backup on the isolated target. Do not let the
   old and new servers serve the same public domain at the same time.
4. During the cutover window, stop the old NetBird stack and take a final
   backup. Restore its database, configuration, and required secrets onto the
   new host, using the target version's Compose configuration.
5. Start the new stack and verify sign-in, users, policies, peers, setup keys,
   and connectivity. Then point the existing NetBird domain to the new host.
6. Keep the old host and its data intact but stopped until the new environment
   is confirmed healthy. If the new server has accepted changes, a rollback
   also needs a plan to preserve those changes; switching DNS alone can lose
   them.

Backups of an external PostgreSQL database must be taken and restored
separately. See the [NetBird backup guide](https://docs.netbird.io/selfhosted/maintenance/backup).

The management playbook creates one one-off setup key per configured route-peer
and saves it beside the NetBird PAT, for example
`~/.config/netbird/route-peer-01-setup.key` and
`~/.config/netbird/route-peer-02-setup.key`. The files are restricted to root
(mode `0600`); keep them secret. If a key file already exists, management
preserves that key. Remove only the corresponding file and rerun management to
rotate that route-peer's key.

To enroll a separate Debian/Ubuntu route-peer machine, export the key on that
machine and run the following from the repository root. The playbook passes it
to NetBird through a temporary root-only file and removes the file afterward:

```bash
read -rsp "NetBird route-peer setup key: " ROUTE_PEER_SETUP_KEY
printf '\n'
export ROUTE_PEER_SETUP_KEY

sudo --preserve-env=ROUTE_PEER_SETUP_KEY ansible-playbook \
  -i localhost, -c local \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/route-peer-server/route-peer.yaml

unset ROUTE_PEER_SETUP_KEY
```

The playbook installs the NetBird client, enables IPv4 forwarding, and connects
it to `https://vpn.ace.enroth.nu:443`. The one-off setup key assigns the peer
to the `develop-route-peers` group.

The configuration playbook applies resources by default. To preview changes
without applying them, run it with `-e commit=false`.
Strict mode is enabled: resources managed by the configure role that are not
declared in `ansible/configuration` may be removed. Keep the YAML complete and
review the preview before applying changes.
No sample users or access policies are active by default. Add real user and
policy entries from the templates before applying; creating users may send
invitations. User groups are auto-assigned to peers enrolled by each user.
See [ansible/configuration/README.md](ansible/configuration/README.md) for the
complete configuration file map and commented templates. The two route-peer
names are declared in `ansible/configuration/setup_keys.yml` and are shared
with the key-generation playbook.

Microsoft Entra ID is optional and configured separately with
`management-server/configure-entra-id.yaml` (OIDC, not SCIM). To run it as part of
`management.yaml`, uncomment the optional import at the bottom of that
playbook. For the Entra app registration, use this Web redirect URI:

```text
https://vpn.ace.enroth.nu/oauth2/callback/
```

NetBird generates the connector ID when the provider is created. Replace
`<connector-id>` with the generated value; the exact URI is also shown in
NetBird under **Settings → Identity Providers**. The optional logout redirect
URI is:

```text
https://vpn.ace.enroth.nu/oauth2/logout/callback
```

Find the Entra application values in **Microsoft Entra admin center**:

- `NETBIRD_ENTRA_CLIENT_ID`: **Identity → Applications → App registrations**,
  select the NetBird app, then copy **Application (client) ID** from
  **Overview**.
- `NETBIRD_ENTRA_CLIENT_SECRET`: In that app, go to
  **Certificates & secrets → Client secrets → New client secret**. Copy the
  secret's **Value**, not its **Secret ID**. The Value is shown only once;
  store it securely.

Set the Entra tenant ID, application client ID, and client secret in the
environment; do not commit the secret:

```bash
export NETBIRD_ENTRA_TENANT_ID="your-tenant-id"
export NETBIRD_ENTRA_CLIENT_ID="your-application-client-id"
export NETBIRD_ENTRA_CLIENT_SECRET="your-client-secret"

sudo env \
  NETBIRD_ENTRA_TENANT_ID="$NETBIRD_ENTRA_TENANT_ID" \
  NETBIRD_ENTRA_CLIENT_ID="$NETBIRD_ENTRA_CLIENT_ID" \
  NETBIRD_ENTRA_CLIENT_SECRET="$NETBIRD_ENTRA_CLIENT_SECRET" \
  ansible-playbook -i localhost, -c local \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/configure-entra-id.yaml
```

The provider issuer is built as
`https://login.microsoftonline.com/<tenant-id>/v2.0`. The client secret is
not logged; set `update_client_secret: always` in
`ansible/configuration/identity_providers/entra.yml` for a one-time secret
rotation after the provider already exists.


## Ansible-Pull

The management playbook installs NetBird, configures its tenant, and creates
the two route-peer setup keys if their files do not already exist. Entra ID is
optional; run `ansible/playbooks/management-server/configure-entra-id.yaml`
separately if you use it.

```bash
#ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i netbird-mgmt-server, -e ansible_python_interpreter=/usr/bin/python3.14 ansible/playbooks/management-server/management.yaml
sudo -E ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 ansible/playbooks/management-server/management.yaml
sudo env \
  NETBIRD_ADMIN_PASSWORD="$NETBIRD_ADMIN_PASSWORD" \
  ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git \
  -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml

```

## Route-Peer

```bash
export ROUTE_PEER_SETUP_KEY="CD1FDD96-A9FF-42E9-AE1F-962C41B5C197"

cd ~
git clone https://github.com/CEnroth/deploy-netbird-ansible.git
cd deploy-netbird-ansible

ANSIBLE_STDOUT_CALLBACK=default ansible-playbook -i localhost, -c local -e ansible_python_interpreter=/usr/bin/python3 -vv ansible/playbooks/route-peer-server/route-peer.yaml
```

## Exporter

```bash
docker run --rm \
  --user 0:0 \
  --network container:netbird-server \
  -e NETBIRD_PAT="$NETBIRD_PAT" \
  -v "$PWD:/work" \
  python:3.12-slim \
  sh -c "pip install --quiet PyYAML && python /work/export-netbird.py"
  ```
