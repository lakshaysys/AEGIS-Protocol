# A.E.G.I.S. User Manual

This manual explains how to install, configure, run and troubleshoot the
prototype in this repository. A component-by-component description is in
[COMPONENTS.md](COMPONENTS.md).

> **Read this first:** task hashes produced by this prototype are deterministic
> SHA-256 placeholders (`proof_mode: "placeholder-sha256"`). They are not
> zero-knowledge proofs and are not verified on-chain.

## 1. Prerequisites

| Requirement | Version | Needed for |
| --- | --- | --- |
| Node.js | 22 or newer | Hardhat, dashboard (`node:sqlite`) |
| npm | 10+ | dependency install |
| Python | 3.10+ | task node, MCP server, tests |
| pip | 23+ | Python dependencies |
| Circom | 2.1.6 | circuit compilation only |
| Git + GitHub account | — | cloning / pushing / deploying |

## 2. Installation

```bash
git clone https://github.com/lakshaysys/AEGIS-Protocol.git
cd AEGIS-Protocol

npm install
python3 -m pip install -r requirements.txt
cp .env.example .env
```

`npm install` writes `package-lock.json`; CI uses `npm ci` with that lockfile.

## 3. Configuration

All runtime settings are read from the process environment. `dotenv` loads
`.env` for the Hardhat config, task node and dashboard.

| Variable | Default | Description |
| --- | --- | --- |
| `AEGIS_DB_PATH` | `./aegis_scaled_cluster.db` | SQLite file shared by node and dashboard |
| `PORT` | `3000` | Dashboard HTTP port; override if your shell already uses it |
| `SEPOLIA_RPC_URL` | unset | Sepolia JSON-RPC endpoint for deployment |
| `PRIVATE_KEY` | unset | Deployer key; never commit it |
| `ETHERSCAN_API_KEY` | unset | Contract verification |
| `MCP_PROTOCOL_VERSION` | `2025-06-18` | Version advertised by the MCP server |

When `SEPOLIA_RPC_URL` or `PRIVATE_KEY` is missing, Hardhat silently omits the
Sepolia network — local compile and tests still work.

## 4. Verify the installation

```bash
npm run compile         # Solidity compilation
npm test                # 9 Hardhat tests
python3 -m pytest       # 8 Python tests
```

Optional circuit check (requires `circom` on `PATH`):

```bash
npm run compile:circuit
```

Artifacts are written to `build/` (`.r1cs`, `.sym`, WASM). The circuit is a
Poseidon commitment demo, not a zk-ML proof.

## 5. Running the task node

```bash
npm run node
```

Expected output: three tasks are ingested, settled, and their raw payloads are
pruned. Each result includes a `simulation_hash` and `proof_mode`.

```text
[A.E.G.I.S. Node] ... Ingested task task_batch_001. Executing simulated agent workflow...
[A.E.G.I.S. Node] ... Task task_batch_001 settled; payload pruned. Placeholder digest: b72baf...
```

The node stores settled rows in `task_queue` with `payload = NULL`, so the
dashboard can show status and digests without retaining verbose logs.

## 6. Running the dashboard

In a second terminal, from the same directory:

```bash
PORT=3008 npm run dashboard
```

Open `http://localhost:3008`. The page loads live telemetry and offers a
**Simulate Task** button that exercises the same placeholder hashing path.

### API reference

| Method | Path | Request | Response |
| --- | --- | --- | --- |
| GET | `/api/v1/health` | — | `{status, protocol, proof_mode, timestamp}` |
| GET | `/api/v1/telemetry` | — | `{protocol, status, active_nodes, tasks[], proof_mode, timestamp}` |
| POST | `/api/v1/tasks/simulate` | `{"task_id":"t1","payload":{"agent":"A"}}` | `{task_id, status:"SETTLED", simulation_hash, proof_mode, timestamp}` |

Example:

```bash
python3 - <<'PY'
import json, urllib.request
req = urllib.request.Request(
    "http://localhost:3008/api/v1/tasks/simulate",
    data=json.dumps({"task_id": "t1", "payload": {"agent": "A"}}).encode(),
    headers={"Content-Type": "application/json"},
)
print(urllib.request.urlopen(req).read().decode())
PY
```

The Node and Python implementations produce the same digest for the same
payload, because both canonicalize JSON with sorted keys and compact separators.

## 7. Using the MCP server

Run the server and send one JSON-RPC request per line to stdin:

```bash
python3 mcp/aegis_mcp_server.py
```

Example session input:

```json
{"jsonrpc":"2.0","id":1,"method":"initialize"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"aegis_simulate_task","arguments":{"task_id":"task_1","payload":{"agent":"Alpha"}}}}
```

The `initialize` response advertises tools. `tools/call` returns an MCP content
block containing `task_id`, `status`, `simulation_hash` and `proof_mode`.
Notifications (requests without an `id`) produce no response, per JSON-RPC 2.0.

## 8. Deploying the registry contract

Set real values in `.env`:

```dotenv
SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY
PRIVATE_KEY=0xYOUR_PRIVATE_KEY
ETHERSCAN_API_KEY=YOUR_KEY
```

Then:

```bash
npx hardhat run scripts/deploy.js --network sepolia
```

The deployed address is printed to the console. Never commit `.env` or a real
private key.

## 9. Task lifecycle at a glance

1. Payload is staged in SQLite with status `PROCESSING`.
2. A placeholder inference delay runs.
3. Canonical JSON is SHA-256 hashed into `simulation_hash`.
4. The row becomes `SETTLED`, the payload is set to `NULL`, the digest remains.
5. The dashboard reads the retained digest and status.
6. No on-chain verification or settlement happens in this version.

## 10. Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `EADDRINUSE` on dashboard start | Another process owns `PORT`. Set a free port, e.g. `PORT=3008 npm run dashboard`. |
| `circom is not on PATH` | Install Circom 2.1.6 before `npm run compile:circuit`. |
| `npm ci` fails | Run `npm install` to regenerate `package-lock.json`. |
| Telemetry is empty | Node and dashboard use different `AEGIS_DB_PATH` values, or no task has run. Run `npm run node` first. |
| MCP prints nothing for a request | The request had no `id`; notifications intentionally get no response. |
| `Cannot find module` in Python tests | Install requirements and run commands from the repository root. |
| Hardhat says Sepolia is undefined | Set both `SEPOLIA_RPC_URL` and `PRIVATE_KEY` in `.env`. |
| `ExperimentalWarning: SQLite` | Expected with Node 22's built-in `node:sqlite`; harmless for this prototype. |

## 11. Security notes

- Treat every digest as a **simulation**, never as proof of execution.
- Do not put real private keys in environment variables committed to source
  control; `.env` is ignored by Git.
- Revoke OAuth tokens or GitHub CLI authorizations you no longer need.
- Keep the dashboard bound to a trusted network; it has no authentication.
