"""Step 6 check: every language pack must have the same keys, ui labels and placeholders as English."""
import json
import re
from pathlib import Path

from pycobuddy_core.langpack import PACK_DIR

FIELDS = ("clue_location", "what_happened", "how_to_investigate")


def load(name):
    return json.loads((Path(PACK_DIR) / f"{name}.json").read_text(encoding="utf-8-sig"))


def test_all_packs_have_the_same_entry_keys_as_english():
    english = set(load("en-kid")["entries"])
    for other in ("zh-Hant", "ja"):
        keys = set(load(other)["entries"])
        assert keys == english, f"{other}: missing {sorted(english - keys)}, extra {sorted(keys - english)}"


def test_ui_labels_are_complete():
    english = set(load("en-kid")["ui"])
    for other in ("zh-Hant", "ja"):
        keys = set(load(other)["ui"])
        assert keys == english, f"{other}: missing {sorted(english - keys)}, extra {sorted(keys - english)}"


def test_placeholders_and_symbols_match_english_exactly():
    english = load("en-kid")["entries"]
    for other in ("zh-Hant", "ja"):
        for key, entry in load(other)["entries"].items():
            for field in FIELDS:
                wanted = set(re.findall(r"\{(\w+)\}", english[key][field]))
                found = set(re.findall(r"\{(\w+)\}", entry[field]))
                assert found == wanted, f"{other} {key}.{field}: wanted {sorted(wanted)}, found {sorted(found)}"
            assert entry.get("emoji") == english[key].get("emoji"), f"{other} {key}: symbol differs"
            assert entry.get("example_bad", "") == english[key].get("example_bad", ""), f"{other} {key}: example differs"
