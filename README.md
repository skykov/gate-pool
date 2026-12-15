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

Layout mirrors the origin:

```
pool/latest.json              index; names the data commit and the two directories
pool/servers.json             the nodes
pool/countries.json           the country summary
pool/configs/<sha256>.json    one node's OpenVPN configuration, addressed by hash
```

The contract those files satisfy, and the checks the client applies to them, are
described in `crates/gate-core/src/vpngate/pool.rs` in the Gate repository.
