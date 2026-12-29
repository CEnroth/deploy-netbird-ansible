# Ansible-Pull

The management playbook installs NetBird, configures its tenant, and creates
the two route-peer setup keys if their files do not already exist. Entra ID is
optional; run
`ansible/playbooks/management-server/configure-entra-id.yaml` separately if
you use it.

Example using Ansible-Pull on the management server:

```bash
sudo env \
  NETBIRD_ADMIN_PASSWORD="$NETBIRD_ADMIN_PASSWORD" \
  ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git \
  -C main -i localhost, \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml
```

An alternative inventory can use a stable management-server name:

```bash
ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git \
  -C main -i netbird-mgmt-server, \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml
```

Ensure secrets are available securely to the `ansible-pull` process. Do not
put passwords or PATs in the repository or command-line arguments.
