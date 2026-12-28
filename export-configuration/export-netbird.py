
#!/usr/bin/env python3

import os
import re
import json
import time
import hashlib
import urllib.request
import urllib.error
from pathlib import Path

import yaml

API_BASE = "http://localhost:80"
API_TOKEN = os.environ.get("NETBIRD_PAT")
SPEC_FILE = Path("/work/openapi.yml")
OUTPUT_DIR = Path("/work/netbird-export")

# GET-endpoints som inte ska exporteras automatiskt.
# De kan exponera hemligheter eller utföra åtgärder.
EXCLUDED_PATTERNS = [
    r"/tokens(?:/|$)",
    r"/password(?:/|$)",
    r"/invites?(?:/|$)",
    r"/invite(?:/|$)",
    r"/approve(?:/|$)",
    r"/reject(?:/|$)",
    r"/accept(?:/|$)",
    r"/regenerate(?:/|$)",
    r"/sync(?:/|$)",
    r"/validate(?:/|$)",
    r"/checkout(?:/|$)",
    r"/portal(?:/|$)",
    r"/invoices/[^/]+/(?:pdf|csv)$",
    r"/(?:activate|enrich)$",
]

SKIP = [re.compile(p, re.I) for p in EXCLUDED_PATTERNS]

if not API_TOKEN:
    raise SystemExit("NETBIRD_PAT saknas.")

if not SPEC_FILE.exists():
    raise SystemExit(f"OpenAPI-filen saknas: {SPEC_FILE}")


def api_get(path):
    """Hämta JSON från NetBird Management API."""
    url = API_BASE + path

    request = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Token {API_TOKEN}",
            "Accept": "application/json",
        },
        method="GET",
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            content_type = response.headers.get("Content-Type", "")

            if "json" not in content_type.lower():
                print(f"  SKIP: Inte JSON: {path}")
                return None

            return json.loads(response.read())

    except urllib.error.HTTPError as error:
        print(f"  HTTP {error.code}: {path}")
    except Exception as error:
        print(f"  FEL: {path}: {error}")

    return None


def get_items(data):
    """Normalisera vanliga API-svar till en lista."""
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key in ("items", "results", "data", "countries"):
            if isinstance(data.get(key), list):
                return data[key]

        return [data]

    return []


def get_candidate(item, parameter):
    """Hitta ID eller motsvarande värde för en path-parameter."""
    if isinstance(item, str):
        return item

    if not isinstance(item, dict):
        return None

    name = parameter.lower().replace("-", "").replace("_", "")
    base = re.sub(r"id$", "", name)

    if name.endswith("id"):
        keys = ["id", base + "id", base + "_id", base]
    elif "address" in name:
        keys = ["address", "cluster_address", "name", "id"]
    elif name == "country":
        keys = ["country", "code", "country_code", "name", "id"]
    else:
        keys = [name, base, "id", "code", "name", "key", "value"]

    normalized = {
        str(k).lower().replace("-", "").replace("_", ""): v
        for k, v in item.items()
    }

    for key in keys:
        value = normalized.get(
            key.lower().replace("-", "").replace("_", "")
        )
        if value is not None and not isinstance(value, (dict, list)):
            return str(value)

    return None


def safe_filename(path):
    """Skapa unikt filnamn från den färdiga API-sökvägen."""
    name = re.sub(r"[^a-zA-Z0-9._-]+", "_", path)
    digest = hashlib.sha256(path.encode()).hexdigest()[:8]
    return f"{name.strip('_')}_{digest}.json"


def save_json(path, data):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    filename = OUTPUT_DIR / safe_filename(path)

    with filename.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)

    print(f"  OK: {filename.name}")


def resolve_parameters(template):
    """
    Lös path-parametrar genom att läsa motsvarande
    parent/list-endpoint.
    """
    segments = template.strip("/").split("/")
    results = []

    def walk(index, rendered):
        if index >= len(segments):
            results.append("/" + "/".join(rendered))
            return

        segment = segments[index]

        match = re.fullmatch(r"\{([^{}]+)\}", segment)

        if not match:
            walk(index + 1, rendered + [segment])
            return

        parameter = match.group(1)
        parent = "/" + "/".join(rendered)

        if not parent:
            parent = "/"

        data = api_get(parent)

        if data is None:
            print(f"  Kan inte lösa {parameter} via {parent}")
            return

        candidates = []

        for item in get_items(data):
            value = get_candidate(item, parameter)

            if value is not None and value not in candidates:
                candidates.append(value)

        if not candidates:
            print(f"  Inga värden hittades för {parameter}: {parent}")
            return

        for value in candidates:
            walk(index + 1, rendered + [value])

    walk(0, [])
    return results


def main():
    with SPEC_FILE.open(encoding="utf-8") as file:
        specification = yaml.safe_load(file)

    paths = specification.get("paths", {})

    total = 0
    exported = 0
    skipped = 0

    print(f"NetBird API: {API_BASE}")
    print(f"OpenAPI-version: {specification.get('info', {}).get('version')}")
    print(f"Output: {OUTPUT_DIR}")
    print()

    for template, methods in paths.items():
        if "get" not in methods:
            continue

        total += 1

        if any(pattern.search(template) for pattern in SKIP):
            print(f"SKIP: {template}")
            skipped += 1
            continue

        print(f"GET: {template}")

        if re.search(r"\{[^{}]+\}", template):
            concrete_paths = resolve_parameters(template)
        else:
            concrete_paths = [template]

        for path in concrete_paths:
            data = api_get(path)

            if data is None:
                continue

            save_json(path, data)
            exported += 1

            time.sleep(0.1)

    print()
    print("Export klar.")
    print(f"Dokumenterade GET-endpoints: {total}")
    print(f"Exporterade JSON-filer: {exported}")
    print(f"Överhoppade endpoints: {skipped}")
    print(f"Resultat: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
