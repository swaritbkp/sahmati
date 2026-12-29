
"""Load the rule pack, sector packs, keyword patterns and the gap-to-action map."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field, field_validator

from .paths import REPO as ROOT  # noqa: F401  (kept for callers that build repo paths)
from .paths import RULES_DIR, TEMPLATES_DIR


class Rule(BaseModel):
    id: str
    title: str
    kind: str
    cite: list[str] = Field(default_factory=list)
    severity: str = "medium"
    tier: str = "practice"
    fix: str = ""
    effort: str = "text"
    applies_from: str | None = None

    @field_validator("applies_from", mode="before")
    @classmethod
    def _date(cls, v):
        return None if v is None else str(v)
    intl_note: str | None = None
    caveat: str | None = None
    pack: str = "core"


class RulePack(BaseModel):
    version: str
    rules: list[Rule]

    def get(self, rule_id: str) -> Rule:
        for r in self.rules:
            if r.id == rule_id:
                return r
        raise KeyError(rule_id)


def _read(path: Path) -> dict[str, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_pack(sector: str | None = None, under_18: str = "no", rules_dir: Path = RULES_DIR) -> RulePack:
    core = _read(rules_dir / "dpdp_rules_v1.yaml")
    rules = [Rule(**r) for r in core["rules"]]
    extra: list[tuple[str, str]] = []
    if under_18 in ("yes", "not_sure"):
        extra.append(("edtech_children.yaml", "under_18"))
    if sector == "d2c":
        extra.append(("d2c_stack.yaml", "d2c"))
    for fname, tag in extra:
        for r in _read(rules_dir / "packs" / fname)["rules"]:
            rules.append(Rule(**{**r, "pack": tag}))
    for r in rules:
        if not r.cite and r.kind != "signal":
            raise ValueError(f"rule {r.id} has no citation")
    return RulePack(version=str(core["version"]), rules=rules)


def load_patterns(rules_dir: Path = RULES_DIR) -> dict[str, list[str]]:
    return _read(rules_dir / "keyword_patterns.yaml")["patterns"]


def load_actions(templates_dir: Path = TEMPLATES_DIR) -> dict[str, dict[str, str]]:
    return _read(templates_dir / "actions.yaml")["actions"]
