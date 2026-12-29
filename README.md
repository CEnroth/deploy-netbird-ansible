# deploy-netbird-ansible

Deploy a self-hosted NetBird management server and route peers with Ansible.

## Quick start

Management server OS: Ubuntu 26.04 or Rocky Linux 10. Requires `ansible-core`
2.15 or newer. Run these commands from the repository root:

Before the first run, edit `ansible/inventory/group_vars/all.yml` and replace
the example domain and email values. Secrets are still supplied through the
environment; moving them to Vault is a future task.

```bash
read -rsp "Initial NetBird admin password: " NETBIRD_ADMIN_PASSWORD
printf '\n'
export NETBIRD_ADMIN_PASSWORD

sudo ansible-galaxy collection install -r ansible/requirements.yml
sudo --preserve-env=NETBIRD_ADMIN_PASSWORD ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml

unset NETBIRD_ADMIN_PASSWORD
```

## Guides

- [Management server and configuration](docs/management-server.md)
- [Route-peer enrollment](docs/route-peer.md)
- [Backup and restore](docs/backup-restore.md)
- [Microsoft Entra ID](docs/entra-id.md)
- [Variables and Vault inventory](docs/VARIABLES.md)
- [CI checks](docs/ci.md)
- [Configuration file map and templates](ansible/configuration/README.md)
