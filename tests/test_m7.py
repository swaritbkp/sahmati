
"""M7: seed an Irys Blackboard MCP board with Sahmati's quote-only findings."""
import json
import os
import shutil
import sys
from pathlib import Path

import pytest

from sahmati import DISCLAIMER, blackboard
from sahmati.check import run_check
from sahmati.cli import main
from sahmati.verdict import GAP, NA, PASS, UNCLEAR

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "eval/seeds/N01_quickkart.md"
FAKE = [sys.executable, str(ROOT / "tests/fake_bb_server.py")]


def _plan():
    text = SEED.read_text(encoding="utf-8")
    res = run_check(text, source="N01_quickkart.md")
    return res, text, blackboard.build_plan(res, text, "N01_quickkart.md")


def test_task_carries_scope_and_disclaimer():
    _, text, plan = _plan()
    assert DISCLAIMER in plan["task"]
    assert plan["document"]["text"] == text
    assert plan["entries"][0]["type"] == "strategy"


def test_one_entry_per_counted_finding_with_verbatim_evidence():
    res, text, plan = _plan()
    counted = [f for f in res.findings if f.verdict in (PASS, GAP, UNCLEAR) and f.rule.kind != "signal"]
    entries = plan["entries"][1:]
    assert len(entries) == len(counted)
    for e in entries:
        ev = (e.get("source") or {}).get("evidence")
        if ev and ev != blackboard.NOT_FOUND:
            assert ev in text  # provenance is a quote from the input, never a paraphrase
    types = {f.rule.id: e["type"] for f, e in zip(counted, entries, strict=True)}
    for f in counted:
        want = {PASS: "observation", GAP: "gap", UNCLEAR: "analysis"}[f.verdict]
        assert types[f.rule.id] == want


def test_not_applicable_and_hygiene_signals_are_left_out():
    res, _, plan = _plan()
    skipped = {f.rule.id for f in res.findings if f.verdict == NA or f.rule.kind == "signal"}
    tagged = {e["tags"][0] for e in plan["entries"][1:]}
    assert skipped and not (skipped & tagged)


def test_duty_gaps_raise_critical_signals_with_positive_questions():
    res, _, plan = _plan()
    duty_gaps = [f for f in res.gaps("duty") if f.verdict == GAP]
    critical = [s for s in plan["signals"] if s["priority"] == "critical"]
    assert len(critical) == len(duty_gaps) > 0
    practice = [f for f in res.gaps("practice")]
    assert sum(s["priority"] == "medium" for s in plan["signals"]) == len(practice)
    for s in plan["signals"]:
        assert s["content"].startswith("Quote ")
        assert " not " not in s["content"].split("):")[0]  # the question frame is never negated (hard rule 6)
        assert plan["entries"][s["entry_index"]]["type"] in ("gap", "analysis")


def test_seed_through_stdio_client(tmp_path):
    _, _, plan = _plan()
    out = blackboard.seed(plan, FAKE, tmp_path)
    assert out["blackboard_id"] == "fake0001"
    assert out["entries"] == len(plan["entries"]) and out["signals"] == len(plan["signals"])
    calls = [json.loads(ln) for ln in (tmp_path / "calls.jsonl").read_text().splitlines()]
    names = [c["tool"] for c in calls]
    assert names[:4] == ["bb_create", "bb_add_document", "bb_mark_read", "bb_add_entries"] and names[-1] == "bb_export"
    sig = next(c for c in calls if c["tool"] == "bb_add_signal")
    assert sig["args"]["origin_entry"].startswith("e") and sig["args"]["blackboard_id"] == "fake0001"
    entries = next(c for c in calls if c["tool"] == "bb_add_entries")["args"]["entries"]
    assert entries[1]["source"]["document"] == "doc_1"
    assert "path" not in next(c for c in calls if c["tool"] == "bb_export")["args"]


def test_cli_json_needs_no_node(tmp_path, capsys):
    out = tmp_path / "board.json"
    assert main(["blackboard", "--text", str(SEED), "--json", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["entries"] and data["signals"]
    assert "Not legal advice" in capsys.readouterr().out


def test_cli_runs_fake_server(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SAHMATI_BB_CMD", " ".join(FAKE))
    assert main(["blackboard", "--text", str(SEED)]) == 0
    printed = capsys.readouterr().out
    assert "fake0001" in printed and "bb_list" in printed


def test_cli_missing_command_exits_3(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("SAHMATI_BB_CMD", "no-such-blackboard-binary-xyz")
    assert main(["blackboard", "--text", str(SEED)]) == 3
    assert "--json" in capsys.readouterr().err


def test_board_folder_is_git_ignored():
    assert ".blackboard/" in (ROOT / ".gitignore").read_text(encoding="utf-8")


def test_readme_numbers_current():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "34 of the 40" not in readme and "what 40 Indian startup notices" not in readme
    assert "Irys Stateful Swarms" in readme


@pytest.mark.integration
def test_real_blackboard_server(tmp_path):
    pkg = os.environ.get("SAHMATI_BB_TEST_PKG", "")
    if not (shutil.which("node") and pkg and Path(pkg, "dist/index.js").exists()):
        pytest.skip("set SAHMATI_BB_TEST_PKG to an installed @iqidis/blackboard-mcp folder")
    _, _, plan = _plan()
    out = blackboard.seed(plan, ["node", str(Path(pkg, "dist/index.js"))], tmp_path)
    state = json.loads((tmp_path / ".blackboard" / out["blackboard_id"] / "state.json").read_text())
    assert len(state["entries"]) == len(plan["entries"])
    crit = sum(s["priority"] == "critical" for s in plan["signals"])
    assert sum(s["priority"] == "critical" for s in state["signals"]) == crit > 0
    assert state["documents"][0]["read_status"] == "fully_read"
    assert Path(out["export"]).exists()
    client = blackboard.McpClient(["node", str(Path(pkg, "dist/index.js"))], tmp_path)
    conv = client.call("bb_convergence", {"blackboard_id": out["blackboard_id"]})
    client.close()
    assert conv["converged"] is False and conv["blockers"] == [f"{crit} critical signal(s) unresolved"]
