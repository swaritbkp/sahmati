
"""Hand-off pack for a deep review in Irys (or any legal AI or lawyer).
Sahmati is the fast first pass on what a page says; the deep review covers what a notice check cannot:
vendor contracts, retention schedules, cross-border terms and whether practice matches the notice."""
from __future__ import annotations

from . import DISCLAIMER
from .check import Result

PROMPT = """You are reviewing an Indian business's readiness for the DPDP Act 2023 and DPDP Rules 2025 (G.S.R. 846(E)).
A first-pass checker (Sahmati) read the visible privacy notice and sign-up screen and found the gaps below.
For each gap: (1) confirm or reject it, citing the section or rule; (2) give replacement text in plain English;
(3) say what evidence the business should keep (for example consent records under s6(10)).
Then review the attached vendor contracts and data-sharing terms against s8(2), s8(5)-(7) and Rules 6-8, and list
anything the notice promises that the contracts do not support. Quote the documents; do not assume facts not in them."""


def handoff(res: Result, source: str = "") -> str:
    out = [f"# Irys hand-off: {source or res.source or 'DPDP notice'}", "", f"_{DISCLAIMER}_", "",
           "## 1. Paste this prompt into Irys Workbench (Thorough)", "", "```", PROMPT, "```", "",
           "## 2. Gaps Sahmati found (quote or \"not found on page\")", ""]
    gaps = res.gaps()
    for f in gaps:
        quote = f'"{f.quotes[0][:200]}"' if f.quotes else "not found on page"
        out.append(f"- **{f.rule.id} {f.rule.title}** ({f.rule.tier}; {'; '.join(f.rule.cite)}): {quote}")
    if not gaps:
        out.append("- No gaps found in the visible text. Ask Irys to review contracts and practice instead.")
    out += ["", "## 3. Attach in Irys", "", "- The full privacy notice and terms of use",
            "- Vendor and processor contracts (payment, cloud, messaging, analytics, ad partners)",
            "- The sign-up screen and the privacy settings screen (screenshots)", ""]
    return "\n".join(out)
