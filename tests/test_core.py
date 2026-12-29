
from pathlib import Path

import pytest

from sahmati import report
from sahmati.check import run_check
from sahmati.cli import main
from sahmati.forms import read_form
from sahmati.readers.keyword import KeywordReader
from sahmati.rules import load_actions, load_pack, load_patterns
from sahmati.split import sentences
from sahmati.verdict import GAP, NA, PASS

SEEDS = Path(__file__).resolve().parent.parent / "eval" / "seeds"
QUICK = (SEEDS / "N01_quickkart.md").read_text(encoding="utf-8")
PADHAI = (SEEDS / "N02_padhaipal.md").read_text(encoding="utf-8")


def by_id(res):
    return {f.rule.id: f for f in res.findings}


def test_every_scored_rule_cites_law_and_has_action():
    pack = load_pack(sector="d2c", under_18="yes")
    acts = load_actions()
    for r in pack.rules:
        if r.kind != "signal":
            assert r.cite, r.id
        if r.pack == "core" and r.kind != "signal":
            assert r.id in acts, r.id
    assert {"E01", "D02"} <= {r.id for r in pack.rules}


def test_packs_switch_on_only_when_asked():
    ids = {r.id for r in load_pack().rules}
    assert "E01" not in ids and "D01" not in ids


def test_reader_returns_exact_quotes_only():
    reader = KeywordReader(load_patterns())
    out = reader.read(QUICK, ["N04", "N05", "N08"])
    assert all(q in QUICK for qs in out.values() for q in qs)
    assert out["N08"] == []


def test_deemed_consent_is_gap_and_email_only_withdrawal_is_gap():
    f = by_id(run_check(QUICK))
    assert f["N04"].verdict == GAP and "consent" in f["N04"].quotes[0]
    assert f["N05"].verdict == GAP and f["N05"].note == "only by email or writing"
    assert f["N08"].verdict == GAP


def test_good_notice_scores_high_and_children_rules_apply():
    res = run_check(PADHAI, under_18="yes")
    f = by_id(res)
    assert f["N05"].verdict == PASS and f["N11"].verdict == PASS
    met, total = res.score("duty")
    assert met / total >= 0.8


def test_children_rules_not_applicable_for_adult_service():
    assert by_id(run_check(QUICK))["N11"].verdict == NA


def test_grievance_days_parsing():
    f = by_id(run_check("Grievance Officer: A, a@b.in. We reply within 120 days."))
    assert f["N10"].verdict == GAP and f["N10"].note == "120 days"
    f = by_id(run_check("Grievance Officer: A, a@b.in. We respond within one month."))
    assert f["N10"].verdict == PASS


def test_vague_retention_is_not_a_pass():
    assert by_id(run_check("We retain information for as long as necessary."))["N13"].verdict == GAP


def test_signals_flag_old_law_and_dates():
    f = by_id(run_check(QUICK))
    assert f["S02"].verdict == "flag" and f["S04"].verdict == GAP


def test_form_rules_catch_preticked_and_bundled_box():
    html = '<form><input type="checkbox" checked><label>I consent to Brand &amp; PayCo for login &amp; offers</label><a href="/privacy">Privacy</a></form>'
    f = by_id(run_check(QUICK, form=read_form(html), sector="d2c"))
    assert f["F01"].verdict == GAP and f["F02"].verdict == GAP and f["F03"].verdict == PASS
    assert f["D02"].verdict == GAP
    clean = '<form><input type="checkbox"><label>Email me offers</label><p>Phone: to send your delivery OTP</p></form>'
    f = by_id(run_check(QUICK, form=read_form(clean)))
    assert f["F01"].verdict == PASS and f["F02"].verdict == PASS and f["F04"].verdict == PASS and f["F03"].verdict == GAP


def test_no_form_means_not_applicable():
    assert by_id(run_check(QUICK))["F01"].verdict == NA


def test_reports_for_three_users():
    res = run_check(QUICK, sector="d2c", source="QuickKart")
    fo = report.founder(res)
    assert "1." in fo and "Not legal advice" in fo and "founder_toolkit/B_signup_microcopy.md" in fo
    pm = report.pm_csv(res)
    assert pm.splitlines()[0].startswith("Summary") and "Given" in pm
    adv = report.adviser(res, "QuickKart")
    assert "not a legal opinion" in adv and "13 May 2027" in adv
    assert '"disclaimer"' in report.as_json(res)
    assert "| N04" in report.markdown(res)


def test_split_sentences():
    assert sentences("One. Two!\nThree") == ["One.", "Two!", "Three"]


def test_cli_check_and_fail_on_duty(capsys):
    assert main(["check", "--text", str(SEEDS / "N01_quickkart.md"), "--fail-on", "duty"]) == 2
    assert "Sahmati report" in capsys.readouterr().out
    assert main(["check", "--text", str(SEEDS / "N01_quickkart.md"), "--for", "pm"]) == 0
    assert main(["check", "--text", str(SEEDS / "N01_quickkart.md"), "--for", "adviser"]) == 0
    assert main(["check", "--text", str(SEEDS / "N01_quickkart.md"), "--format", "json"]) == 0
    assert main(["rules-table"]) == 0


def test_cli_batch_ranks_clients(tmp_path, monkeypatch):
    root = SEEDS.parent.parent
    monkeypatch.chdir(root)
    assert main(["batch", "eval/seeds/clients_demo.csv", "--out", str(tmp_path)]) == 0
    summary = (tmp_path / "summary.csv").read_text().splitlines()
    assert summary[0].startswith("client") and len(summary) == 6
    assert (tmp_path / "PadhaiPal.md").exists()


@pytest.mark.parametrize("min_score", [0.92])
def test_eval_beats_irys_baseline(min_score):
    import csv

    from eval.run_eval import answers
    rows = list(csv.DictReader(open(SEEDS / "labels_human_13q.csv", encoding="utf-8")))
    ok = n = 0
    for r in rows:
        a = answers((SEEDS / f"{r['notice']}.md").read_text(encoding="utf-8"))
        for q in a:
            n += 1
            ok += a[q] == r[q]
    assert ok / n >= min_score
