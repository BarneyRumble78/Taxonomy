"""Command tree, shared tool layer, MCP server and local explorer."""
import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "engine" / "v3"))
import explorer  # noqa: E402
import mcp_server  # noqa: E402
import taxonomy  # noqa: E402
import tools  # noqa: E402
from rosetta import RosettaError  # noqa: E402


def test_help_lists_every_command_once_and_each_command_exists(capsys):
    with pytest.raises(SystemExit) as stop:
        taxonomy.main(["--help"])
    assert stop.value.code == 0
    text = capsys.readouterr().out
    names = [name for _, name, _, _ in taxonomy.COMMANDS]
    assert len(names) == len(set(names))
    for name in names:
        assert f"\n  {name} " in text, name
    for expected in ("study", "pyramid", "rosetta", "transfer", "connect-all", "check", "explore", "mcp"):
        assert expected in names


def test_unknown_command_and_no_command_are_errors(capsys):
    with pytest.raises(SystemExit) as stop:
        taxonomy.main(["nonsense"])
    assert stop.value.code == 2 and "unknown command" in capsys.readouterr().err
    with pytest.raises(SystemExit) as stop:
        taxonomy.main([])
    assert stop.value.code == 2


def test_every_delegated_command_answers_help():
    for name in ("study", "pyramid", "rosetta", "transfer", "connect-all", "explore", "mcp", "check"):
        done = subprocess.run([sys.executable, str(ROOT / "taxonomy.py"), name, "--help"], capture_output=True, text=True, cwd=ROOT)
        assert done.returncode == 0, (name, done.stderr[:200])
        assert done.stdout.strip(), name


def test_tools_reject_unknown_names_missing_and_extra_arguments():
    with pytest.raises(RosettaError, match="unknown tool"):
        tools.call("delete_everything", {})
    with pytest.raises(RosettaError, match="needs: drop"):
        tools.call("relax", {"core": "RC-diffusion"})
    with pytest.raises(RosettaError, match="does not take"):
        tools.call("pyramid", {"name": "EC", "write": True})
    with pytest.raises(RosettaError):
        tools.call("holes", {})
    with pytest.raises(RosettaError):
        tools.call("pyramid", {"name": "  "})


def test_each_tool_returns_real_content():
    assert tools.call("pyramid", {"name": "EC"})["kind"] == "field"
    cell = tools.call("pyramid", {"name": "EC.O.A2"})
    assert cell["kind"] == "cell" and cell["children"] and cell["bindings_here_and_below"]
    assert tools.call("translate", {"core": "RC-diffusion", "source": "PH", "target": "EC"})["roles"]
    assert tools.call("relax", {"core": "RC-linear-allocation", "drop": "a3"})["recorded"][0]["to"] == "RC-hardness-by-reduction"
    assert tools.call("collide", {"core_a": "RC-soliton", "core_b": "RC-shock-formation"})["fields_with_both"]
    assert tools.call("holes", {"core": "RC-soliton", "field": "CH"})[0]["field"] == "CH"
    assert tools.call("transfer", {"core": "RC-diffusion", "field": "LN"})["kind"]
    assert tools.call("study", {"question": "Kalman filter", "words_only": True})["structures"][0]["core"] == "RC-linear-gaussian-estimation"


def test_mcp_lists_seven_read_only_tools_with_schemas():
    reply = mcp_server.handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    listed = reply["result"]["tools"]
    assert [t["name"] for t in listed] == ["study", "pyramid", "translate", "relax", "collide", "holes", "transfer"]
    for tool in listed:
        assert tool["description"] and tool["inputSchema"]["type"] == "object"


def test_mcp_session_over_a_stream():
    lines = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}}},
             {"jsonrpc": "2.0", "method": "notifications/initialized"},
             {"jsonrpc": "2.0", "id": 2, "method": "ping"},
             {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "pyramid", "arguments": {"name": "EC.O.A2"}}},
             {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "pyramid", "arguments": {"name": "EC.O.Z9"}}},
             {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "nope", "arguments": {}}},
             {"jsonrpc": "2.0", "id": 6, "method": "resources/list"}]
    source = io.StringIO("\n".join(json.dumps(line) for line in lines) + "\nnot json\n")
    sink = io.StringIO()
    mcp_server.serve(source, sink)
    replies = [json.loads(line) for line in sink.getvalue().splitlines()]
    assert [r.get("id") for r in replies] == [1, 2, 3, 4, 5, 6, None]          # the notification gets no reply
    assert replies[0]["result"]["capabilities"] == {"tools": {}} and replies[0]["result"]["serverInfo"]["name"] == "taxonomy"
    assert replies[2]["result"]["isError"] is False
    assert json.loads(replies[2]["result"]["content"][0]["text"])["id"] == "EC.O.A2"
    assert replies[3]["result"]["isError"] is True and "neither a field code" in replies[3]["result"]["content"][0]["text"]
    assert replies[4]["result"]["isError"] is True and "unknown tool" in replies[4]["result"]["content"][0]["text"]
    assert replies[5]["error"]["code"] == -32601 and replies[6]["error"]["code"] == -32700


def test_mcp_server_runs_as_a_process():
    request = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}) + "\n"
    done = subprocess.run([sys.executable, str(ROOT / "taxonomy.py"), "mcp"], input=request, capture_output=True, text=True, cwd=ROOT, timeout=60)
    assert done.returncode == 0
    assert len(json.loads(done.stdout.splitlines()[0])["result"]["tools"]) == 7


def test_explorer_answers_and_reports_errors_with_a_status():
    status, body = explorer.answer("/api/fields", {})
    assert status == 200 and len(body["result"]) == 25
    status, body = explorer.answer("/api/pyramid", {"name": "EC"})
    assert status == 200 and body["result"]["kind"] == "field"
    status, body = explorer.answer("/api/relax", {"core": "RC-diffusion", "drop": "a9"})
    assert status == 400 and body["ok"] is False and "no condition a9" in body["error"]
    status, body = explorer.answer("/api/core", {"core": "RC-nothing"})
    assert status == 400
    status, body = explorer.answer("/api/shutdown", {})
    assert status == 404


def test_explorer_listens_on_this_machine_only_and_page_has_no_outside_addresses():
    assert explorer.HOST == "127.0.0.1"
    page = explorer.PAGE.read_text(encoding="utf-8")
    assert "http://" not in page and "https://" not in page
    assert 'fetch("/api/' in page
