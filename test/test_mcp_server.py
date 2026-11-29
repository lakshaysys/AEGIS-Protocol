import json

from mcp.aegis_mcp_server import (
    PROTOCOL_VERSION,
    handle_mcp_request,
)


def test_initialize():
    response = handle_mcp_request(
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    )
    assert response["id"] == 1
    assert response["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert response["result"]["serverInfo"]["name"] == "Project-AEGIS-MCP-Server"


def test_tools_list_and_simulate_call():
    listed = handle_mcp_request(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}))
    names = [tool["name"] for tool in listed["result"]["tools"]]
    assert "aegis_ping" in names
    assert "aegis_simulate_task" in names

    called = handle_mcp_request(json.dumps({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {
            "name": "aegis_simulate_task",
            "arguments": {"task_id": "task_1", "payload": {"agent": "Alpha"}},
        },
    }))
    payload = json.loads(called["result"]["content"][0]["text"])
    assert payload["status"] == "SIMULATED"
    assert payload["proof_mode"] == "placeholder-sha256"
    assert len(payload["simulation_hash"]) == 64


def test_notifications_get_no_response():
    assert handle_mcp_request(
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"})
    ) is None


def test_parse_error_and_unknown_method():
    parse_error = handle_mcp_request("not json")
    assert parse_error["error"]["code"] == -32700

    unknown = handle_mcp_request(json.dumps({"jsonrpc": "2.0", "id": 9, "method": "nope"}))
    assert unknown["error"]["code"] == -32601
