# Running A.E.G.I.S. locally

## 1. Install dependencies

```bash
npm install
python3 -m pip install -r requirements.txt
cp .env.example .env   # optional, only needed for Sepolia deployment
```

## 2. Compile and test

```bash
npm run compile
npm test
npm run compile:circuit   # requires circom on PATH
python3 -m pytest
```

## 3. Run the node and the dashboard (two terminals)

```bash
# Terminal 1 - task orchestrator (writes settled tasks to the SQLite DB)
npm run node

# Terminal 2 - telemetry dashboard (serves http://localhost:3000)
npm run dashboard
```

Both processes use `AEGIS_DB_PATH` (default `./aegis_scaled_cluster.db`), so keep
the same working directory or set the variable explicitly. Values in `.env` are
loaded by both processes. If your shell already defines `PORT`, override it when
starting the dashboard, e.g. `PORT=3007 npm run dashboard`.

## 4. Deploy (optional, needs funded Sepolia key in .env)

```bash
npx hardhat run scripts/deploy.js --network sepolia
```

## Status

The current proof hash is a deterministic SHA-256 placeholder, **not** a
zero-knowledge proof. See the "Current status" section in README.md.
