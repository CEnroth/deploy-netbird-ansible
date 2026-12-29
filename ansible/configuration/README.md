# NetBird configuration

This directory follows the file layout consumed by the pinned
`community.ansible_netbird` 1.6.0 configure role. Some categories are
directories and some are fixed root-level files because the role loads those
specific paths.

| Area | Configuration files |
| --- | --- |
| Account settings | `settings.yml` |
| Access control | `access_control/groups.yml`, `access_control/posture_checks.yml`, `access_control/policies.yml`, `access_control/users.yml` |
| DNS | `dns/settings.yml`, `dns/nameservers.yml`, `dns/zones.yml` |
| Networks | `networks.yml` |
| Peer enrollment keys | `setup_keys.yml` |
| Reverse-proxy services | `services.yml` |
| Agent Network | `agent_network.yml` |
| Identity providers | `identity_providers/`; applied separately by `ansible/playbooks/management-server/configure-entra-id.yaml` |

The root-level filenames are intentional: the collection's configure role
expects them there. The `access_control`, `dns`, and `identity_providers`
folders keep related settings grouped by area.

## Important: strict mode

`configure-netbird.yaml` uses `strict: true`. For resource lists, an empty
list (for example `netbird_services: []`) means there are no desired resources
of that kind; existing unmanaged resources of that kind may be removed.
Commented examples are inert until uncommented. Preview with
`-e commit=false` before applying changes.

Account settings are partial updates: only uncommented settings are changed.
`netbird_an_settings` is also applied as provided and is not removed by strict
mode.

`setup_keys.yml` is the source of truth for setup keys. Keep its two
`netbird_route_peer_names` entries aligned with the two route-peer key files
created by `route-peer-keys.yaml`; this prevents strict mode from deleting
those keys on later management runs.

Users in `access_control/users.yml` are managed by the repository's user tasks,
not by strict reconciliation in the configure role. Their `groups` field is
optional and assigns peer auto-groups when supplied; no sample user is active
by default. The default `netbird_networks` list is empty; add only the routes
and CIDRs that are actually required. The `netbird-users` group is available
for future user, policy, and network configuration.

`access_control/policies.yml` is an empty list until an explicit policy is
added. With strict mode, applying it removes policies not declared there.

Peer enrollment, individual peers, and legacy routes are not represented as
static resources here. Peers register dynamically; use Networks instead of
the deprecated Routes API.
