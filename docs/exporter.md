# Exporter

The exporter script is at
[`export-configuration/export-netbird.py`](../export-configuration/export-netbird.py).
It reads `openapi.yml` from `/work` and writes the exported JSON files to
`/work/netbird-export`.

Run it from the repository root with Docker:

```bash
docker run --rm \
  --user 0:0 \
  --network container:netbird-server \
  -e NETBIRD_PAT="$NETBIRD_PAT" \
  -v "$PWD:/work" \
  python:3.12-slim \
  sh -c "pip install --quiet PyYAML && python /work/export-configuration/export-netbird.py"
```

The repository does not currently contain `openapi.yml`. Place the NetBird
Management API OpenAPI specification at the repository root before running
the command. `NETBIRD_PAT` must be available in the shell and should have only
the permissions needed for the export. The script skips endpoints matching
its excluded patterns; review those patterns and the exported data before
using this for backup or migration.
