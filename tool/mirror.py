#!/usr/bin/env python3
"""Mirror Gate's published pool into this repository.

The origin is the source of truth; this repository exists so the five jsDelivr
hosts have something to serve when the origin is unreachable. Nothing here is
probed or edited -- the bytes are copied as published, and a configuration file
is kept only while some node still names it.
"""
import json
import pathlib
import sys
import urllib.request

ORIGIN = "https://dl.903333.xyz/vpngate/"
ROOT = pathlib.Path(__file__).resolve().parent.parent
POOL = ROOT / "pool"
DOCUMENTS = ("latest.json", "servers.json", "countries.json")
AGENT = "Gate-pool-mirror/1 (+https://dl.903333.xyz)"


def fetch(path: str) -> bytes:
    request = urllib.request.Request(ORIGIN + path, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main() -> int:
    index = json.loads(fetch("pool/latest.json"))
    commit = index["data_commit"]
    print("origin commit", commit, "nodes", index["server_count"])
    POOL.mkdir(exist_ok=True)
    (POOL / "configs").mkdir(exist_ok=True)

    for name in DOCUMENTS:
        blob = fetch("pool/" + name)
        (POOL / name).write_bytes(blob)
        print("pool/%s %d B" % (name, len(blob)))

    servers = json.loads((POOL / "servers.json").read_bytes())["servers"]
    wanted = {}
    for server in servers:
        wanted[server["openvpn_config_sha256"]] = server["config"]["path"]
    for digest, path in sorted(wanted.items()):
        target = POOL / "configs" / ("%s.json" % digest)
        if target.is_file():
            continue
        target.write_bytes(fetch(path))
    print("configurations", len(wanted))

    removed = 0
    for existing in (POOL / "configs").glob("*.json"):
        if existing.stem not in wanted:
            existing.unlink()
            removed += 1
    print("pruned", removed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
