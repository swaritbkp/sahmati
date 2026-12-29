
"""Read a sign-up/login form from HTML (stdlib only): checkboxes, their labels, links, helper text."""
from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser


@dataclass
class Checkbox:
    checked: bool
    label: str


@dataclass
class FormView:
    checkboxes: list[Checkbox] = field(default_factory=list)
    links: list[tuple[str, str]] = field(default_factory=list)
    text: str = ""
    has_form: bool = False


class _P(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.view = FormView()
        self._pending_cb: dict | None = None
        self._label_buf: list[str] | None = None
        self._link: str | None = None
        self._texts: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.view.has_form = True
        if tag == "input" and (a.get("type") or "").lower() == "checkbox":
            if self._pending_cb is not None:
                self.view.checkboxes.append(Checkbox(**self._pending_cb))
            self._pending_cb = {"checked": "checked" in a, "label": a.get("aria-label") or ""}
            self._label_buf = []
        if tag == "label" and self._pending_cb is None:
            self._label_buf = []
        if tag == "a":
            self._link = a.get("href") or ""

    def handle_endtag(self, tag):
        if tag == "label" and self._label_buf is not None:
            label = " ".join(self._label_buf).strip()
            if self._pending_cb is not None:
                self._pending_cb["label"] = (self._pending_cb["label"] + " " + label).strip()
                self.view.checkboxes.append(Checkbox(**self._pending_cb))
                self._pending_cb = None
            self._label_buf = None
        if tag == "a":
            self._link = None

    def handle_data(self, data):
        d = data.strip()
        if not d:
            return
        self._texts.append(d)
        if self._label_buf is not None:
            self._label_buf.append(d)
        if self._link is not None:
            self.view.links.append((self._link, d))

    def close(self):
        super().close()
        if self._pending_cb is not None:
            if self._label_buf:
                label = " ".join(self._label_buf).strip()
                self._pending_cb["label"] = (self._pending_cb["label"] + " " + label).strip()
            self.view.checkboxes.append(Checkbox(**self._pending_cb))
            self._pending_cb = None
        self.view.text = " ".join(self._texts)


def read_form(html: str) -> FormView:
    if not html or not isinstance(html, str):
        return FormView()
    p = _P()
    p.feed(html)
    p.close()
    return p.view
