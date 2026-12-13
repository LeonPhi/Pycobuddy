"""Every rule has words, every pack uses only known placeholders, and symbols are safe for Tk."""
import json
import re
from pathlib import Path

import pycobuddy_core  # noqa: F401  (importing registers the syntax and runtime rules)
from pycobuddy_core.langpack import PACK_DIR
from pycobuddy_core.rules import RULES

ALLOWED = {"line", "col", "found", "suggested", "unicode_name", "codepoint", "name", "suggestion",
           "keyword", "bracket", "opened", "other", "op", "left", "right", "type", "func", "value",
           "key", "raw", "count", "folder"}
EXTRA_KEYS = ["generic", "note.syntax_first", "note.stopped_at_first_error", "note.turtle_done",
              "note.no_problems", "note.run_ok", "note.stopped", "note.closed", "ime.punctuation",
              "ime.space", "ime.digit", "ime.unknown_char", "NameError.undefined_name_plain"]
PACKS = ("en-kid", "zh-Hant", "ja")


def load(name):
    return json.loads((Path(PACK_DIR) / f"{name}.json").read_text(encoding="utf-8-sig"))


def test_every_rule_key_has_english_text():
    entries = load("en-kid")["entries"]
    for rule in RULES:
        assert rule.pack_key in entries, rule.pack_key


def test_the_extra_keys_exist_in_english():
    entries = load("en-kid")["entries"]
    for key in EXTRA_KEYS:
        assert key in entries, key


def test_only_known_placeholders_are_used():
    for name in PACKS:
        data = load(name)
        for key, entry in data["entries"].items():
            for field in ("clue_location", "what_happened", "how_to_investigate"):
                found = set(re.findall(r"\{(\w+)\}", entry[field]))
                assert found <= ALLOWED, f"{name} {key}.{field}: {sorted(found - ALLOWED)}"
        for key, text in data["ui"].items():
            assert set(re.findall(r"\{(\w+)\}", text)) <= ALLOWED, f"{name} ui.{key}"


def test_symbols_are_inside_the_basic_plane():
    """Tk on Windows can fail on characters above U+FFFF (newer emoji), so packs must avoid them."""
    for name in PACKS:
        text = (Path(PACK_DIR) / f"{name}.json").read_text(encoding="utf-8-sig")
        assert [c for c in text if ord(c) > 0xFFFF] == [], name


def test_every_entry_has_the_three_text_parts_and_a_symbol():
    for key, entry in load("en-kid")["entries"].items():
        assert entry["clue_location"] and entry["what_happened"] and entry["how_to_investigate"], key
        assert entry.get("emoji"), key
