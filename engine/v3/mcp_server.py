"""Local, read-only MCP server for Taxonomy. Standard library only; speaks JSON-RPC 2.0 over stdio.

    python3 taxonomy.py mcp            # start the server (it waits for a client on stdin)
    python3 taxonomy.py mcp --list     # print the tools and exit

Tools: study, pyramid, translate, relax, collide, holes, transfer (brief only). None calls a language
model, writes a file or reaches the network. A client such as Claude Code can be pointed at it with:

    {"mcpServers": {"taxonomy": {"command": "python3", "args": ["/path/to/taxonomy.py", "mcp"]}}}

The server implements initialize, ping, tools/list and tools/call. A tool error is returned to the
client as an error result with its message, never as an empty success.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tools  # noqa: E402
from rosetta import RosettaError  # noqa: E402

PROTOCOL = "2024-11-05"
SERVER = {"name": "taxonomy", "version": "0.4.0"}
MAX_TEXT = 200_000        # characters of JSON returned by one call; a larger result is an error, not a truncation


def tool_list():
    return [{"name": name, "description": description, "inputSchema": schema} for name, (_, description, schema) in tools.TOOLS.items()]


def _result(request_id, result):
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def handle(message):
    """Answer one JSON-RPC message. Returns a reply dict, or None for a notification."""
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or "method" not in message:
        return _error(message.get("id") if isinstance(message, dict) else None, -32600, "not a JSON-RPC 2.0 request")
    method, request_id, params = message["method"], message.get("id"), message.get("params") or {}
    if "id" not in message:
        return None                                   # notifications, such as notifications/initialized, get no reply
    if method == "initialize":
        return _result(request_id, {"protocolVersion": params.get("protocolVersion") or PROTOCOL,
                                    "capabilities": {"tools": {}}, "serverInfo": SERVER,
                                    "instructions": "Read-only tools over Taxonomy's pyramids, toolkit cards and formal cores. "
                                                    "Everything returned is draft material and unverified unless it says otherwise."})
    if method == "ping":
        return _result(request_id, {})
    if method == "tools/list":
        return _result(request_id, {"tools": tool_list()})
    if method == "tools/call":
        name = params.get("name")
        try:
            text = json.dumps(tools.call(name, params.get("arguments")), ensure_ascii=False, indent=1)
            if len(text) > MAX_TEXT:
                raise RosettaError(f"the result is {len(text)} characters, over the limit of {MAX_TEXT}; ask for something narrower")
            return _result(request_id, {"content": [{"type": "text", "text": text}], "isError": False})
        except RosettaError as error:
            return _result(request_id, {"content": [{"type": "text", "text": f"error: {error}"}], "isError": True})
        except Exception as error:                    # a bug must still reach the client as an error
            return _result(request_id, {"content": [{"type": "text", "text": f"error: {type(error).__name__}: {error}"}], "isError": True})
    return _error(request_id, -32601, f"method not found: {method}")


def serve(stdin=sys.stdin, stdout=sys.stdout):
    """Read one JSON message per line and write one reply per line until stdin closes."""
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            reply = handle(json.loads(line))
        except ValueError:
            reply = _error(None, -32700, "parse error")
        if reply is not None:
            stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            stdout.flush()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args in (["-h"], ["--help"]):
        print(__doc__)
        return 0
    if args == ["--list"]:
        for tool in tool_list():
            print(f"{tool['name']:10s} {tool['description']}")
        return 0
    if args:
        print(f"mcp: unknown option {' '.join(args)}", file=sys.stderr)
        return 2
    serve()
    return 0


if __name__ == "__main__":
    sys.exit(main())
