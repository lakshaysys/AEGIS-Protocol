"""A.E.G.I.S. Model Context Protocol server over stdio (JSON-RPC 2.0).

The tools exposed here are honest simulations: task digests are SHA-256
placeholders, not zero-knowledge proofs.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from orchestrator.aegis_node_scaler import PROOF_MODE, simulation_hash  # noqa: E402

PROTOCOL_VERSION = os.getenv("MCP_PROTOCOL_VERSION", "2025-06-18")
SERVER_INFO = {"name": "Project-AEGIS-MCP-Server", "version": "0.1.0"}

TOOLS = [
    {
        "name": "aegis_ping",
        "description": "Check that the A.E.G.I.S. MCP server is alive.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "aegis_simulate_task",
        "description": (
            "Compute the deterministic placeholder digest for a task payload. "
            "This is NOT a zero-knowledge proof."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "Task identifier"},
                "payload": {"type": "object", "description": "JSON object to hash"},
            },
            "required": ["task_id", "payload"],
        },
    },
]


def build_json_rpc_response(
    request_id: Any, result: Any = None, error: dict[str, Any] | None = None
) -> dict[str, Any]:
    response: dict[str, Any] = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        response["error"] = error
    else:
        response["result"] = result
    return response


def _tool_result(data: dict[str, Any]) -> dict[str, Any]:
    return {
        "content": [{"type": "text", "text": json.dumps(data)}],
        "isError": False,
    }


def handle_mcp_request(line: str) -> dict[str, Any] | None:
    """Handle one JSON-RPC line; return None for notifications."""
    req: Any = None
    try:
        req = json.loads(line)
        if not isinstance(req, dict):
            return build_json_rpc_response(
                None, error={"code": -32600, "message": "Invalid Request"}
            )

        method = req.get("method")
        req_id = req.get("id")

        # JSON-RPC 2.0: notifications (no id) never receive a response.
        if req_id is None:
            return None

        if method == "initialize":
            return build_json_rpc_response(
                req_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            )

        if method == "tools/list":
            return build_json_rpc_response(req_id, {"tools": TOOLS})

        if method == "tools/call":
            params = req.get("params") or {}
            name = params.get("name")
            arguments = params.get("arguments") or {}

            if name == "aegis_ping":
                return build_json_rpc_response(
                    req_id, _tool_result({"status": "ok", "protocol": "A.E.G.I.S."})
                )

            if name == "aegis_simulate_task":
                task_id = arguments.get("task_id")
                payload = arguments.get("payload")
                if (
                    not isinstance(task_id, str)
                    or not task_id
                    or not isinstance(payload, dict)
                ):
                    return build_json_rpc_response(
                        req_id,
                        error={
                            "code": -32602,
                            "message": "task_id (string) and payload (object) are required",
                        },
                    )
                digest = simulation_hash(payload)
                return build_json_rpc_response(
                    req_id,
                    _tool_result(
                        {
                            "task_id": task_id,
                            "status": "SIMULATED",
                            "simulation_hash": digest,
                            "proof_mode": PROOF_MODE,
                        }
                    ),
                )

            return build_json_rpc_response(
                req_id, error={"code": -32602, "message": f"Unknown tool: {name}"}
            )

        return build_json_rpc_response(
            req_id, error={"code": -32601, "message": f"Method not found: {method}"}
        )

    except json.JSONDecodeError:
        return build_json_rpc_response(
            None, error={"code": -32700, "message": "Invalid JSON payload"}
        )
    except Exception as exc:  # noqa: BLE001 - must never kill the stdio loop
        print(f"A.E.G.I.S. MCP internal error: {exc}", file=sys.stderr)
        req_id = req.get("id") if isinstance(req, dict) else None
        return build_json_rpc_response(
            req_id, error={"code": -32603, "message": "Internal A.E.G.I.S. error"}
        )


def main() -> None:
    for line in sys.stdin:
        if not line.strip():
            continue
        response = handle_mcp_request(line)
        if response is not None:
            print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
