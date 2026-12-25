#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${ROOT}"

# 1. JavaScript syntax verification (sw.js + all first-party assets/*.js)
node --check sw.js
for js in assets/*.js; do
  node --check "${js}"
done

# 2. Python 3 updater syntax verification
python3 -m py_compile scripts/update_snapshot.py scripts/update_history.py

# 3. Structural, SW SHELL asset, JSON, and safety invariants
python3 - << 'PY'
import json, os, re, sys

# Validate required JSON files
for jf in ("manifest.webmanifest", "assets/labels.json", "assets/snapshot.json"):
    if not os.path.isfile(jf):
        sys.exit(f"FAIL: Missing required JSON file: {jf}")
    with open(jf, "r", encoding="utf-8") as fh:
        json.load(fh)

for iv in ("5m", "15m", "1H", "4H", "1D"):
    idx = os.path.join("assets", "history", iv, "index.json")
    if os.path.isfile(idx):
        with open(idx, "r", encoding="utf-8") as fh:
            json.load(fh)

# Validate sw.js SHELL paths exist on disk and snapshot.json is never cached in SHELL
sw_text = open("sw.js", "r", encoding="utf-8").read()
m = re.search(r"const\s+SHELL\s*=\s*\[(.*?)\];", sw_text, re.S)
if not m:
    sys.exit("FAIL: Could not parse SHELL array in sw.js")
entries = re.findall(r'"([^"]+)"', m.group(1))
if "assets/snapshot.json" in entries or "snapshot.json" in entries:
    sys.exit("FAIL: snapshot.json must NEVER be added to sw.js SHELL cache")
for entry in entries:
    if entry == "./":
        continue
    if not os.path.isfile(entry):
        sys.exit(f"FAIL: sw.js SHELL references missing file: {entry}")

# Validate fan-made disclaimer and read-only safety (no wallet connect / signing APIs)
index_html = open("index.html", "r", encoding="utf-8").read()
if "Fan-made" not in index_html and "fan-made" not in index_html:
    sys.exit("FAIL: index.html must retain the fan-made non-affiliation disclaimer")

FORBIDDEN_WALLET_RE = re.compile(r"window\.cardano\.[a-z0-9_]+\.enable\s*\(|signTx\s*\(|signData\s*\(", re.I)
for fname in os.listdir("assets"):
    if fname.endswith(".js"):
        content = open(os.path.join("assets", fname), "r", encoding="utf-8").read()
        if FORBIDDEN_WALLET_RE.search(content):
            sys.exit(f"FAIL: Read-only violation — wallet connect/signing call detected in assets/{fname}")

print(f"VERIFY_OK: All JS ({len([f for f in os.listdir('assets') if f.endswith('.js')]) + 1} files), Python updaters, JSON schemas, and {len(entries)} SW shell assets valid.")
PY
