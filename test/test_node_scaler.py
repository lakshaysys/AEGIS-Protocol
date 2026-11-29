import asyncio

import aiosqlite

from orchestrator.aegis_node_scaler import (
    PROOF_MODE,
    ScaledAegisNode,
    simulation_hash,
)


def test_simulation_hash_is_deterministic_and_labeled_as_placeholder():
    assert simulation_hash({"b": 2, "a": 1}) == simulation_hash({"a": 1, "b": 2})
    assert simulation_hash({"a": 1}) != simulation_hash({"a": 2})
    assert PROOF_MODE == "placeholder-sha256"


def test_process_task_prunes_payload_and_keeps_telemetry(tmp_path):
    db_path = tmp_path / "tasks.db"

    async def scenario():
        node = ScaledAegisNode(str(db_path))
        await node.init_db()
        result = await node.process_agent_task("task_1", {"agent": "Alpha"})

        assert result["status"] == "SETTLED"
        assert result["proof_mode"] == PROOF_MODE
        assert result["simulation_hash"] == simulation_hash({"agent": "Alpha"})

        async with aiosqlite.connect(str(db_path)) as conn:
            async with conn.execute(
                "SELECT payload, status, simulation_hash FROM task_queue WHERE task_id = ?",
                ("task_1",),
            ) as cursor:
                row = await cursor.fetchone()

        assert row is not None
        assert row[0] is None  # raw payload pruned
        assert row[1] == "SETTLED"
        assert row[2] == result["simulation_hash"]

    asyncio.run(scenario())
