# Backup and restore

The separate `backup-netbird.yaml` and `restore-netbird.yaml` playbooks handle
the NetBird installation files, the `netbird-server` data volume, and the local
PAT file. The backup stops the Compose stack briefly so its SQLite
data is copied consistently, then uploads a timestamped archive and SHA-256
checksum to S3-compatible storage. The archive is also kept locally under
`/var/backups/netbird` with root-only permissions.

Install AWS CLI v2 on the management server. The backup and restore playbooks
read these values from the Vault KV v2 config record
`upcloud/se-dev/infra/netbird/config`:

- `NETBIRD_BACKUP_S3_ENDPOINT`
- `NETBIRD_BACKUP_S3_REGION`
- `NETBIRD_BACKUP_S3_BUCKET`
- `NETBIRD_BACKUP_S3_PREFIX` (optional; defaults to `netbird`)
- `NETBIRD_BACKUP_S3_ACCESS_KEY`
- `NETBIRD_BACKUP_S3_SECRET_KEY`

Configure the bucket separately with private access, encryption, versioning,
and an appropriate retention policy. The backup contains credentials and
database encryption keys; do not commit it or expose it publicly.

Run a backup from the repository root with the Vault config AppRole available
in the environment:

```bash
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET \
  ansible-playbook -i ansible/inventory/hosts.yml \
  ansible/playbooks/management-server/backup-restore/backup-netbird.yaml
```

For restore, prepare a clean host with Docker and Docker Compose. Run
`install-prerequisites.yaml` first, but do not run the full management playbook
or initialize a fresh NetBird instance. Set `NETBIRD_RESTORE_S3_KEY` for this
run to the exact archive object key, including its prefix; this per-restore
selection is intentionally not kept as a persistent Vault setting. Then
explicitly confirm:

```bash
export NETBIRD_RESTORE_S3_KEY="netbird/netbird-<timestamp>.tar.gz"
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_RESTORE_S3_KEY \
  ansible-playbook -i ansible/inventory/hosts.yml \
  -e netbird_restore_confirm=true \
  ansible/playbooks/management-server/backup-restore/restore-netbird.yaml
```

Restore refuses a host with an existing NetBird installation, credentials,
container, or Docker volume. After startup, point the existing NetBird domain
to the restored server and verify peers and users. If the Management database
uses external PostgreSQL, back it up separately; these playbooks cover the
project's default SQLite volume.

See NetBird's [backup guide](https://docs.netbird.io/selfhosted/maintenance/backup)
for details on the files and data volumes to preserve.

## Future: Migrate to a new NetBird version

The planned version change is a blue/green migration to a new management host,
not an in-place upgrade. This is not automated yet: the current restore
playbook restores the Compose files from the backup and does not select a new
image version.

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

Back up and restore an external PostgreSQL database separately.

## Future: Local backup retention

The backup playbook currently keeps every local archive under
`/var/backups/netbird`; it does not prune old backups. Add a configurable
retention policy and disk-space monitoring before relying on repeated scheduled
backups. Prune local archives only after the S3 upload and checksum upload both
succeed, and test that the policy never removes the newest usable backup.
