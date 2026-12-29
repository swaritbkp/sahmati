"""v1.5 hardening tests: empty/malformed HTML resilience, _pending collision regression, and CLI/MCP smoke checks."""
import json
from pathlib import Path

from sahmati import blackboard, check, fetch, forms, irys, split, trackers

ROOT = Path(__file__).resolve().parent.parent


def test_forms_read_form_empty_and_malformed_html():
    assert forms.read_form("").checkboxes == []
    assert forms.read_form("   \n\t  ").has_form is False
    # Regression for Python 3.12+ HTMLParser._pending collision
    broken = "<form><input type='checkbox' checked><label>I accept terms</label"
    fv = forms.read_form(broken)
    assert fv.has_form is True
    assert len(fv.checkboxes) == 1
    assert fv.checkboxes[0].checked is True
    assert "I accept terms" in fv.checkboxes[0].label


def test_forms_read_form_multiple_unclosed_checkboxes():
    html = "<form><input type='checkbox' checked aria-label='Marketing'><input type='checkbox' aria-label='Offers'>"
    fv = forms.read_form(html)
    assert len(fv.checkboxes) == 2
    assert fv.checkboxes[0].label == "Marketing"
    assert fv.checkboxes[1].label == "Offers"


def test_trackers_and_fetch_empty_and_garbage():
    for bad in ["", "   ", "<<<>>>\x00", "<!-- unclosed <script>alert(1)"]:
        ts = trackers.scan_html(bad)
        assert isinstance(ts.hits, list)
        text, links = fetch.html_to_text(bad)
        assert isinstance(text, str) and isinstance(links, list)
        sents = split.sentences(text)
        res = check.run_check(text, form=forms.read_form(bad), trackers=ts)
        assert len(res.findings) > 0
        assert isinstance(sents, list)


def test_irys_handoff_and_blackboard_plan_on_synthetic_notice():
    notice = (ROOT / "eval/seeds/N01_quickkart.md").read_text(encoding="utf-8")
    res = check.run_check(notice, source="N01_quickkart.md")
    pack = irys.handoff(res, source="N01_quickkart.md")
    assert "QuickKart" in pack or "N01_quickkart.md" in pack
    assert "Not legal advice" in pack or "not legal advice" in pack.lower()
    plan = blackboard.build_plan(res, notice, source="N01_quickkart.md")
    assert "task" in plan and "entries" in plan and "signals" in plan
    assert json.loads(json.dumps(plan))["entries"]
    assert "not legal advice" in plan["task"].lower()
