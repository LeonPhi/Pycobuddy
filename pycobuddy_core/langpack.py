"""Language packs: all learner-facing text lives in JSON files, never in Python code.

Why this file exists: adding a language = adding one JSON file (no code changes).
If a translation is missing a key, we fall back to the English pack so the learner
never sees an empty message.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .diagnostics import Diagnostic, Explanation

PACK_DIR = Path(__file__).parent / "langpacks"
DEFAULT_LANG = "en-kid"


class _SafeDict(dict):
    """A missing {placeholder} stays visible instead of crashing the learner's screen."""
    def __missing__(self, key):
        return "{" + key + "}"


def _fill(text: str, values: dict) -> str:
    """Replace {name} placeholders that we know; leave every other brace alone.
 
    Used for code examples, which may contain braces of their own, e.g. {'a': 1}.
    """
    return re.sub(r"\{(\w+)\}", lambda m: str(values[m.group(1)]) if m.group(1) in values else m.group(0), text)


class LangPack:
    def __init__(self, data: dict, fallback: "LangPack | None" = None):
        self.meta = data["meta"]
        self.entries: dict[str, dict] = data["entries"]
        self.ui_strings: dict[str, str] = data.get("ui", {})
        self.fallback = fallback

    @property
    def lang(self) -> str:
        return self.meta["lang"]

    @classmethod
    def load(cls, code: str, folder: Path | str = PACK_DIR) -> "LangPack":
        """Load langpacks/<code>.json. Non-English packs fall back to English."""
        path = Path(folder) / f"{code}.json"
        # utf-8-sig also accepts files saved WITH a BOM (common on Windows editors/PowerShell).
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        fallback = cls.load(DEFAULT_LANG, folder) if code != DEFAULT_LANG else None
        return cls(data, fallback)

    def _find(self, key: str) -> tuple[dict, str] | None:
        """Look in this pack, then in the fallback. Returns (entry, language_it_came_from)."""
        if key in self.entries:
            return self.entries[key], self.lang
        if self.fallback is not None:
            return self.fallback._find(key)
        return None

    def ui(self, name: str) -> str:
        """Small interface strings such as button or label text."""
        if name in self.ui_strings:
            return self.ui_strings[name]
        if self.fallback is not None:
            return self.fallback.ui(name)
        return name

    def explain_key(self, key: str, values: dict | None = None) -> Explanation:
        """Build an Explanation from a pack key (used for notes and by explain())."""
        found = self._find(key)
        fallback_used = found is None
        if found is None:
            found = self._find("generic")
        if found is None:
            raise KeyError("Language packs must contain a 'generic' entry")
        entry, lang_used = found
        fill = _SafeDict(values or {})
        return Explanation(
            pack_key=key,
            lang_used=lang_used,
            stage=None,
            certainty=None,
            error_type="",
            span=None,
            clue_location=entry["clue_location"].format_map(fill),
            what_happened=entry["what_happened"].format_map(fill),
            how_to_investigate=entry["how_to_investigate"].format_map(fill),
            technical="",
            fallback_used=fallback_used,
            emoji=entry.get("emoji", ""),
            example_bad=_fill(entry.get("example_bad", ""), values or {}),
            example_good=_fill(entry.get("example_good", ""), values or {}),
        )

    def explain(self, diag: Diagnostic) -> Explanation:
        """Turn one Diagnostic into learner-facing text."""
        values = {
            "line": diag.span.line if diag.span else "?",
            "col": diag.span.col if diag.span else "?",
            "raw": diag.raw_message,
        }
        values.update(diag.details)
        exp = self.explain_key(diag.pack_key, values)
        exp.stage = diag.stage
        exp.certainty = diag.certainty
        exp.error_type = diag.error_type
        exp.span = diag.span
        exp.technical = diag.raw_message
        exp.fix = diag.fix
        return exp
