# Management server

The management-server playbooks support Ubuntu 26.04 and Rocky Linux 10.
`install-prerequisites.yaml` configures Docker's APT repository on Ubuntu and
the official Docker RHEL repository using DNF5 on Rocky. Rocky requires
`ansible-core` 2.15 or newer.

Management settings and the initial admin password are read from the Vault KV
v2 record `upcloud/se-dev/infra/netbird/config`. Keep `NETBIRD_VERSION` and
`NETBIRD_INSTALLER_CHECKSUM` aligned. See [VARIABLES.md](./VARIABLES.md) for
the complete field list and AppRole requirements.

Run the complete deployment from the repository root with:

```bash
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_APPROLE_ID,NETBIRD_APPROLE_SECRET ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml
```

The management playbook installs NetBird, bootstraps the initial owner, writes
the generated PAT to Vault, configures tenant resources, and creates setup keys
in Vault for the configured route peers. Entra ID is optional; see
[entra-id.md](./entra-id.md).

Vault is authoritative for the PAT. For an existing installation, place its
current PAT in the Vault `pat` record's `ACCESS-TOKEN` field before switching
to this flow. For a new installation, the record may contain the exact
`[placeholder for PAT]` value; bootstrap replaces that placeholder with the
generated PAT using a version-checked Vault write. Do not rerun initial setup
to obtain a replacement for an existing server.

## Configuration and strict mode

Configuration templates and the complete file map are in
[`ansible/configuration/README.md`](../ansible/configuration/README.md).
`configure-netbird.yaml` uses `strict: true`: undeclared managed resources may
be removed. Review a preview before applying:

```bash
sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_APPROLE_ID,NETBIRD_APPROLE_SECRET ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  -e commit=false \
  ansible/playbooks/management-server/configure-netbird.yaml
```

No sample users or access policies are active by default. Add real user and
policy entries from the templates before applying; creating users may send
invitations. User groups are auto-assigned to peers enrolled by each user.

The default network configuration is empty. Uncomment and adapt the template
in `ansible/configuration/networks.yml` only for the specific subnets required.

`setup_keys.yml` is the source of truth for setup keys. Keep the two
`netbird_route_peer_names` entries aligned with the per-peer Vault setup-key
records. The management playbook preserves a current Vault key and replaces
one that is missing or at least 23 hours old. Keys expire after 24 hours. After
enrollment, the route-peer playbook permanently deletes that peer's Vault
record.

## CI

The GitHub Actions workflow runs YAML and Ansible linting, syntax-checks every
playbook, expands the management and route-peer playbooks, and runs an offline
configuration test. It does not deploy NetBird or modify a server. See
[CI checks](./ci.md).
