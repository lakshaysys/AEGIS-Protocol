# Project A.E.G.I.S.

### Autonomous Encryption & Governance Infrastructure for Systems

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Network: EVM / L2](https://img.shields.io/badge/Network-EVM%20%2F%20Polygon-purple.svg)]()
[![Status: Prototyping](https://img.shields.io/badge/Status-Active%20R%26D-green.svg)]()

> **Decentralized trust, verification, and zero-knowledge AI orchestration protocol for secure, tamper-proof, and auditable multi-agent autonomous systems.**

---

## 🌟 Overview

As artificial intelligence systems become increasingly autonomous, they face a
fundamental trust deficit: how can nodes, users, or external systems verify that
an AI's decision or task execution hasn't been tampered with or maliciously
intercepted?

**Project A.E.G.I.S.** is a work-in-progress cryptographic verification layer.
The direction is to combine zero-knowledge proofs (zk-ML), a smart-contract
agent registry, and micro-task escrow to make multi-agent operations auditable.
The registry and a local task pipeline exist today; see **Current status** below
for what is real versus planned.

---

## 🏛️ Target architecture

| Component | Status | Location |
| --- | --- | --- |
| Decentralized agent registry (identities, reputation, deactivation) | Implemented | `contracts/AgentRegistry.sol` |
| Local ephemeral task queue with pruning | Implemented (simulation) | `orchestrator/aegis_node_scaler.py` |
| Telemetry dashboard + MCP stdio server | Implemented (simulation) | `dashboard/`, `mcp/` |
| Poseidon commitment circuit | Compilable demo | `circuits/aegis_verifier.circom` |
| Zero-knowledge ML inference proofs | Planned | — |
| Encrypted micro-task escrow with conditional release | Planned | — |
| Cross-chain interoperability bridge | Planned | — |
| IPFS / Arweave / Filecoin settlement storage | Planned | — |

## Current status (honest scope)

The orchestrator computes a deterministic SHA-256 digest of the task payload and
labels it `simulation_hash` with `proof_mode: "placeholder-sha256"`. **This is
not a ZK proof and is not verified on-chain.** The Circom circuit is a Poseidon
commitment over three signals, not a model-inference proof. The dashboard's
"Simulate Task" button exercises the same placeholder hashing path so the UI is
honest about what it displays. Escrow, bridging and zk-ML are roadmap items,
not implemented features.

---

## 💾 Storage strategy

The intended design writes verbose agent logs to a short-lived local SQLite
cache. After a task settles, the payload is pruned (`payload = NULL`) while the
task id, status and final digest remain for telemetry. Only a signed summary
would be written to decentralized storage in a production deployment; that
storage integration is not implemented yet.

---

## 🛠️ Technology stack

*   **Smart contracts:** Solidity, Hardhat, OpenZeppelin
*   **Zero-knowledge circuits:** Circom, Circomlib (SnarkJS planned)
*   **Agent runtime:** Python (asyncio, aiosqlite), Node.js 22 (built-in `node:sqlite`)
*   **Infrastructure:** EVM testnets (Sepolia / Polygon Amoy), SQLite
*   **Storage (planned):** IPFS, Arweave, Filecoin

---

## 🚀 Quick start

```bash
git clone https://github.com/lakshaysys/AEGIS-Protocol.git
cd AEGIS-Protocol

npm install
python3 -m pip install -r requirements.txt
cp .env.example .env   # optional: only needed for Sepolia deployment

npm run compile         # compile Solidity contracts
npm test                # Hardhat contract tests
npm run compile:circuit # requires circom on PATH
python3 -m pytest       # Python unit tests
```

Run the demo end to end (two terminals, same directory):

```bash
npm run node        # terminal 1: process sample tasks
npm run dashboard   # terminal 2: http://localhost:3000
```

See [RUNNING_PROCESS.md](RUNNING_PROCESS.md) for details and optional
Sepolia deployment.

---

## 📚 Documentation

* [Component summary](docs/COMPONENTS.md) — what each part does, data flow and limitations
* [User manual](docs/USER_MANUAL.md) — installation, configuration, running, API and troubleshooting

---

## 📁 Repository layout

```
contracts/          Solidity contracts (AgentRegistry)
circuits/           Circom commitment circuit
orchestrator/       Async Python task node
agent_cache.py      LRU + TTL cache used by agent nodes
mcp/                JSON-RPC 2.0 stdio MCP server
dashboard/          Express telemetry API + UI
scripts/            Circuit compile + contract deploy helpers
test/               Hardhat and pytest suites
docs/               Component summary and user manual
```
