<div align="center">

# 🛡️ Project A.E.G.I.S.

### **A**utonomous **E**ncryption & **G**overnance **I**nfrastructure for **S**ystems

*Where autonomous agents earn trust — not just assume it.*

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Node](https://img.shields.io/badge/Node-%E2%89%A522-339933?logo=node.js&logoColor=white)](package.json)
[![Solidity](https://img.shields.io/badge/Solidity-0.8.20-363636?logo=solidity)](contracts/AgentRegistry.sol)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](requirements.txt)
[![Status: Active R&D](https://img.shields.io/badge/Status-Active%20R%26D-brightgreen.svg)]()
[![Demo: 32 seconds](https://img.shields.io/badge/%E2%96%B6_Demo-32_seconds-6366f1.svg)](docs/assets/aegis-demo.mp4)
[![Built by Lakshay Sherawat](https://img.shields.io/badge/Built%20by-Lakshay%20Sherawat-6366f1.svg)](https://github.com/lakshaysys)
[![Google Developer](https://img.shields.io/badge/Google%20Developer-Lakshayofficial2728-4285F4?logo=google&logoColor=white)](https://me.developers.google.com/u/Lakshayofficial2728)

<br/>

![A.E.G.I.S. Command & Telemetry Dashboard](docs/screenshots/dashboard.png)

<sub>Live Command & Telemetry Center — real task queue, real digests, honest <code>placeholder-sha256</code> proof mode.</sub>

</div>

---

## ✨ Why A.E.G.I.S.?

As AI agents become more autonomous, a hard question shows up:

> *"How do you trust an agent's output when you can't see what happened inside the box?"*

**A.E.G.I.S.** is a work-in-progress trust layer for multi-agent systems. The long-term vision combines **zero-knowledge proofs**, an **on-chain agent registry**, and **verifiable task settlement** so every autonomous action can be audited without exposing private data.

Today, the prototype already gives you a real, runnable foundation:

| ⚡ What you can do now | 🔭 Where it's headed |
| --- | --- |
| Register agents and manage reputation on-chain | zk-ML proofs of inference |
| Run an async task node with payload pruning | On-chain proof verification |
| Inspect live telemetry in a polished dashboard | Micro-task escrow & conditional release |
| Call simulation tools over MCP stdio | Cross-chain agent interoperability |
| Compile a Poseidon commitment circuit | Decentralized settlement storage (IPFS/Arweave) |

> **Honest by design:** the current pipeline produces a deterministic SHA-256 `simulation_hash` labeled `placeholder-sha256`. It is **not** a ZK proof and is **not** verified on-chain. The UI says so, the API says so, and the code says so.

---

## 🎬 See it in action

<p align="center">
  <img src="docs/assets/aegis-demo.gif" alt="A.E.G.I.S. dashboard demo — a simulated task is submitted, settled, and streamed into live telemetry" width="900" />
</p>

<p align="center">
  <a href="docs/assets/aegis-demo.mp4"><strong>▶ Watch the full 30-second demo (MP4)</strong></a>
  &nbsp;·&nbsp;
  <a href="docs/USER_MANUAL.md">Run it yourself</a>
</p>

Half a minute. No smoke and mirrors: a task is submitted, hashed, settled,
and its payload is pruned while the digest lands in live telemetry. The UI
labels the result `placeholder-sha256` because honesty is a feature.

**Why star it?** Because autonomous agents are going to need receipts — and
this is a small, runnable foundation for that future. Built in public. Break
it, fork it, improve it.

---

## 👤 Author

**Lakshay Sherawat** — built in public.

*   **GitHub:** [`@lakshaysys`](https://github.com/lakshaysys)
*   **Google Developer profile:** [`Lakshayofficial2728`](https://me.developers.google.com/u/Lakshayofficial2728)
*   **Email:** [`lakshay2728@gmail.com`](mailto:lakshay2728@gmail.com)

You'll also find the creator credit in the video intro, outro and watermark.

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
docs/               Component summary, user manual, screenshots and demo video
```
