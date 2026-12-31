"""Build web/index.html: one static, client-side page (no server, nothing uploaded).
Embeds the rule pack, patterns, actions, tracker list, consent panel and coded 81-notice aggregates as JSON."""
import csv
import json
from pathlib import Path

from sahmati.irys import PROMPT
from sahmati.kit import PANEL
from sahmati.rules import load_actions, load_pack, load_patterns
from sahmati.trackers import INLINE, load_domains

ROOT = Path(__file__).resolve().parent.parent


def state() -> dict:
    """Aggregates only (no rows, no brands) from the 81-notice read (23-25 Dec 2026).
    Headline figures reflect the final Ch 01 report after hand-reading the 4 notices Irys could not open.
    Sector rows reflect the Dec 24 coded subset (77 Irys + 4 rule-reader) since per-sector hand-read deltas are not split in the public CSV."""
    rows = list(csv.DictReader(open(ROOT / "eval" / "real" / "sample3_aggregates.csv", encoding="utf-8")))
    tot_n = sum(int(r["n"]) for r in rows)
    sec = [{"name": r["group"], "n": int(r["n"]), "deemed": int(r["deemed"]), "inproduct": int(r["inproduct"]),
            "names_dpdp": int(r["names_dpdp"])} for r in rows]
    head = [
        ("Say \"by using our service, you agree\"", 65),
        ("Name the DPDP Act", 21),
        ("Mention nominating someone", 13),
        ("State a reply period for complaints", 11),
        ("Promise to tell users about a breach", 10),
        ("Mention the Data Protection Board", 9),
        ("Let users withdraw inside the product", 6),
    ]
    return {"n": tot_n, "deemed": 65, "inproduct": 6, "mean_score": "1.1 of 7", "headline": head, "sectors": sec}


def build() -> str:
    pack = load_pack()
    rules = [{"id": r.id, "title": r.title, "tier": r.tier, "cite": r.cite, "fix": r.fix}
             for r in pack.rules if r.kind == "notice" and r.id not in ("N11", "N12")]
    data = {"rules": rules, "patterns": load_patterns(), "actions": load_actions(), "trackers": load_domains(),
            "inline": [[p, n] for p, n in INLINE.items()], "panel": PANEL.read_text(encoding="utf-8"),
            "irys_prompt": PROMPT, "state": state()}
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tpl = (ROOT / "web" / "template.html").read_text(encoding="utf-8")
    return tpl.replace("/*DATA*/", blob).replace("/*APP*/", (ROOT / "web" / "app.js").read_text(encoding="utf-8"))


def demo_page() -> str:
    """A synthetic notice (QuickKart, a made-up store) served by the site, so a live URL scan names no real company."""
    import html
    src = (ROOT / "eval" / "seeds" / "N01_quickkart.md").read_text(encoding="utf-8")
    blocks = []
    for ln in src.splitlines():
        s = ln.strip()
        if not s:
            continue
        if s.startswith("## "):
            blocks.append(f"<h2>{html.escape(s[3:])}</h2>")
        elif s.startswith("# "):
            blocks.append(f"<h1>{html.escape(s[2:])}</h1>")
        else:
            blocks.append(f"<p>{html.escape(s)}</p>")
    css = (
        "body{margin:0;background:#fff;color:#14213D;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6}"
        ".wrap{max-width:760px;margin:0 auto;padding:24px 16px 48px;border-top:6px solid #E76F00}"
        ".back{display:inline-block;margin-bottom:14px;color:#14213D;font-weight:600;text-decoration:none}"
        ".back:hover{text-decoration:underline}"
        ".banner{background:#F3F1EC;border-left:4px solid #E76F00;padding:10px 14px;border-radius:6px;font-size:14px;margin:12px 0 20px}"
        "h1{font-size:24px;margin:6px 0 10px}h2{font-size:18px;margin:22px 0 8px}"
    )
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>QuickKart privacy policy (synthetic demo)</title>'
        f'<style>{css}</style></head><body><main class="wrap">'
        '<a class="back" href="../">← Back to Sahmati live checker</a>'
        '<div class="banner"><b>Synthetic demo page for Sahmati. QuickKart is not a real company. Not legal advice.</b></div>'
        + "".join(blocks)
        + "</main></body></html>"
    )


if __name__ == "__main__":
    (ROOT / "web" / "demo").mkdir(exist_ok=True)
    (ROOT / "web" / "demo" / "privacy-policy.html").write_text(demo_page(), encoding="utf-8")
    html_out = build()
    (ROOT / "web" / "index.html").write_text(html_out, encoding="utf-8")
    print("wrote web/index.html", len(html_out), "bytes")
