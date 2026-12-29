# Route-peer enrollment

The management playbook creates one setup key for each configured route peer
and saves it beside the NetBird PAT, for example:

- `~/.config/netbird/route-peer-01-setup.key`
- `~/.config/netbird/route-peer-02-setup.key`

The files are root-only (`0600`); keep them secret. If a key file already
exists, management preserves it except for the one-time migration to 24-hour
expiry. The first management run after that change replaces the existing
keys, so distribute the newly saved values and stop using the old ones.

To enroll a separate Debian or Ubuntu route-peer machine, run this from the
repository root on that machine. Enter the setup key when prompted; do not put
it in source control:

```bash
read -rsp "NetBird route-peer setup key: " ROUTE_PEER_SETUP_KEY
printf '\n'
export ROUTE_PEER_SETUP_KEY

sudo --preserve-env=ROUTE_PEER_SETUP_KEY ansible-playbook \
  -i ansible/inventory/hosts.yml \
  -e ansible_python_interpreter=/usr/bin/python3 \
  ansible/playbooks/route-peer-server/route-peer.yaml

unset ROUTE_PEER_SETUP_KEY
```

The playbook installs the NetBird client version configured in
`ansible/inventory/group_vars/all.yml`, enables IPv4 forwarding, and connects
it to `https://<netbird_domain>:443`. The setup key assigns the peer to the
`develop-route-peers` group and expires after 24 hours.
