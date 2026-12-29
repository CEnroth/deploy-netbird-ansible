# deploy-netbird-ansible

Deploy a self-hosted NetBird management server and route peers with Ansible.

## Quick start

Management server OS: Ubuntu 26.04 or Rocky Linux 10. Requires `ansible-core`
2.15 or newer. Run these commands from the repository root:

Before the first run, set the deployment environment variables. Replace the
example domain and email values with your own:

```bash
export NETBIRD_DOMAIN="vpn.example.com"
export NETBIRD_ADMIN_EMAIL="admin@example.com"
export NETBIRD_ADMIN_NAME="NetBird Administrator"
export NETBIRD_LETSENCRYPT_EMAIL="admin@example.com"
export NETBIRD_VERSION="0.86.0"
export NETBIRD_INSTALLER_CHECKSUM="sha256:4adf89892b2806521f36ea20cf985d04695314d6a5a7b2112253db90dee28b11"

read -rsp "Initial NetBird admin password: " NETBIRD_ADMIN_PASSWORD
printf '\n'
export NETBIRD_ADMIN_PASSWORD

sudo ansible-galaxy collection install -r ansible/requirements.yml
sudo --preserve-env=NETBIRD_DOMAIN,NETBIRD_ADMIN_EMAIL,NETBIRD_ADMIN_NAME,NETBIRD_LETSENCRYPT_EMAIL,NETBIRD_VERSION,NETBIRD_INSTALLER_CHECKSUM,NETBIRD_ADMIN_PASSWORD ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml

unset NETBIRD_ADMIN_PASSWORD
```

The checksum must match the selected NetBird installer release. Non-secret
deployment values are supplied this way now so a future Vault integration can
inject them without changing the playbooks.

## Guides

- [Management server and configuration](docs/management-server.md)
- [Route-peer enrollment](docs/route-peer.md)
- [Backup and restore](docs/backup-restore.md)
- [Microsoft Entra ID](docs/entra-id.md)
- [Variables and Vault inventory](docs/VARIABLES.md)
- [CI checks](docs/ci.md)
- [Configuration file map and templates](ansible/configuration/README.md)
