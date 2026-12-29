
"""Seed an Irys Blackboard MCP board (dl1683/irys-stateful-swarms, packages/blackboard-mcp) with Sahmati's findings.

Sahmati is the quote-only first pass; the board carries every quote and citation as provenance, so an agent in
Claude Code or Codex can continue the deep review (contracts, retention, practice) with `bb_list`. Plain code
builds the entries; no model is called. The board lives in .blackboard/ in the working folder."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import threading
from pathlib import Path

from . import DISCLAIMER, __version__
from .check import Result
from .verdict import GAP, PASS, UNCLEAR, Finding

DEFAULT_CMD = "npx -y @iqidis/blackboard-mcp@0.2.4"
NOT_FOUND = "not found on page"
_TYPE = {PASS: "observation", GAP: "gap", UNCLEAR: "analysis"}
_NEXT = ("Sahmati read only the visible notice and sign-up screen. Next: review vendor and processor contracts "
         "against s8(2) and s8(5)-(7), the retention schedule against Rule 8, and whether practice matches the notice.")


def build_plan(res: Result, text: str, source: str) -> dict:
    """Everything the board needs, as plain data: task, document, entries, and signals that point at entries."""
    task = (f"DPDP readiness review of {source or 'a privacy notice'} (DPDP Act 2023, Rules G.S.R. 846(E)). "
            f"First pass by Sahmati {__version__}, rule pack {res.pack_version}: quotes only, verdicts by code. "
            f"{DISCLAIMER}")
    entries = [{"type": "strategy", "label": "Scope of first pass", "content": _NEXT, "confidence": 0.9,
                "tags": ["sahmati", "scope"]}]
    signals = []
    for f in res.findings:
        if f.verdict not in _TYPE or f.rule.kind == "signal":
            continue
        entries.append(_entry(f))
        if f.verdict != PASS:
            signals.append(_signal(f, len(entries) - 1))
    meta = {"tool": "sahmati", "version": __version__, "rule_pack": res.pack_version, "not_legal_advice": True}
    return {"task": task, "metadata": meta, "document": {"name": source or "privacy notice", "text": text},
            "entries": entries, "signals": signals}


def _entry(f: Finding) -> dict:
    r = f.rule
    status = {PASS: "met", GAP: "gap", UNCLEAR: "unclear"}[f.verdict]
    label = f"{r.id} {r.tier} {status}"
    content = f"{r.id} {r.title}: {status} ({r.tier}; {'; '.join(r.cite)})."
    if f.verdict != PASS and r.fix:
        content += f" Fix: {r.fix}"
    evidence = f.quotes[0][:500] if f.quotes else NOT_FOUND
    if r.kind != "notice" and f.quotes:
        content += f' Seen on the sign-up page: "{evidence}"'
    conf = {PASS: 0.9, UNCLEAR: 0.4}.get(f.verdict, 0.85 if f.quotes else 0.6)
    entry = {"type": _TYPE[f.verdict], "label": label, "content": content, "confidence": conf,
             "tags": [r.id, r.tier, r.kind, "sahmati", *r.cite]}
    if r.kind == "notice":
        entry["source"] = {"document": "", "section": r.title, "evidence": evidence}
    return entry


def _signal(f: Finding, index: int) -> dict:
    r = f.rule
    content = (f"Quote the clause, contract term or product screen that meets {r.id} ({'; '.join(r.cite)}): {r.title}. "
               f"If none exists, draft it from this fix: {r.fix or 'see the rule pack'}")
    if r.tier == "duty":
        priority = "critical" if f.verdict == GAP else "high"  # critical blocks bb_convergence until resolved
    else:
        priority = "medium"
    return {"entry_index": index, "content": content, "priority": priority,
            "signal_type": "source_gap" if f.verdict == GAP and not f.quotes else "question"}


class McpClient:
    """Minimal MCP client over stdio (newline-delimited JSON-RPC). Enough for tools/call; no extra dependency."""

    def __init__(self, cmd: list[str], cwd: Path, timeout: float = 120.0):
        env = {**os.environ, "BLACKBOARD_MCP_OUTPUT": "json", "CLAUDE_PROJECT_DIR": str(cwd)}
        self.proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
        self._timer = threading.Timer(timeout, self.proc.kill)
        self._timer.start()
        self._id = 0
        self._rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                 "clientInfo": {"name": "sahmati", "version": __version__}})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def _send(self, msg: dict) -> None:
        assert self.proc.stdin is not None
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def _rpc(self, method: str, params: dict) -> dict:
        self._id += 1
        self._send({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params})
        assert self.proc.stdout is not None
        for line in self.proc.stdout:
            msg = json.loads(line)
            if msg.get("id") == self._id:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error'].get('message')}")
                return msg["result"]
        raise RuntimeError("blackboard server stopped before answering")

    def call(self, tool: str, args: dict) -> dict:
        result = self._rpc("tools/call", {"name": tool, "arguments": args})
        payload = json.loads(result["content"][0]["text"])
        if "error" in payload:
            raise RuntimeError(f"{tool}: {payload['error']}")
        return payload

    def close(self) -> None:
        self._timer.cancel()
        if self.proc.stdin:
            self.proc.stdin.close()
        self.proc.wait(timeout=10)


def seed(plan: dict, cmd: list[str], cwd: Path) -> dict:
    """Write the plan to a real board through the server's own tools, then export its HTML view."""
    bb = McpClient(cmd, Path(cwd))
    try:
        bid = bb.call("bb_create", {"task": plan["task"], "metadata": json.dumps(plan["metadata"])})["blackboard_id"]
        doc = bb.call("bb_add_document", {"blackboard_id": bid, **plan["document"]})["doc_id"]
        bb.call("bb_mark_read", {"blackboard_id": bid, "doc_id": doc})  # Sahmati read the whole notice
        entries = [{**e, "source": {**e["source"], "document": doc}} if "source" in e else e for e in plan["entries"]]
        made = bb.call("bb_add_entries", {"blackboard_id": bid, "entries": entries, "worker_id": "sahmati"})
        ids = [e["id"] for e in made["created_entries"]]
        for s in plan["signals"]:
            bb.call("bb_add_signal", {"blackboard_id": bid, "signal_type": s["signal_type"], "content": s["content"],
                                      "priority": s["priority"], "origin_entry": ids[s["entry_index"]]})
        export = bb.call("bb_export", {"blackboard_id": bid})["path"]
    finally:
        bb.close()
    return {"blackboard_id": bid, "entries": len(ids), "signals": len(plan["signals"]), "export": export}


def command() -> list[str]:
    return shlex.split(os.environ.get("SAHMATI_BB_CMD", DEFAULT_CMD))


def summary(out: dict) -> str:
    return (f"Blackboard {out['blackboard_id']}: {out['entries']} entries, {out['signals']} open questions.\n"
            f"Board view: {out['export']}\n"
            "Continue in Claude Code from this folder: claude mcp add blackboard -- npx @iqidis/blackboard-mcp, "
            "then ask the agent to call bb_list and carry on the DPDP review.\n")
