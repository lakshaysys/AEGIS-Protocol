# A.E.G.I.S. Component Summary

This document describes what is actually implemented in this repository today.
For step-by-step instructions, see [USER_MANUAL.md](USER_MANUAL.md).

## 1. Scope and status

A.E.G.I.S. is currently a runnable prototype. Its on-chain agent registry and
local task pipeline work; the cryptographic "proof" in the pipeline is a
deterministic SHA-256 placeholder, not a zero-knowledge proof. Escrow,
cross-chain bridging and zk-ML are roadmap items.

| Component | Status | Primary files |
| --- | --- | --- |
| Agent registry contract | Implemented, tested | `contracts/AgentRegistry.sol` |
| Circom commitment circuit | Compilable demo | `circuits/aegis_verifier.circom`, `scripts/compile_circuit.py` |
| Async task node | Implemented (simulation) | `orchestrator/aegis_node_scaler.py` |
| LRU/TTL cache utility | Implemented, standalone | `agent_cache.py` |
| MCP stdio server | Implemented (simulation tools) | `mcp/aegis_mcp_server.py` |
| Telemetry API + UI | Implemented | `dashboard/server.js`, `dashboard/public/index.html` |
| Deployment helper | Implemented | `scripts/deploy.js`, `hardhat.config.js` |
| Test suites | 9 Hardhat + 8 pytest tests | `test/` |
| CI / dev container | Implemented | `.github/workflows/aegis-ci.yml`, `devcontainer/devcontainer.json` |

## 2. Component map

```
                       +---------------------------+
                       |  AgentRegistry.sol (EVM)  |
                       |  identity / reputation    |
                       +-------------+-------------+
                                     | deploy via scripts/deploy.js
                                     v
  task payload --> [ task node ] --> SQLite task_queue --> [ telemetry API ] --> browser UI
                        |                |
                        | simulation_hash| payload pruned after settle
                        v                v
                  [ MCP server ]     retained digest + status
                  tools expose the same placeholder hashing
```

## 3. Component details

### 3.1 `AgentRegistry.sol`

An OpenZeppelin `Ownable` contract storing `{owner, metadataURI, reputationScore,
isActive}` per agent address.

- `registerAgent(string metadataURI)` — called by the agent itself; starts with
  reputation `100`. Duplicate active registration is rejected.
- `updateReputation(address, uint256)` — owner only.
- `deactivateAgent(address)` — agent owner or contract owner.
- `getAgent(address)` / `totalActiveAgents` — read state.
- Deactivation decrements the active count; a deactivated address may register
  again, which resets its reputation to `100`.

**Not implemented here:** proof verification, escrow, slashing, cross-chain
identity, or decentralized reputation voting.

### 3.2 `circuits/aegis_verifier.circom`

A Circom 2.1.6 template that computes `Poseidon(agentId, taskHash, outputHash)`
and exposes it as `validProofHash`. `agentId` is public so a contract could bind
a proof to an agent.

This is a **commitment demo**, not a zk-ML inference proof: there is no private
witness, no model constraint, and no verifier contract. `scripts/compile_circuit.py`
resolves paths from the repository root, creates `build/`, and passes
`-l ./node_modules` so `circomlib` includes resolve.

### 3.3 `orchestrator/aegis_node_scaler.py`

`ScaledAegisNode` owns an async SQLite queue.

Lifecycle of `process_agent_task(task_id, payload)`:

1. Validate inputs.
2. Insert `PROCESSING` row with the raw payload serialized to JSON.
3. Await a placeholder inference/proving delay.
4. Compute `simulation_hash` = SHA-256 of canonical JSON
   (`sort_keys=True`, compact separators).
5. Update the row to `SETTLED`, set `payload = NULL` (pruning), retain the digest
   and timestamp.
6. Return `{task_id, status, simulation_hash, proof_mode}`.

Errors mark the row `FAILED` and re-raise. The database path comes from
`AEGIS_DB_PATH`, loaded from the environment or `.env`.

`PROOF_MODE = "placeholder-sha256"` is returned with every result so no caller
can mistake the digest for a verified proof.

### 3.4 `agent_cache.py`

`AegisCacheManager` is an `asyncio.Lock`-protected `OrderedDict` with LRU eviction
by `max_size` and TTL expiry by `default_ttl`. It is a reusable utility for agent
nodes; the current orchestrator does not yet wire it into the task flow.

### 3.5 `mcp/aegis_mcp_server.py`

A stdio JSON-RPC 2.0 server. It reads one JSON object per line from stdin and
writes one response per request (notifications with no `id` get no response).

Methods:

- `initialize` — returns protocol version (overridable with
  `MCP_PROTOCOL_VERSION`), capabilities and server info.
- `tools/list` — lists `aegis_ping` and `aegis_simulate_task`.
- `tools/call` — executes a tool and returns MCP-style `content` blocks.
- Unknown methods: `-32601`; bad params: `-32602`; malformed JSON: `-32700`;
  unexpected errors: `-32603`.

`aegis_simulate_task` uses the same `simulation_hash` function as the task node,
so digests are consistent across components.

### 3.6 Dashboard

`dashboard/server.js` serves `dashboard/public/index.html` and a JSON API using
Node 22's built-in `node:sqlite` (no native npm dependency). It opens the same
`AEGIS_DB_PATH` as the task node and creates the schema if needed.

Endpoints:

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/v1/health` | liveness and proof mode |
| GET | `/api/v1/telemetry` | last 100 settled/processing tasks |
| POST | `/api/v1/tasks/simulate` | compute and store a placeholder digest |
| GET | `/` | static command-and-telemetry UI |

The UI shows real telemetry and labels the hash as a placeholder; it no longer
displays a fabricated "VERIFIED & SETTLED" result.

### 3.7 Build, test and CI

- `hardhat.config.js` loads `.env`; Sepolia and Etherscan settings appear only
  when credentials exist. There is no fallback private key.
- `.github/workflows/aegis-ci.yml` runs three jobs: contract compile + Hardhat
  tests, Circom compile, and Python compile + pytest. Node 22 is required for the
  dashboard's built-in SQLite API.
- `devcontainer/devcontainer.json` provisions Node 22, Python 3.10 and the CLI.

## 4. Trust boundaries and limitations

- The SHA-256 digest is **not** a proof. Nothing is verified on-chain.
- `AgentRegistry.sol` trusts the owner for reputation updates; there is no
  decentralized governance yet.
- SQLite is local and single-node. The dashboard and orchestrator must share
  `AEGIS_DB_PATH` to see the same data.
- `node:sqlite` is an experimental Node 22 API; pin Node 22 in production.
- No funds are locked or released; there is no escrow or bridge contract.
- Verbose payloads are pruned after settlement, but no signed summary is yet
  written to IPFS/Arweave/Filecoin.

## 5. Roadmap

1. Real witness generation and Groth16/PLONK proof verification on-chain.
2. Escrow contract with conditional release tied to verified proofs.
3. Signed summary export to decentralized storage.
4. Cross-chain interoperability bridge.
5. Wire `AegisCacheManager` into the orchestrator and migrate to a shared queue
   for multi-node deployments.
