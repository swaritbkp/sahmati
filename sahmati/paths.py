
"""Where the data files live: the repo folders in a checkout, or the copies packed into an installed wheel.
The rule pack stays data in rules/ (CLAUDE.md rule 8); the wheel ships it as sahmati/_rules and friends."""
from __future__ import annotations

from pathlib import Path

PKG = Path(__file__).resolve().parent
REPO = PKG.parent
_IN_REPO = (REPO / "rules" / "dpdp_rules_v1.yaml").exists()


def _dir(repo_rel: str, packed: str) -> Path:
    return REPO / repo_rel if _IN_REPO else PKG / packed


RULES_DIR = _dir("rules", "_rules")
TEMPLATES_DIR = _dir("templates", "_templates")
SCHEMA_DIR = _dir("schema", "_schema")
SEEDS_DIR = _dir("eval/seeds", "_seeds")
