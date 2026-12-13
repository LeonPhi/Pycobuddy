"""
Step 1 checks: data model, language packs, fixes.
"""
import json
import tempfile
from pathlib import Path

from pycobuddy_core.diagnostics import Certainty, Diagnostic, Fix, Span, Stage, apply_fixes
from pycobuddy_core.langpack import PACK_DIR, LangPack
from pycobuddy_core.rules import classify


def make_diag(key, **details):
    return Diagnostic(Stage.RUNTIME, Certainty.CONFIRMED, "NameError",
                      "name 'pritn' is not defined", Span(3, 1), key, details)


def test_packs_are_valid_json():
    for name in ("en-kid", "zh-Hant", "ja"):
        json.loads((Path(PACK_DIR) / f"{name}.json").read_text(encoding="utf-8"))


def test_english_pack_fills_placeholders():
    pack = LangPack.load("en-kid")
    exp = pack.explain(make_diag("NameError.undefined_name", name="pritn", suggestion="print"))
    assert "pritn" in exp.what_happened and "print" in exp.what_happened
    assert "line 3" in exp.clue_location
    assert exp.technical == "name 'pritn' is not defined"
    assert exp.fallback_used is False


def test_translation_used_when_available():
    pack = LangPack.load("zh-Hant")
    exp = pack.explain(make_diag("NameError.undefined_name", name="pritn", suggestion="print"))
    assert exp.lang_used == "zh-Hant"
    assert "找不到" in exp.what_happened


def test_missing_translation_falls_back_to_english():
    pack = LangPack.load("ja")
    del pack.entries["ZeroDivisionError.divide"]      # pretend the translator forgot this one
    exp = pack.explain(make_diag("ZeroDivisionError.divide"))
    assert exp.lang_used == "en-kid" and exp.fallback_used is False


def test_unknown_key_uses_generic_and_flags_it():
    exp = LangPack.load("en-kid").explain(make_diag("No.such.key"))
    assert exp.fallback_used is True
    assert "stuck" in exp.what_happened


def test_missing_placeholder_never_crashes():
    exp = LangPack.load("en-kid").explain(make_diag("NameError.undefined_name"))
    assert "{name}" in exp.what_happened


def test_unknown_error_classifies_as_generic():
    assert classify("NoSuchError", "whatever") == ("generic", {})


def test_apply_fixes_only_accepted_ones():
    src = "print(1\uff09 + (2\uff09"
    fixes = [
        Diagnostic(Stage.CHARACTERS, Certainty.CONFIRMED, "InputMethodIssue", "", Span(1, 8),
                   fix=Fix(Span(1, 8, 9), "\uff09", ")")),
        Diagnostic(Stage.CHARACTERS, Certainty.CONFIRMED, "InputMethodIssue", "", Span(1, 14),
                   fix=Fix(Span(1, 14, 15), "\uff09", ")")),
    ]
    assert apply_fixes(src, fixes, {(1, 8)}) == "print(1) + (2\uff09"
    assert apply_fixes(src, fixes) == "print(1) + (2)"
    assert apply_fixes(src, fixes, set()) == src


def test_pack_saved_with_a_bom_still_loads():
    """Windows editors and PowerShell sometimes add a BOM; loading must not break."""
    with tempfile.TemporaryDirectory() as folder:
        for name in ("en-kid", "ja"):
            raw = (Path(PACK_DIR) / f"{name}.json").read_bytes()
            (Path(folder) / f"{name}.json").write_bytes(b"\xef\xbb\xbf" + raw)
        exp = LangPack.load("ja", folder).explain(make_diag("generic"))
        assert exp.lang_used == "ja"
