
"""Fetch a page and find its privacy link (stdlib urllib). Network use is optional; tests mark it."""
from __future__ import annotations

import re
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin

UA = "Sahmati/1.0 (DPDP readiness checker; +https://github.com/)"


def get(url: str, timeout: int = 10, cap: int = 2_000_000) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (user-supplied URL is the point)
        return r.read(cap).decode("utf-8", "replace")


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts: list[str] = []
        self.links: list[tuple[str, str]] = []
        self._href: str | None = None

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag == "a":
            self._href = dict(attrs).get("href")
        if tag in ("p", "li", "h1", "h2", "h3", "h4", "br", "div", "tr"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip -= 1
        if tag == "a":
            self._href = None

    def handle_data(self, data):
        if self.skip:
            return
        self.parts.append(data)
        if self._href:
            self.links.append((self._href, data.strip()))


def html_to_text(html: str) -> tuple[str, list[tuple[str, str]]]:
    p = _Text()
    p.feed(html)
    text = re.sub(r"[ \t]+", " ", "".join(p.parts))
    return re.sub(r"\n\s*\n+", "\n", text).strip(), p.links


def find_privacy_link(base: str, links: list[tuple[str, str]]) -> str | None:
    """First link that looks like the privacy notice, ignoring in-page anchors (#section) on the same page."""
    here = urldefrag(base).url
    for href, label in links:
        if not re.search(r"privacy|data[- ]protection", (href or "") + " " + label, re.I):
            continue
        target = urldefrag(urljoin(base, href or "")).url
        if target != here:
            return target
    return None


def fetch_error(url: str, err: Exception) -> str:
    """One friendly line for a failed fetch (no traceback)."""
    code = getattr(err, "code", None)
    if code in (401, 403, 429, 503):
        return f"sahmati: {url} blocked the fetch (HTTP {code}). Paste the page text into a file and use --text instead."
    if code:
        return f"sahmati: {url} returned HTTP {code}. Check the address, or paste the page text and use --text."
    return f"sahmati: could not reach {url} ({getattr(err, 'reason', err)}). Check the address, or use --text."
