
"""Turn quotes into verdicts with plain code. The reader (rule-based keyword reader in v1.1) only quotes; it never decides."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .forms import FormView
from .rules import Rule

PASS, GAP, UNCLEAR, NA, FLAG, OK = "pass", "gap", "unclear", "not_applicable", "flag", "ok"
_DATA_ITEMS = r"name|e-?mail|phone|mobile|address|date of birth|location|payment|card|upi|device id|ip address|photo|gender|age|pan|aadhaa?r|bank account|passport|advertising id|gameplay|health|biometric|contacts|cookies"
_WORDS = {"one": 1, "two": 2, "three": 3, "fifteen": 15, "thirty": 30, "ninety": 90}
_INPRODUCT = re.compile(r"settings?\b|toggle|in[- ]app|preference (centre|center)|privacy choices|manage consent|unsubscribe link|one[- ]click|dashboard|\b\w+ ?> ?\w+", re.I)
_OPTIN = re.compile(r"\b(tick|check)\s?box|\bopt[- ]in\b|\bunticked\b", re.I)
_CONSENT_WORDS = re.compile(r"consent|agree|offer|marketing|promot|whatsapp|sms|newsletter|partner", re.I)
_BUNDLE = ["login|log in|sign in|account", "offer|marketing|promot|newsletter", "third|partner|& ", "whatsapp|sms|rcs"]


@dataclass
class Finding:
    rule: Rule
    verdict: str
    quotes: list[str] = field(default_factory=list)
    note: str = ""


def _count_items(quotes: list[str]) -> int:
    found: set[str] = set()
    for q in quotes:
        found.update(m.lower() for m in re.findall(rf"\b({_DATA_ITEMS})\b", q, re.I))
    return len(found)


def _days(quotes: list[str]) -> int | None:
    vals = []
    for q in quotes:
        for n, unit in re.findall(r"(\d{1,3}|one|two|three|fifteen|thirty|ninety)\s*(?:working\s*)?(days?|hours|weeks?|months?)", q, re.I):
            k = _WORDS.get(n.lower(), None) or int(n)
            u = unit.lower().rstrip("s")
            vals.append(k * {"day": 1, "hour": 0, "week": 7, "month": 30}[u] or 1)
    return min(vals) if vals else None


def _year(quotes: list[str]) -> int | None:
    ys = [int(y) for q in quotes for y in re.findall(r"\b(20\d\d)\b", q)]
    return max(ys) if ys else None


def decide_notice(rule: Rule, quotes: list[str], text: str) -> Finding:
    rid, q = rule.id, quotes
    if rid == "N01":
        n = _count_items(q)
        return Finding(rule, PASS if n >= 3 else (UNCLEAR if n else GAP), q, f"{n} data items named")
    if rid == "N02":
        return Finding(rule, PASS if len(q) >= 2 else (UNCLEAR if q else GAP), q)
    if rid == "N03":
        return Finding(rule, PASS if q else UNCLEAR, q[:1], "" if q else "could not tell if this is a standalone notice")
    if rid == "N04":
        if not q:
            return Finding(rule, PASS, [])
        return Finding(rule, UNCLEAR if _OPTIN.search(text) else GAP, q)
    if rid == "N05":
        inp = [s for s in q if _INPRODUCT.search(s)]
        return Finding(rule, PASS if inp else GAP, inp or q, "" if inp else ("only by email or writing" if q else "not found on page"))
    if rid == "N06":
        low = " ".join(q).lower()
        parts = [bool(re.search(p, low)) for p in (r"access|summary|copy", r"correct|update|complete|rectif", r"eras|delet")]
        return Finding(rule, PASS if all(parts) else (UNCLEAR if any(parts) else GAP), q)
    if rid == "N09":
        role = re.compile(r"officer|dpo|contact person|privacy contact", re.I)
        has_role, has_mail = any(role.search(s) for s in q), any("@" in s for s in q)
        return Finding(rule, PASS if (has_role and has_mail) else (UNCLEAR if q else GAP), q)
    if rid == "N10":
        d = _days(q)
        if d is None:
            return Finding(rule, GAP, q, "no reply period stated")
        return Finding(rule, PASS if d <= 90 else GAP, q, f"{d} days")
    if rid == "S02" or rid == "S03":
        return Finding(rule, FLAG if q else OK, q)
    if rid == "S04":
        y = _year(q)
        return Finding(rule, PASS if (y and y >= 2023) else GAP, q, f"year {y}" if y else "no date found")
    return Finding(rule, PASS if q else GAP, q, "" if q else "not found on page")


def decide_form(rule: Rule, form: FormView | None) -> Finding:
    if form is None or not form.has_form:
        return Finding(rule, NA, [], "no sign-up form given")
    boxes = form.checkboxes
    if rule.id in ("F01", "D02"):
        bad = [b.label for b in boxes if b.checked and _CONSENT_WORDS.search(b.label)]
        return Finding(rule, GAP if bad else PASS, bad, "pre-ticked consent box" if bad else "")
    if rule.id == "F02":
        bundled = [b.label for b in boxes if sum(bool(re.search(p, b.label, re.I)) for p in _BUNDLE) >= 2]
        return Finding(rule, GAP if bundled else PASS, bundled)
    if rule.id == "F03":
        links = [t for h, t in form.links if re.search("privacy", h + " " + t, re.I)]
        return Finding(rule, PASS if links else GAP, links)
    if rule.id == "F04":
        hit = re.search(r"\b(to|for|so that)\b[^.]{0,60}\b(deliver|verify|otp|order|send|contact)", form.text, re.I)
        return Finding(rule, PASS if hit else UNCLEAR, [hit.group(0)] if hit else [])
    return Finding(rule, NA, [])
