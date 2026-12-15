# gate-pool

A read-only mirror of the VPN Gate pool that [Gate](https://github.com/skykov/gate)
publishes at <https://dl.903333.xyz/vpngate/pool/latest.json>.

The client reads the origin first. This repository exists so its five jsDelivr
fallbacks (`cdn`, `fastly`, `gcore`, `testingcf`, `quantil.jsdelivr.net`) have
something to serve when the origin cannot be reached from the network the user is
on: `https://cdn.jsdelivr.net/gh/skykov/gate-pool@latest/pool/latest.json`.

`sync` copies the published bytes every hour. It does not probe nodes, rank them,
or rewrite a document: whatever the origin says is what lands here. A
configuration file is kept only while some node still names it.

## Where the list comes from

Two stages, both ours.

**The origin** (`dl.903333.xyz`) builds the list. A Cloudflare Worker dispatches it
every hour at :29 and :59 UTC; the job runs `python -m mirror sync`, fetches
`https://www.vpngate.net/api/iphone/`, merges the probe results already held in the
Worker's KV store, and publishes `pool/latest.json` plus `pool/servers.json`.
Probing happens only in that merge step — the workflow itself never probes a node
(its own comment says so) — so a sync is a copy and a join, never a scan.

**This repository** is the fallback copy of what the origin published, refreshed by
`.github/workflows/sync.yml` on GitHub's cron at :07. It is deliberately dumber than
the origin: `python3 tool/mirror.py` copies bytes and nothing else.

So the list and its verification results are generated on our side; a client
downloads them and never queries VPN Gate itself.

Layout mirrors the origin:

```
pool/latest.json              index; names the data commit and the two directories
pool/servers.json             the nodes
pool/countries.json           the country summary
pool/configs/<sha256>.json    one node's OpenVPN configuration, addressed by hash
```

The contract those files satisfy, and the checks the client applies to them, are
described in `crates/gate-core/src/vpngate/pool.rs` in the Gate repository.
