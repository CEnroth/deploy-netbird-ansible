# deploy-netbird-ansible
Deploy Netbird via Ansible

ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i netbird-mgmt-server, -e ansible_python_interpreter=/usr/bin/python3.14 ansible/playbooks/management.yaml
