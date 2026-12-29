
"""Static tracker check (rules E04, D03): which ad, analytics or session-replay tools a page's HTML loads
before the user does anything. Reads script/img/iframe sources and inline scripts only.
Blind spot: tags injected later by a tag manager or after a click do not show here."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

from .paths import RULES_DIR

DOMAINS_FILE = RULES_DIR / "packs" / "tracker_domains.txt"
INLINE = {
    r"\bfbq\(\s*['\"]init": "Meta Pixel (inline fbq init)",
    r"\bgtag\(\s*['\"]config": "Google tag (inline gtag config)",
    r"\bdataLayer\.push\(|GTM-[A-Z0-9]{4,}": "Google Tag Manager container",
    r"\bmixpanel\.init\(": "Mixpanel (inline init)",
    r"\bclarity\(|clarity\.ms/tag": "Microsoft Clarity",
    r"\bhj\(\s*['\"]|_hjSettings": "Hotjar",
    r"\bttq\.load\(": "TikTok Pixel",
    r"_linkedin_partner_id": "LinkedIn Insight tag",
}
BLIND_SPOT = "Static check of the page HTML. Tags a tag manager adds later, or that load after a click, are not seen."


@dataclass
class TrackerScan:
    hits: list[str] = field(default_factory=list)

    @property
    def found(self) -> bool:
        return bool(self.hits)


def load_domains(path: Path = DOMAINS_FILE) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")]


class _P(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.srcs: list[str] = []
        self.inline: list[str] = []
        self._in_script = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "img", "iframe") and a.get("src"):
            self.srcs.append(a["src"] or "")
        self._in_script = tag == "script" and not a.get("src")

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False

    def handle_data(self, data):
        if self._in_script and data.strip():
            self.inline.append(data)


def scan_html(html: str, domains: list[str] | None = None) -> TrackerScan:
    domains = domains if domains is not None else load_domains()
    p = _P()
    p.feed(html)
    hits: list[str] = []
    for src in p.srcs:
        for d in domains:
            if d in src and f"loads {d}" not in hits:
                hits.append(f"loads {d}")
    joined = "\n".join(p.inline)
    for pat, name in INLINE.items():
        if re.search(pat, joined) and name not in hits:
            hits.append(name)
    return TrackerScan(hits)
