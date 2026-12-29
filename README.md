# deploy-netbird-ansible

Deploy a self-hosted NetBird management server and route peers with Ansible.

## Quick start

Management server OS: Ubuntu 26.04 or Rocky Linux 10. Requires `ansible-core`
2.15 or newer. Run these commands from the repository root:

Before the first run, add the required values to the Vault KV v2 config record
at `upcloud/se-dev/infra/netbird/config`. The field names are listed in
[VARIABLES.md](docs/VARIABLES.md). The version and installer checksum must
match.

```bash
read -rp "Vault config AppRole ID: " VAULT_APPROLE_ID
read -rsp "Vault config AppRole Secret ID: " VAULT_APPROLE_SECRET
printf '\n'
read -rp "Vault NetBird AppRole ID: " NETBIRD_APPROLE_ID
read -rsp "Vault NetBird AppRole Secret ID: " NETBIRD_APPROLE_SECRET
printf '\n'
export VAULT_APPROLE_ID VAULT_APPROLE_SECRET NETBIRD_APPROLE_ID NETBIRD_APPROLE_SECRET

sudo ansible-galaxy collection install -r ansible/requirements.yml --no-deps
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_APPROLE_ID,NETBIRD_APPROLE_SECRET ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml

unset VAULT_APPROLE_SECRET NETBIRD_APPROLE_SECRET
```

`VAULT_APPROLE_*` reads the configuration record. `NETBIRD_APPROLE_*` reads
and writes the PAT and route-peer setup-key records. Keep both AppRoles scoped
to only the paths they need.

## Guides

- [Management server and configuration](docs/management-server.md)
- [Route-peer enrollment](docs/route-peer.md)
- [Backup and restore](docs/backup-restore.md)
- [Microsoft Entra ID](docs/entra-id.md)
- [Variables and Vault inventory](docs/VARIABLES.md)
- [CI checks](docs/ci.md)
- [Configuration file map and templates](ansible/configuration/README.md)
