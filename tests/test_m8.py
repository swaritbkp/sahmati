
"""M8: hand-offs to Irys Stateful Swarms (task folder and the DPDP benchmark family)."""
import csv
import json
from pathlib import Path

from sahmati import DISCLAIMER, swarm
from sahmati.check import run_check
from sahmati.cli import main

ROOT = Path(__file__).resolve().parent.parent
SEED = ROOT / "eval/seeds/N01_quickkart.md"


def test_task_folder_carries_quotes_and_documents(tmp_path):
    text = SEED.read_text(encoding="utf-8")
    res = run_check(text, source="N01")
    extra = tmp_path / "vendor_terms.md"
    extra.write_text("Synthetic vendor terms.", encoding="utf-8")
    out = swarm.task_folder(res, text, "N01", tmp_path / "task", [extra])
    task = json.loads((out / "task.json").read_text(encoding="utf-8"))
    assert set(task) == {"title", "instructions", "work_type", "deliverables"}  # no criteria in an ad hoc task
    assert sorted(p.name for p in (out / "source_documents").iterdir()) == ["privacy_notice.md", "vendor_terms.md"]
    gaps = res.gaps()
    assert gaps and all(f.rule.id in task["instructions"] for f in gaps)
    quoted = [f.quotes[0][:300] for f in gaps if f.quotes]
    assert quoted and all(q in task["instructions"] and q in text for q in quoted)
    assert DISCLAIMER in task["instructions"]


def test_benchmark_matches_human_labels(tmp_path):
    ids = swarm.benchmark(tmp_path)
    labels = {r["notice"].replace("_", "-"): r for r in csv.DictReader(open(ROOT / "eval/seeds/labels_human_13q.csv"))}
    assert len(ids) == 10
    for tid in ids:
        task = json.loads((tmp_path / "tasks" / tid / "task.json").read_text(encoding="utf-8"))
        row = labels[tid.split("/")[1]]
        assert [c["label"] for c in task["criteria"]] == [row[q] for q in swarm.QUESTIONS]
        assert all(c["cited_authority"] in c["description"] for c in task["criteria"])
        assert task["scorer"] == "llm_judge" and (tmp_path / "tasks" / tid / "source_documents/notice.md").exists()
    manifest = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert [t["task_id"] for t in manifest["tasks"]] == ids


def test_reviewer_questions_are_positive_and_cited():
    text = swarm.bench_instructions()
    asks = [ln for ln in text.splitlines() if ln[:1].isdigit()]
    assert len(asks) == 13
    assert all(" Quote " in f" {a.split('. ', 1)[1]}" and "(" in a for a in asks)
    assert not any(" not " in a.split("(")[0] for a in asks)  # hard rule 6


def test_committed_contrib_is_current(tmp_path):
    swarm.benchmark(tmp_path)
    committed = ROOT / "contrib/irys-stateful-swarms/benchmarks/dpdp"
    for f in tmp_path.rglob("*.json"):
        assert f.read_text(encoding="utf-8") == (committed / f.relative_to(tmp_path)).read_text(encoding="utf-8")


def test_cli_swarm_and_bench(tmp_path, capsys):
    assert main(["swarm", "--text", str(SEED), "--out", str(tmp_path / "t")]) == 0
    assert "src.cli run" in capsys.readouterr().out
    assert main(["swarm-bench", "--out", str(tmp_path / "b")]) == 0
    assert "130 criteria" in capsys.readouterr().out


def test_version_is_single_sourced():
    import tomllib

    import sahmati
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert meta["project"]["version"] == sahmati.__version__


def test_missing_file_is_a_one_line_error(tmp_path, capsys):
    assert main(["check", "--text", str(tmp_path / "nope.md")]) == 3
    err = capsys.readouterr().err
    assert err.startswith("File not found:") and "Traceback" not in err


def test_wheel_ships_every_data_folder():
    meta = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    for folder in ("rules", "rules/packs", "templates", "templates/kit", "templates/founder_toolkit", "schema", "eval/seeds"):
        assert f'= "{folder}"' in meta
