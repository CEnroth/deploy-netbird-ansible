# deploy-netbird-ansible
Deploy Netbird via Ansible

## Manual
```bash
export NETBIRD_ADMIN_PASSWORD="my_secret_password"
cd ~
git clone https://github.com/CEnroth/deploy-netbird-ansible.git
cd deploy-netbird-ansible

sudo ansible-galaxy collection install -r ansible/requirements.yml

ANSIBLE_STDOUT_CALLBACK=default ansible-playbook -i localhost, -c local -e ansible_python_interpreter=/usr/bin/python3 -vv ansible/playbooks/management.yaml

ANSIBLE_STDOUT_CALLBACK=default ansible-playbook -i localhost, -c local -e ansible_python_interpreter=/usr/bin/python3 -vvv ansible/playbooks/configuration.yaml
```

The configuration playbook applies resources by default. To preview changes
without applying them, run it with `-e commit=false`.


## Ansible-Pull
```bash
#ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i netbird-mgmt-server, -e ansible_python_interpreter=/usr/bin/python3.14 ansible/playbooks/management.yaml
sudo -E ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 ansible/playbooks/management.yaml
sudo env NETBIRD_ADMIN_PASSWORD="$NETBIRD_ADMIN_PASSWORD" ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 ansible/playbooks/management.yaml

```
