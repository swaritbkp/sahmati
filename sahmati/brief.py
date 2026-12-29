
"""CA/CS client brief: a print-ready HTML page (open it and Save as PDF). White-label: the firm's name goes on top."""
from __future__ import annotations

import html as h

from . import DISCLAIMER
from .check import Result
from .rules import load_actions

CSS = """body{font:13px/1.5 system-ui,sans-serif;color:#14213D;max-width:760px;margin:24px auto;padding:0 18px}
h1{font-size:20px;border-top:5px solid #E76F00;padding-top:10px}h2{font-size:15px;margin-top:18px}
.s{display:flex;gap:28px}.s b{font-size:26px;display:block}.m{color:#5B6170;font-size:12px}
li{margin:3px 0}@media print{body{margin:0}}"""
CHECKLIST = ["Fix every legal-duty gap below in the notice and sign-up screen.",
             "Make withdrawal work inside the product, not only by email (s6(4)).",
             "Start keeping consent records: notice version, purposes, time, withdrawal (s6(10)).",
             "Name a contact for privacy questions and state a reply period of 90 days or less (Rule 14(3)).",
             "Write the breach plan: tell affected users and the Board; full Board report within 72 hours (s8(6); Rule 7).",
             "Re-run Sahmati after changes and keep the report on file."]


def _items(findings, acts) -> str:
    rows = [f"<li>{h.escape(acts.get(f.rule.id, {}).get('agency', f.rule.title))} <span class='m'>"
            f"({h.escape('; '.join(f.rule.cite))})</span></li>" for f in findings]
    return "<ul>" + ("".join(rows) or "<li>None found in the visible text.</li>") + "</ul>"


def brief_html(res: Result, client: str, firm: str = "") -> str:
    acts = load_actions()
    duty, prac = res.gaps("duty"), res.gaps("practice")
    dp, dn = res.score("duty")
    pp, pn = res.score("practice")
    head = f"{h.escape(firm)} · " if firm else ""
    body = [f"<h1>{head}DPDP readiness brief: {h.escape(client)}</h1>",
            f"<p class='m'>{h.escape(DISCLAIMER)} We reviewed the visible privacy notice and sign-up screen only, "
            "not how data is handled in practice. Most DPDP duties apply from 13 May 2027.</p>",
            f"<div class='s'><div><b>{dp}/{dn}</b>legal duties met</div><div><b>{pp}/{pn}</b>good practice met</div></div>",
            "<h2>Legal-duty gaps (fix by 13 May 2027)</h2>", _items(duty, acts),
            "<h2>Good-practice gaps</h2>", _items(prac, acts),
            "<h2>90-day plan</h2><ol>" + "".join(f"<li>{h.escape(c)}</li>" for c in CHECKLIST) + "</ol>",
            "<p class='m'>Penalty ceilings in the Act's Schedule go up to ₹250 crore per breach for security failures; "
            "the Board weighs size, harm and conduct (s33(2)). This brief is not a legal opinion.</p>"]
    return f"<!doctype html><html><head><meta charset='utf-8'><title>DPDP brief: {h.escape(client)}</title>" \
           f"<style>{CSS}</style></head><body>{''.join(body)}</body></html>"
