
"""M6: GitHub Action output (annotations, job summary, exit codes)."""
from pathlib import Path

from sahmati import ci
from sahmati.check import run_check
from sahmati.cli import main

SEED = "eval/seeds/N01_quickkart.md"


def _res():
    return run_check(Path(SEED).read_text(encoding="utf-8"), source=SEED)


def test_one_error_per_duty_gap_with_evidence():
    res = _res()
    lines = ci.annotation_lines(res, SEED)
    errors = [ln for ln in lines if ln.startswith("::error")]
    assert len(errors) == len(res.gaps("duty")) > 0
    assert all(f"file={SEED},title=Sahmati " in ln for ln in errors)
    assert any("By visiting or using QuickKart" in ln for ln in errors)
    assert all("Cite:" in ln for ln in errors)


def test_escape_keeps_commands_single_line():
    assert ci._escape("a%b\nc") == "a%25b%0Ac"


def test_summary_written_when_env_set(tmp_path, monkeypatch, capsys):
    target = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(target))
    code = main(["check", "--text", SEED, "--github", "--fail-on", "duty"])
    assert code == 2
    text = target.read_text(encoding="utf-8")
    assert "Legal duties:" in text and "Not legal advice" in text
    assert "::error" in capsys.readouterr().out


def test_report_only_mode_passes(monkeypatch):
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    assert main(["check", "--text", SEED, "--github", "--fail-on", "none"]) == 0


def test_action_and_example_exist():
    action = Path("action.yml").read_text(encoding="utf-8")
    assert "using: \"composite\"" in action and "--github" in action
    assert not Path(".github/workflows/dpdp-check.yml").exists()
    assert "swaritbkp/sahmati@main" in Path("docs/examples/dpdp-check.yml").read_text(encoding="utf-8")


def test_demo_page_is_synthetic_and_scannable():
    from sahmati.fetch import html_to_text
    from scripts.build_web import demo_page
    page = demo_page()
    assert "not a real company" in page
    text = html_to_text(page)[0]
    assert run_check(text).gaps("duty")
