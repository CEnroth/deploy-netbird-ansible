# Route-peer enrollment

The management playbook creates a separate one-off setup key for each peer and
stores it in Vault KV v2:

```text
upcloud/se-dev/infra/netbird/route-peer-setup-keys/<peer-name>
```

Each record contains `ROUTE_PEER_SETUP_KEY` and `CREATED_AT`. The key expires
in 24 hours; a management run replaces it after 23 hours if it has not been used.
The route-peer playbook reads the matching key and permanently deletes its
Vault record after successful enrollment.

Run this from the repository root on the Debian or Ubuntu route-peer machine.
Choose the peer name declared in `ansible/configuration/setup_keys.yml`:

```bash
export NETBIRD_ROUTE_PEER_NAME="route-peer-01"

sudo --preserve-env=VAULT_APPROLE_ID,VAULT_APPROLE_SECRET,NETBIRD_APPROLE_ID,NETBIRD_APPROLE_SECRET,NETBIRD_ROUTE_PEER_NAME ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/route-peer-server/route-peer.yaml
```

The playbook loads the management domain and pinned client version from the
Vault config record. `VAULT_APPROLE_*` reads that config; `NETBIRD_APPROLE_*`
reads and deletes the peer's setup-key record. It does not require the setup
key to be copied into an environment variable or stored in a local file.

If the key is missing or expired, run the management route-peer key playbook
to create or renew it before enrolling the peer. Keep each AppRole restricted
to the Vault paths it needs.
