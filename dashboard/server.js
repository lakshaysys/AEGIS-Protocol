// dashboard/server.js - telemetry API and static UI for A.E.G.I.S.
// Uses Node 22's built-in node:sqlite so no native npm module is required.
const express = require('express');
const { DatabaseSync } = require('node:sqlite');
const crypto = require('crypto');
const path = require('path');
const cors = require('cors');

require('dotenv').config({ path: path.resolve(__dirname, '../.env') });

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const DB_PATH = process.env.AEGIS_DB_PATH || path.resolve(__dirname, '../aegis_scaled_cluster.db');
const PROOF_MODE = 'placeholder-sha256';

app.use(cors());
app.use(express.json());

let db;
try {
  db = new DatabaseSync(DB_PATH);
  db.exec(`
    CREATE TABLE IF NOT EXISTS task_queue (
      task_id TEXT PRIMARY KEY,
      payload TEXT,
      status TEXT NOT NULL,
      simulation_hash TEXT,
      updated_at TEXT NOT NULL
    )
  `);
  console.log(`Connected to A.E.G.I.S. telemetry store: ${DB_PATH}`);
} catch (err) {
  console.error('Critical: cannot open telemetry database:', err.message);
  process.exit(1);
}

// Match Python json.dumps(payload, sort_keys=True, separators=(",", ":")).
function stableStringify(value) {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return `[${value.map(stableStringify).join(',')}]`;
  return `{${Object.keys(value).sort()
    .map((key) => `${JSON.stringify(key)}:${stableStringify(value[key])}`)
    .join(',')}}`;
}

app.get('/api/v1/health', (req, res) => {
  res.json({
    status: 'ok',
    protocol: 'Project A.E.G.I.S.',
    proof_mode: PROOF_MODE,
    timestamp: new Date().toISOString(),
  });
});

app.get('/api/v1/telemetry', (req, res) => {
  try {
    const tasks = db.prepare(
      'SELECT task_id, status, simulation_hash, updated_at FROM task_queue ORDER BY updated_at DESC LIMIT 100'
    ).all();
    res.json({
      protocol: 'Project A.E.G.I.S.',
      status: 'Operational',
      active_nodes: tasks.filter((row) => row.status === 'PROCESSING').length,
      tasks,
      proof_mode: PROOF_MODE,
      timestamp: new Date().toISOString(),
    });
  } catch (err) {
    console.error('Telemetry query failed:', err.message);
    res.status(500).json({ error: 'Internal telemetry failure' });
  }
});

// Honest simulation endpoint: computes the same placeholder digest the node uses.
app.post('/api/v1/tasks/simulate', (req, res) => {
  const taskId = req.body && req.body.task_id;
  const payload = req.body && req.body.payload;
  if (
    typeof taskId !== 'string' || !taskId ||
    payload === null || typeof payload !== 'object' || Array.isArray(payload)
  ) {
    return res.status(400).json({ error: 'task_id (string) and payload (object) are required' });
  }

  const simulationHash = crypto.createHash('sha256')
    .update(stableStringify(payload))
    .digest('hex');
  const updatedAt = new Date().toISOString();

  try {
    db.prepare(
      'INSERT OR REPLACE INTO task_queue (task_id, payload, status, simulation_hash, updated_at) VALUES (?, ?, ?, ?, ?)'
    ).run(taskId, null, 'SETTLED', simulationHash, updatedAt);
    res.json({
      task_id: taskId,
      status: 'SETTLED',
      simulation_hash: simulationHash,
      proof_mode: PROOF_MODE,
      timestamp: updatedAt,
    });
  } catch (err) {
    console.error('Task insert failed:', err.message);
    res.status(500).json({ error: 'Could not record simulated task' });
  }
});

app.use(express.static(path.join(__dirname, 'public')));

app.use((err, req, res, next) => { // eslint-disable-line no-unused-vars
  console.error(err);
  res.status(500).json({ error: 'Internal server error' });
});

function shutdown(signal) {
  try { db.close(); } catch (err) { console.error(err.message); }
  console.log(`A.E.G.I.S. telemetry server shutting down (${signal}).`);
  process.exit(0);
}

process.on('SIGINT', () => shutdown('SIGINT'));
process.on('SIGTERM', () => shutdown('SIGTERM'));

if (require.main === module) {
  const server = app.listen(PORT, () => {
    console.log(`A.E.G.I.S. telemetry dashboard active on http://localhost:${PORT}`);
  });

  server.on('error', (err) => {
    if (err.code === 'EADDRINUSE') {
      console.error(`Port ${PORT} is already in use. Set PORT to another value.`);
    } else {
      console.error('Failed to start telemetry server:', err.message);
    }
    process.exit(1);
  });
}

module.exports = app;
