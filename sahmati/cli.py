
"""Command line: sahmati check | batch | blackboard | swarm | swarm-bench | kit | rules-table. Stdlib argparse only."""
from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.error
from pathlib import Path

from . import DISCLAIMER, blackboard, ci, report, swarm
from .brief import brief_html
from .check import Result, run_check
from .fetch import fetch_error, find_privacy_link, get, html_to_text
from .forms import FormView, read_form
from .irys import handoff
from .kit import write_kit
from .rules import load_pack
from .trackers import scan_html

MODES = {"md": report.markdown, "json": report.as_json, "founder": report.founder, "pm": report.pm_csv}


def _load_input(args) -> tuple[str, FormView | None, str]:
    html = Path(args.html).read_text(encoding="utf-8") if getattr(args, "html", None) else None
    form = read_form(html) if html else None
    args.trackers = scan_html(html) if html else None
    if args.text:
        return Path(args.text).read_text(encoding="utf-8"), form, args.text
    page = get(args.url)
    text, links = html_to_text(page)
    form = form or read_form(page)
    args.trackers = args.trackers or scan_html(page)
    link = find_privacy_link(args.url, links)
    if link:
        text, _ = html_to_text(get(link))
        return text, form, f"{args.url} (notice read from {link})"
    return text, form, args.url


def _checked(args) -> tuple[Result, str, str] | None:
    """Load the notice (file or URL) and run the check; print a one-line reason and return None if loading fails."""
    try:
        text, form, src = _load_input(args)
    except FileNotFoundError as err:
        sys.stderr.write(f"File not found: {err.filename}\n")
        return None
    except (urllib.error.URLError, TimeoutError, ValueError) as err:
        sys.stderr.write(fetch_error(args.url or "", err) + "\n")
        return None
    res = run_check(text, form=form, sector=args.sector, under_18=args.under_18, source=src, trackers=args.trackers)
    return res, text, src


def cmd_check(args) -> int:
    loaded = _checked(args)
    if loaded is None:
        return 3
    res, text, src = loaded
    if args.for_ == "adviser":
        out = report.adviser(res, src)
    elif args.for_ == "irys":
        out = handoff(res, src)
    else:
        out = MODES["pm" if args.for_ == "pm" else ("founder" if args.for_ == "founder" else args.format)](res)
    sys.stdout.write(out)
    if args.github:
        ci.emit(res, args.text or "")
    if args.fail_on == "duty" and res.gaps("duty"):
        return 2
    return 0


def cmd_batch(args) -> int:
    rows = []
    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)
    with open(args.csv, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            loc = row["url"]
            try:
                text = Path(loc).read_text(encoding="utf-8") if Path(loc).exists() else html_to_text(get(loc))[0]
            except (urllib.error.URLError, TimeoutError, ValueError) as err:
                sys.stderr.write(fetch_error(loc, err) + f" Skipped {row['client']}.\n")
                continue
            res = run_check(text, sector=row.get("sector") or None, under_18=row.get("under_18") or "no", source=row["client"])
            rows.append((row["client"], res))
            (outdir / f"{row['client']}.md").write_text(report.adviser(res, row["client"]), encoding="utf-8")
            (outdir / f"{row['client']}.html").write_text(brief_html(res, row["client"], args.firm), encoding="utf-8")
    summary = report.batch_summary(rows)
    (outdir / "summary.csv").write_text(summary, encoding="utf-8")
    sys.stdout.write(summary)
    return 0


def cmd_blackboard(args) -> int:
    loaded = _checked(args)
    if loaded is None:
        return 3
    res, text, src = loaded
    plan = blackboard.build_plan(res, text, src)
    if args.json:
        Path(args.json).write_text(json.dumps(plan, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"wrote {args.json}: {len(plan['entries'])} entries, {len(plan['signals'])} open questions. {DISCLAIMER}")
        return 0
    try:
        out = blackboard.seed(plan, blackboard.command(), Path.cwd())
    except (OSError, RuntimeError, ValueError) as err:
        sys.stderr.write(f"Could not reach Blackboard MCP ({err}). Install Node 18+ or use --json to save the board data.\n")
        return 3
    sys.stdout.write(blackboard.summary(out) + DISCLAIMER + "\n")
    return 0


def cmd_swarm(args) -> int:
    loaded = _checked(args)
    if loaded is None:
        return 3
    res, text, src = loaded
    folder = swarm.task_folder(res, text, src, Path(args.out), [Path(d) for d in args.docs])
    n_docs = 1 + len(args.docs)
    print(f"wrote swarm task {folder} ({len(res.gaps())} gaps, {n_docs} document{'s' if n_docs > 1 else ''}).")
    print(swarm.RUN_HINT.format(folder=folder.resolve()) + DISCLAIMER)
    return 0


def cmd_swarm_bench(args) -> int:
    ids = swarm.benchmark(Path(args.out))
    print(f"wrote {len(ids)} DPDP tasks, {13 * len(ids)} criteria, and manifest.json to {args.out}")
    return 0


def cmd_kit(args) -> int:
    files = write_kit(args.out, company=args.company, email=args.email, purposes=args.purposes,
                      version=args.version, route=args.route)
    print("wrote " + ", ".join(str(f) for f in files) + ". " + DISCLAIMER)
    return 0


def cmd_rules(_args) -> int:
    pack = load_pack(sector="d2c", under_18="yes")
    print("| ID | Rule | Tier | Cite |\n|---|---|---|---|")
    for r in pack.rules:
        print(f"| {r.id} | {r.title} | {r.tier} | {'; '.join(r.cite)} |")
    return 0


def _source_args(c) -> None:
    src = c.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="path to the privacy notice (text, Markdown or saved HTML text)")
    src.add_argument("--url", help="website or privacy page URL; Sahmati finds the privacy link")
    c.add_argument("--html", help="saved sign-up page HTML, for form rules F01-F04")
    c.add_argument("--sector", choices=["d2c", "edtech", "app"], default=None)
    c.add_argument("--under-18", dest="under_18", choices=["yes", "no", "not_sure"], default="no")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="sahmati", description="DPDP readiness checker. " + DISCLAIMER)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    _source_args(c)
    c.add_argument("--for", dest="for_", choices=["founder", "pm", "adviser", "irys"], default=None)
    c.add_argument("--format", choices=["md", "json"], default="md")
    c.add_argument("--fail-on", dest="fail_on", choices=["duty", "none"], default="none")
    c.add_argument("--github", action="store_true", help="add GitHub Actions annotations and a job summary")
    c.set_defaults(fn=cmd_check)
    b = sub.add_parser("batch")
    b.add_argument("csv")
    b.add_argument("--out", default="sahmati_reports")
    b.add_argument("--for", dest="for_", default="adviser")
    b.add_argument("--firm", default="", help="your firm's name for the top of each client brief")
    b.set_defaults(fn=cmd_batch)
    bb = sub.add_parser("blackboard", help="seed an Irys Blackboard MCP board with the findings, for a deep review")
    _source_args(bb)
    bb.add_argument("--json", help="write the board data to this file instead of calling Blackboard MCP (no Node needed)")
    bb.set_defaults(fn=cmd_blackboard)
    sw = sub.add_parser("swarm", help="write an Irys Stateful Swarms task folder for a deep review of the gaps")
    _source_args(sw)
    sw.add_argument("--out", default="sahmati_swarm_task")
    sw.add_argument("--docs", nargs="*", default=[], help="contracts or terms to add to source_documents/")
    sw.set_defaults(fn=cmd_swarm)
    sb = sub.add_parser("swarm-bench", help="write the DPDP benchmark task family for Irys Stateful Swarms")
    sb.add_argument("--out", default="contrib/irys-stateful-swarms/benchmarks/dpdp")
    sb.set_defaults(fn=cmd_swarm_bench)
    sub.add_parser("rules-table").set_defaults(fn=cmd_rules)
    k = sub.add_parser("kit", help="write a drop-in privacy choices panel and the consent record schema")
    k.add_argument("--company", required=True)
    k.add_argument("--email", required=True)
    k.add_argument("--purposes", required=True, help="comma list; end a purpose with * if the service needs it")
    k.add_argument("--version", default="v1")
    k.add_argument("--route", default="Settings > Privacy")
    k.add_argument("--out", default="sahmati_kit")
    k.set_defaults(fn=cmd_kit)
    args = p.parse_args(argv)
    return args.fn(args)


def app() -> None:  # console entry point
    raise SystemExit(main())


if __name__ == "__main__":
    app()
