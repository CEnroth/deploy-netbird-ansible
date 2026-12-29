# Management server

The management-server playbooks support Ubuntu 26.04 and Rocky Linux 10.
`install-prerequisites.yaml` configures Docker's APT repository on Ubuntu and
the official Docker RHEL repository using DNF5 on Rocky. Rocky requires
`ansible-core` 2.15 or newer.

Set `NETBIRD_DOMAIN`, `NETBIRD_ADMIN_EMAIL`, `NETBIRD_ADMIN_NAME`,
`NETBIRD_LETSENCRYPT_EMAIL`, `NETBIRD_VERSION`, and
`NETBIRD_INSTALLER_CHECKSUM` in the environment before deployment. Keep the
version and checksum aligned. These inputs are environment-based now so a
future Vault integration can inject them without changing the playbooks.

Run the complete deployment from the repository root with:

```bash
sudo --preserve-env=NETBIRD_DOMAIN,NETBIRD_ADMIN_EMAIL,NETBIRD_ADMIN_NAME,NETBIRD_LETSENCRYPT_EMAIL,NETBIRD_VERSION,NETBIRD_INSTALLER_CHECKSUM,NETBIRD_ADMIN_PASSWORD ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/management-server/management.yaml
```

The management playbook installs NetBird, bootstraps the initial owner and PAT,
configures tenant resources, and creates the two route-peer setup keys if they
do not already exist. Entra ID is optional; see [entra-id.md](./entra-id.md).

## Configuration and strict mode

Configuration templates and the complete file map are in
[`ansible/configuration/README.md`](../ansible/configuration/README.md).
`configure-netbird.yaml` uses `strict: true`: undeclared managed resources may
be removed. Review a preview before applying:

```bash
sudo --preserve-env=NETBIRD_DOMAIN ansible-playbook -i ansible/inventory/hosts.yml \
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
`netbird_route_peer_names` entries aligned with the route-peer setup-key files.
The management playbook preserves an existing key file; remove only the
corresponding file and rerun management to rotate that peer's key. Setup keys
expire 24 hours after creation. The first management run after this change
rotates the existing keys once; distribute the newly saved key files and
invalidate any copies of the old keys. To renew an expired key later, remove
its local key file and rerun management.

## CI

The GitHub Actions workflow runs YAML and Ansible linting, syntax-checks every
playbook, expands the management and route-peer playbooks, and runs an offline
configuration test. It does not deploy NetBird or modify a server. See
[CI checks](./ci.md).
