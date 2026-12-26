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

ANSIBLE_STDOUT_CALLBACK=default ansible-playbook -i localhost, -c local -e ansible_python_interpreter=/usr/bin/python3 -vv ansible/playbooks/configuration.yaml

ANSIBLE_STDOUT_CALLBACK=default ansible-playbook -i localhost, -c local -e ansible_python_interpreter=/usr/bin/python3 -vv ansible/playbooks/create-route-peer-setup-key.yml
```

The route-peer setup key is saved on the server beside the NetBird PAT at
`~/.config/netbird/route-peer-setup.key`. The file is restricted to root
(mode `0600`); keep it secret.

The configuration playbook applies resources by default. To preview changes
without applying them, run it with `-e commit=false`.
The sample users in `ansible/configuration/access_control/users.yml` use
reserved `.invalid` email addresses. Replace them with real addresses before
applying if you intend to invite real users; NetBird user creation may send
invitations. User groups here are auto-assigned to peers enrolled by each user.

The configuration also adds Microsoft Entra ID as a NetBird login provider
(OIDC, not SCIM). For the Entra app registration, use this Web redirect URI:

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
  ansible/playbooks/configuration.yaml
```

The provider issuer is built as
`https://login.microsoftonline.com/<tenant-id>/v2.0`. The client secret is
not logged; set `update_client_secret: always` in `settings.yml` for a one-time
secret rotation after the provider already exists.


## Ansible-Pull
```bash
#ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i netbird-mgmt-server, -e ansible_python_interpreter=/usr/bin/python3.14 ansible/playbooks/management.yaml
sudo -E ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 ansible/playbooks/management.yaml
sudo env NETBIRD_ADMIN_PASSWORD="$NETBIRD_ADMIN_PASSWORD" ansible-pull -U https://github.com/CEnroth/deploy-netbird-ansible.git -C main -i localhost, -vvvv -e ansible_python_interpreter=/usr/bin/python3 ansible/playbooks/management.yaml

```
