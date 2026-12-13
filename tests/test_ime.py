"""Step 2 checks: the IME scanner."""
from pycobuddy_core.diagnostics import Span, apply_fixes
from pycobuddy_core.ime.scanner import scan


def keys(source):
    return [d.pack_key for d in scan(source)]


def test_fullwidth_parentheses_are_flagged_with_positions():
    found = scan("print\uff081\uff09")
    assert [d.span for d in found] == [Span(1, 6, 7), Span(1, 8, 9)]
    assert [d.details["suggested"] for d in found] == ["(", ")"]
    assert found[0].details["codepoint"] == "U+FF08"


def test_fix_produces_working_code():
    source = "print\uff081\uff09"
    assert apply_fixes(source, scan(source)) == "print(1)"


def test_characters_inside_strings_are_left_alone():
    assert scan('print("你好，世界")') == []
    assert scan("print('全形：冒號')") == []


def test_characters_inside_comments_are_left_alone():
    assert scan("x = 1  # 說明：這是註解（不是程式）") == []


def test_triple_quoted_text_is_left_alone():
    assert scan('"""說明：\n  第二行，還是文字（沒問題）\n"""\nx = 1') == []


def test_escaped_quote_does_not_end_the_string_early():
    assert scan('print("say \\"\uff08\\" now")') == []


def test_fullwidth_colon_in_code_is_flagged():
    assert keys("if True\uff1a\n    pass") == ["ime.punctuation"]


def test_ideographic_space_in_indentation_is_flagged():
    found = scan("if True:\n\u3000\u3000print(1)")
    assert [d.pack_key for d in found] == ["ime.space", "ime.space"]
    assert found[0].span == Span(2, 1, 2)


def test_curly_quotes_are_flagged_and_mapped_to_straight_quotes():
    found = scan("print(\u201chi\u201d)")
    assert [d.details["suggested"] for d in found] == ['"', '"']


def test_fullwidth_letters_are_valid_python_and_not_flagged():
    assert scan("\uff50\uff52\uff49\uff4e\uff54(1)") == []


def test_fullwidth_digit_flagged_alone_but_not_inside_a_name():
    assert keys("x = \uff11") == ["ime.digit"]
    assert scan("x\uff11 = 5") == []


def test_chinese_names_are_not_flagged():
    assert scan("名字 = 1\nprint(名字)") == []


def test_code_inside_fstring_braces_is_checked_but_text_is_not():
    assert keys('print(f"{foo\uff081\uff09}")') == ["ime.punctuation", "ime.punctuation"]
    assert scan('print(f"全形，逗號 {x}")') == []
    assert scan('print(f"{{\uff08}}")') == []


def test_positions_on_later_lines():
    found = scan("x = 1\ny = 2\uff0b3")
    assert found[0].span == Span(2, 6, 7)
