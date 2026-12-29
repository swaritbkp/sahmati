
"""Consent kit: a drop-in privacy choices panel (withdraw + nominate) and the consent record schema.
Purposes start OFF unless needed for the service the person asked for (no pre-ticked boxes)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .paths import SCHEMA_DIR, TEMPLATES_DIR

PANEL = TEMPLATES_DIR / "kit" / "consent_panel.html"
SCHEMA = SCHEMA_DIR / "consent_record.schema.json"


def _purposes(spec: str) -> list[dict]:
    """'Order updates*, Offers on WhatsApp' -> list; a trailing * marks a purpose needed for the service."""
    out = []
    for raw in [s.strip() for s in spec.split(",") if s.strip()]:
        req = raw.endswith("*")
        label = raw.rstrip("*").strip()
        out.append({"id": re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_"), "label": label, "required": req})
    return out


def _safe(s: str) -> str:
    return re.sub(r"[<>\"`]", "", s)


def build_panel(company: str, email: str, purposes: str, version: str = "v1", route: str = "Settings > Privacy") -> str:
    html = PANEL.read_text(encoding="utf-8")
    subs = {"__COMPANY__": _safe(company), "__EMAIL__": _safe(email), "__VERSION__": _safe(version),
            "__ROUTE__": _safe(route), "__PURPOSES__": json.dumps(_purposes(_safe(purposes)), ensure_ascii=False)}
    for k, v in subs.items():
        html = html.replace(k, v)
    return html


def write_kit(outdir: str, **kw) -> list[Path]:
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    panel = out / "consent_panel.html"
    panel.write_text(build_panel(**kw), encoding="utf-8")
    schema = out / "consent_record.schema.json"
    schema.write_text(SCHEMA.read_text(encoding="utf-8"), encoding="utf-8")
    return [panel, schema]
