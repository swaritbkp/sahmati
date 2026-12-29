
"""Tests for M5: tracker check, Irys hand-off, consent kit, client brief, benchmark scorer."""
import json
from pathlib import Path

from sahmati.brief import brief_html
from sahmati.check import run_check
from sahmati.cli import main
from sahmati.irys import handoff
from sahmati.kit import _purposes, build_panel, write_kit
from sahmati.trackers import scan_html

SEEDS = Path(__file__).resolve().parent.parent / "eval" / "seeds"
QK = (SEEDS / "N01_quickkart.md").read_text(encoding="utf-8")
DIRTY = (SEEDS / "signup" / "padhaipal_signup.html").read_text(encoding="utf-8")
CLEAN = (SEEDS / "signup" / "clean_signup.html").read_text(encoding="utf-8")


def test_tracker_scan_finds_pixel_and_tag():
    hits = scan_html(DIRTY).hits
    assert "loads connect.facebook.net" in hits
    assert "Meta Pixel (inline fbq init)" in hits
    assert any("Google" in h for h in hits)


def test_tracker_scan_clean_page():
    assert not scan_html(CLEAN).found


def test_runtime_rule_decided_from_html():
    gap = run_check(QK, under_18="yes", trackers=scan_html(DIRTY))
    e04 = next(f for f in gap.findings if f.rule.id == "E04")
    assert e04.verdict == "gap" and e04.quotes and "tag manager" in e04.note
    ok = run_check(QK, under_18="yes", trackers=scan_html(CLEAN))
    assert next(f for f in ok.findings if f.rule.id == "E04").verdict == "pass"
    none = run_check(QK, under_18="yes")
    assert next(f for f in none.findings if f.rule.id == "E04").verdict == "not_applicable"


def test_irys_handoff_lists_every_gap():
    res = run_check(QK)
    out = handoff(res, "QuickKart")
    assert "Not legal advice" in out and "Irys Workbench" in out
    for f in res.gaps():
        assert f.rule.id in out
    assert "not found on page" in out


def test_kit_purposes_and_panel(tmp_path):
    ps = _purposes("Order updates*, Offers on <b>WhatsApp</b>")
    assert ps[0]["required"] and not ps[1]["required"]
    html = build_panel("QuickKart", "privacy@q.example", "Order updates*, Offers")
    assert "Withdraw all optional consent" in html and "Nominate someone" in html and "__" not in html
    files = write_kit(str(tmp_path), company="Q", email="e@q.example", purposes="A*, B")
    schema = json.loads(files[1].read_text(encoding="utf-8"))
    assert "notice_version" in schema["required"]


def test_brief_html_has_scope_and_firm():
    out = brief_html(run_check(QK), "QuickKart", firm="Sharma & Co")
    assert "Sharma &amp; Co" in out and "Not legal advice" in out and "13 May 2027" in out


def test_cli_kit_irys_and_batch(tmp_path, capsys):
    assert main(["kit", "--company", "Q", "--email", "e@q.example", "--purposes", "A*,B", "--out", str(tmp_path / "k")]) == 0
    assert main(["check", "--text", str(SEEDS / "N01_quickkart.md"), "--for", "irys"]) == 0
    assert main(["check", "--text", str(SEEDS / "N02_padhaipal.md"), "--under-18", "yes",
                 "--html", str(SEEDS / "signup" / "padhaipal_signup.html")]) == 0
    assert "connect.facebook.net" in capsys.readouterr().out
    assert main(["batch", str(SEEDS / "clients_demo.csv"), "--out", str(tmp_path / "b"), "--firm", "F"]) == 0
    assert (tmp_path / "b" / "QuickKart.html").exists()


def test_benchmark_scores_and_custom_reader(tmp_path, monkeypatch):
    import benchmark.score as bs
    from benchmark.score import keyword_answers, main, score
    monkeypatch.setattr(bs, "OUT", tmp_path / "LB.md")
    assert score(keyword_answers()) == (127, 130)
    f = tmp_path / "a.csv"
    f.write_text("notice,question,answer\nN01_quickkart,q1_items,Y\n", encoding="utf-8")
    assert main(["--answers", str(f), "--name", "Tiny"]) == 0


def test_web_build_embeds_data_and_no_brands():
    from scripts.build_web import build, state
    s = state()
    assert s["n"] == 81 and s["deemed"] == 65 and s["inproduct"] == 6
    html = build()
    assert "/*DATA*/" not in html and "/*APP*/" not in html and "Not legal advice" in html
    import os
    from pathlib import Path
    # Verify only aggregate counts (no row-level URLs or brand identifiers) are embedded in State of DPDP.
    assert "home_url" not in html.lower() and "scan_sites" not in html.lower()
    bl = os.environ.get("SAHMATI_PRIVATE_BLOCKLIST")
    if bl and Path(bl).exists():
        for term in Path(bl).read_text(encoding="utf-8").splitlines():
            t = term.strip().lower()
            if len(t) >= 4:
                assert t not in html.lower()


def test_privacy_link_ignores_same_page_anchor():
    from sahmati.fetch import find_privacy_link
    base = "https://example.in/legal/privacy"
    links = [("#2-uses-of-personal-data-permitted-under-applicable-data-protection-laws", "Uses"), ("/about", "About")]
    assert find_privacy_link(base, links) is None
    assert find_privacy_link("https://example.in/", [("/privacy#top", "Privacy")]) == "https://example.in/privacy"


def test_url_source_label_is_the_url_given(monkeypatch, capsys):
    import sahmati.cli as cli
    page = '<html><body><h1>Privacy</h1><a href="#2-data-protection-laws">Uses</a><p>We collect your name.</p></body></html>'
    monkeypatch.setattr(cli, "get", lambda url: page)
    assert cli.main(["check", "--url", "https://example.in/legal/privacy", "--for", "founder"]) == 0
    out = capsys.readouterr().out
    assert "to-do list https://example.in/legal/privacy\n" in out and "#2-" not in out


def test_blocked_fetch_is_one_friendly_line(monkeypatch, capsys):
    import urllib.error

    import sahmati.cli as cli

    def boom(url):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(cli, "get", boom)
    assert cli.main(["check", "--url", "https://example.in/login"]) == 3
    err = capsys.readouterr().err
    assert "blocked the fetch (HTTP 403)" in err and "--text" in err and "Traceback" not in err
    monkeypatch.setattr(cli, "get", lambda url: (_ for _ in ()).throw(urllib.error.URLError("no route")))
    assert cli.main(["check", "--url", "https://nope.example"]) == 3
    assert "could not reach" in capsys.readouterr().err


def test_batch_skips_blocked_site(monkeypatch, tmp_path, capsys):
    import urllib.error

    import sahmati.cli as cli
    csvf = tmp_path / "c.csv"
    csvf.write_text(f"client,url,sector,under_18\nGood,{SEEDS / 'N01_quickkart.md'},d2c,no\nBlocked,https://x.example,,no\n", encoding="utf-8")

    def boom(url):
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(cli, "get", boom)
    assert cli.main(["batch", str(csvf), "--out", str(tmp_path / "o")]) == 0
    cap = capsys.readouterr()
    assert "Skipped Blocked" in cap.err and "Good" in cap.out
