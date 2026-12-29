# Microsoft Entra ID

Entra ID is optional and configured separately with
`ansible/playbooks/management-server/configure-entra-id.yaml` (OIDC, not
SCIM). To run it as part of `management.yaml`, uncomment its optional import at
the bottom of that playbook.

For the Entra app registration, use this Web redirect URI:

```text
https://<NETBIRD_DOMAIN>/oauth2/callback/
```

NetBird generates the connector ID when the provider is created. Replace
`<NETBIRD_DOMAIN>` with the domain stored in the Vault config record. Replace
`<connector-id>` with the generated value; the exact URI is also shown in
NetBird under **Settings → Identity Providers**. The optional logout redirect
URI is:

```text
https://<NETBIRD_DOMAIN>/oauth2/logout/callback
```

Find the application values in Microsoft Entra admin center:

- `NETBIRD_ENTRA_TENANT_ID`: the tenant ID from the tenant overview.
- `NETBIRD_ENTRA_CLIENT_ID`: **Identity → Applications → App registrations**,
  select the NetBird app, then copy **Application (client) ID**.
- `NETBIRD_ENTRA_CLIENT_SECRET`: **Certificates & secrets → Client secrets**.
  Copy the secret's **Value**, not its **Secret ID**. The Value is shown only
  once; store it securely.

Store the tenant ID, client ID, and client secret as fields in the Vault KV v2
config record `upcloud/se-dev/infra/netbird/config`; do not commit them.
Run the playbook with the Vault AppRole credentials available in the
environment:

```bash
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_APPROLE_ID,NETBIRD_APPROLE_SECRET \
  ansible-playbook -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/configure-entra-id.yaml
```

The provider issuer is built as
`https://login.microsoftonline.com/<tenant-id>/v2.0`. The client secret is
not logged. Set `update_client_secret: always` in
`ansible/configuration/identity_providers/entra.yml` for a one-time secret
rotation after the provider already exists.
