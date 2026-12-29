
"""A tiny stand-in for Blackboard MCP, for offline tests of the stdio client. It answers JSON payloads like
BLACKBOARD_MCP_OUTPUT=json does and logs every tool call to calls.jsonl in its working folder."""
import json
import sys
from pathlib import Path

LOG = Path("calls.jsonl")
_n = {"e": 0, "s": 0}


def _tool(name: str, args: dict) -> dict:
    with LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"tool": name, "args": args}) + "\n")
    if name == "bb_create":
        return {"blackboard_id": "fake0001", "task": args["task"]}
    if name == "bb_add_document":
        return {"doc_id": "doc_1", "name": args["name"]}
    if name == "bb_mark_read":
        return {"doc_id": args["doc_id"], "read_status": "fully_read"}
    if name == "bb_add_entries":
        out = []
        for _ in args["entries"]:
            _n["e"] += 1
            out.append({"id": f"e{_n['e']}"})
        return {"created_entries": out, "new_signals": []}
    if name == "bb_add_signal":
        _n["s"] += 1
        return {"signal": {"id": f"s{_n['s']}"}, "deduped": False}
    if name == "bb_export":
        return {"path": ".blackboard/fake0001/exports/board.html", "nodes": _n["e"], "edges": 0}
    return {"error": f"unknown tool {name}"}


for line in sys.stdin:
    msg = json.loads(line)
    if "id" not in msg:
        continue  # notification
    if msg["method"] == "initialize":
        result = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "fake"}}
    else:
        payload = _tool(msg["params"]["name"], msg["params"]["arguments"])
        result = {"content": [{"type": "text", "text": json.dumps(payload)}]}
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "notice": "log line first"}) + "\n")
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": result}) + "\n")
    sys.stdout.flush()
