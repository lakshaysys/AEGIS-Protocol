"""Asynchronous local task node for A.E.G.I.S.

The digest produced here is a deterministic SHA-256 placeholder for a future
zero-knowledge proof. It is deliberately named ``simulation_hash`` so callers
cannot mistake it for verified proof output.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

import aiosqlite
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))

logging.basicConfig(
    level=logging.INFO, format="[A.E.G.I.S. Node] %(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("aegis.node")

DEFAULT_DB_PATH = os.path.join(ROOT, "aegis_scaled_cluster.db")
PROOF_MODE = "placeholder-sha256"


def simulation_hash(payload: dict[str, Any]) -> str:
    """Deterministic digest used as a stand-in for a future ZK proof."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ScaledAegisNode:
    def __init__(self, db_name: str | None = None) -> None:
        self.db_name = db_name or os.getenv("AEGIS_DB_PATH", DEFAULT_DB_PATH)

    async def init_db(self) -> None:
        """Create the asynchronous SQLite task queue if needed."""
        async with aiosqlite.connect(self.db_name) as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS task_queue (
                    task_id TEXT PRIMARY KEY,
                    payload TEXT,
                    status TEXT NOT NULL,
                    simulation_hash TEXT,
                    updated_at TEXT NOT NULL
                )
                """
            )
            await conn.commit()
        logger.info("Localized asynchronous SQLite queue ready: %s", self.db_name)

    async def process_agent_task(
        self, task_id: str, payload: dict[str, Any]
    ) -> dict[str, Any]:
        """Stage, simulate, prune and settle one agent task."""
        if not isinstance(task_id, str) or not task_id:
            raise ValueError("task_id must be a non-empty string")
        if not isinstance(payload, dict):
            raise TypeError("payload must be a dictionary")

        logger.info("Ingested task %s. Executing simulated agent workflow...", task_id)
        try:
            async with aiosqlite.connect(self.db_name) as conn:
                await conn.execute(
                    "INSERT OR REPLACE INTO task_queue "
                    "(task_id, payload, status, simulation_hash, updated_at) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (
                        task_id,
                        json.dumps(payload),
                        "PROCESSING",
                        None,
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )
                await conn.commit()

            # Placeholder for real inference + proving work.
            await asyncio.sleep(1.5)
            digest = simulation_hash(payload)

            # Prune the raw payload; retain the digest and status for telemetry.
            async with aiosqlite.connect(self.db_name) as conn:
                await conn.execute(
                    "UPDATE task_queue SET payload = NULL, status = ?, "
                    "simulation_hash = ?, updated_at = ? WHERE task_id = ?",
                    (
                        "SETTLED",
                        digest,
                        datetime.now(timezone.utc).isoformat(),
                        task_id,
                    ),
                )
                await conn.commit()
        except Exception:
            logger.exception("Task %s failed", task_id)
            async with aiosqlite.connect(self.db_name) as conn:
                await conn.execute(
                    "UPDATE task_queue SET status = ?, updated_at = ? WHERE task_id = ?",
                    ("FAILED", datetime.now(timezone.utc).isoformat(), task_id),
                )
                await conn.commit()
            raise

        logger.info(
            "Task %s settled; payload pruned. Placeholder digest: %s...",
            task_id,
            digest[:16],
        )
        return {
            "task_id": task_id,
            "status": "SETTLED",
            "simulation_hash": digest,
            "proof_mode": PROOF_MODE,
        }


async def main() -> None:
    node = ScaledAegisNode()
    await node.init_db()

    tasks = [
        node.process_agent_task(
            f"task_batch_00{i}", {"agent": f"Agent_Alpha_{i}", "action": "execute_inference"}
        )
        for i in range(1, 4)
    ]
    results = await asyncio.gather(*tasks)
    logger.info("Batch complete. Settled %d simulated tasks.", len(results))


if __name__ == "__main__":
    asyncio.run(main())
