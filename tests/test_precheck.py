"""Step 3 checks: the pre-run pipeline (IME + parse + compile + name scan)."""
from pycobuddy_core.diagnostics import Certainty, Stage
from pycobuddy_core.precheck import precheck


def confirmed_keys(source):
    return [d.pack_key for d in precheck(source).confirmed]


def test_clean_code_has_no_findings():
    result = precheck("print(1)\n")
    assert result.diagnostics == [] and result.blocks_run is False and result.notes == []


def test_the_masked_error_example():
    """prin(15) is never reached because def foo(x,x) fails at compile time."""
    result = precheck("prin(15)\ndef foo(x,x): pass\n")
    confirmed = result.confirmed
    assert len(confirmed) == 1
    assert confirmed[0].stage == Stage.COMPILE
    assert confirmed[0].pack_key == "SyntaxError.duplicate_argument"
    assert confirmed[0].details["name"] == "x" and confirmed[0].span.line == 2
    possible = result.possible
    assert len(possible) == 1 and possible[0].error_type == "NameError"
    assert possible[0].details == {"name": "prin", "suggestion": "print"}
    assert possible[0].span.line == 1
    assert result.blocks_run and result.notes == ["note.syntax_first"]


def test_parse_error_still_finds_the_name_problem_on_another_line():
    result = precheck("prin(15)\nif x == 1\n    print(x)\n")
    assert [d.pack_key for d in result.confirmed] == ["SyntaxError.missing_colon"]
    assert result.confirmed[0].span.line == 2
    assert [d.details["name"] for d in result.possible] == ["prin"]


def test_name_defined_on_a_broken_line_is_not_reported_as_missing():
    result = precheck("total = (1 + 2\nprint(total)\n")
    assert [d.pack_key for d in result.confirmed] == ["SyntaxError.unclosed_bracket"]
    assert all(d.details.get("name") != "total" for d in result.possible)


def test_ime_problems_do_not_hide_later_grammar_problems():
    result = precheck("print\uff081\uff09\nif x == 1\n    pass\n")
    assert [d.pack_key for d in result.confirmed] == [
        "ime.punctuation", "ime.punctuation", "SyntaxError.missing_colon"]


def test_ime_only_code_blocks_the_run_and_gives_the_note():
    result = precheck('print\uff08"hi"\uff09')
    assert result.blocks_run and result.notes == ["note.syntax_first"]
    assert all(d.stage == Stage.CHARACTERS for d in result.diagnostics)


def test_common_beginner_grammar_mistakes():
    cases = {
        'print "hi"\n': "SyntaxError.py2_print",
        "x = 1\nif x = 1:\n    pass\n": "SyntaxError.assign_in_condition",
        "x = (1 + 2\nprint(x)\n": "SyntaxError.unclosed_bracket",
        "x = 1)\n": "SyntaxError.bracket_mismatch",
        "x = (1]\n": "SyntaxError.bracket_mismatch",
        "print('hi)\n": "SyntaxError.unterminated_string",
        "x = 1\n    y = 2\n": "SyntaxError.unexpected_indent",
        "if True:\nprint(1)\n": "SyntaxError.expected_indent",
        "def f():\nx = 1\n": "SyntaxError.expected_indent",
        "if True:\n    x = 1\n  y = 2\n": "SyntaxError.unindent_mismatch",
        "if True:\n        x = 1\n\ty = 2\n": "SyntaxError.tab_mix",
        "x = = 1\n": "SyntaxError.generic",
    }
    for source, expected in cases.items():
        assert confirmed_keys(source) == [expected], source


def test_compile_stage_mistakes():
    cases = {
        "return 5\n": ("SyntaxError.outside_function", "return"),
        "break\n": ("SyntaxError.outside_loop", "break"),
        "continue\n": ("SyntaxError.outside_loop", "continue"),
    }
    for source, (key, word) in cases.items():
        found = precheck(source).confirmed
        assert [d.pack_key for d in found] == [key], source
        assert found[0].stage == Stage.COMPILE and found[0].details["keyword"] == word


def test_unknown_character_falls_back_to_pythons_own_message():
    found = precheck("x = 5 \u2260 3\n").confirmed
    assert [d.pack_key for d in found] == ["ime.unknown_char"]
    assert found[0].details["found"] == "\u2260" and found[0].span.line == 1


def test_column_of_a_name_is_counted_in_characters_not_bytes():
    possible = precheck("名字 = prin(1)\n").possible
    assert possible[0].span.col == 6   # 名 字 space = space -> prin starts at column 6


def test_names_used_after_star_import_are_not_judged():
    assert precheck("from math import *\nprint(sqrt(4), mystery)\n").diagnostics == []


def test_valid_programs_with_many_kinds_of_names_are_quiet():
    source = (
        "import os.path\nfrom math import sqrt as root\n"
        "class A:\n    def m(self, a, *rest, k=1, **kw):\n        return [i for i in rest if i]\n"
        "try:\n    pass\nexcept ValueError as err:\n    print(err)\n"
        "with open('f') as fh:\n    pass\nprint(os, root, A, (lambda q: q)(1), __name__)\n"
    )
    assert precheck(source).diagnostics == []


def test_confirmed_items_come_before_possible_ones():
    ordered = precheck("prin(15)\ndef foo(x,x): pass\n").ordered
    assert [d.certainty for d in ordered] == [Certainty.CONFIRMED, Certainty.POSSIBLE]
