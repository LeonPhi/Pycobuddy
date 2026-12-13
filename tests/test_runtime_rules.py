"""Step 5 checks: runtime error rules (the runner triggers real errors in a separate process)."""
from pycobuddy_core.langpack import LangPack
from pycobuddy_core.runner import run


def diagnose(source):
    """Run `source` and return the Diagnostic for the error it raises."""
    result = run(source)
    assert result.status == "error" and result.error is not None, "the snippet was expected to fail"
    return result.error


def test_rules_for_each_error_type():
    cases = [
        ("pritn('hi')", "NameError.undefined_name", {"name": "pritn", "suggestion": "print"}),
        ("print(banana)", "NameError.undefined_name_plain", {"name": "banana"}),
        ("print('I am ' + 10)", "TypeError.concat_str", {"other": "int"}),
        ("1 + 'a'", "TypeError.bad_operands", {"op": "+", "left": "int", "right": "str"}),
        ("x = 5\nx()", "TypeError.not_callable", {"type": "int"}),
        ("def f(a):\n    return a\nf(1, 2)", "TypeError.arg_count", {"func": "f"}),
        ("def f(a, b):\n    return a\nf(1)", "TypeError.arg_count", {"func": "f"}),
        ("int('abc')", "ValueError.invalid_number", {"func": "int", "value": "'abc'"}),
        ("float('x')", "ValueError.invalid_number", {"func": "float", "value": "'x'"}),
        ("[1, 2, 3][5]", "IndexError.out_of_range", {}),
        ("'abc'[10]", "IndexError.out_of_range", {}),
        ("d = {'a': 1}\nd['b']", "KeyError.missing_key", {"key": "'b'"}),
        ("10 / 0", "ZeroDivisionError.divide", {}),
        ("10 % 0", "ZeroDivisionError.divide", {}),
    ]
    for source, expected_key, expected_details in cases:
        diag = diagnose(source)
        assert diag.pack_key == expected_key, (source, diag.pack_key, diag.raw_message)
        for name, value in expected_details.items():
            assert diag.details[name] == value, (source, name, diag.details)


def test_line_number_is_the_line_that_failed():
    diag = diagnose("a = 1\nb = 2\nprint(a / 0)\nprint('never')")
    assert diag.span.line == 3


def test_error_inside_a_function_reports_the_learners_line():
    diag = diagnose("def f():\n    return 1 / 0\n\nf()\n")
    assert diag.pack_key == "ZeroDivisionError.divide" and diag.span.line == 2


def test_unsupported_error_becomes_generic_but_still_explained():
    diag = diagnose("import module_that_does_not_exist_xyz")
    assert diag.pack_key == "generic"
    exp = LangPack.load("en-kid").explain(diag)
    assert exp.fallback_used is False and "stuck" in exp.what_happened


def test_every_runtime_key_has_english_text():
    pack = LangPack.load("en-kid")
    keys = ["NameError.undefined_name", "NameError.undefined_name_plain", "TypeError.concat_str",
            "TypeError.bad_operands", "TypeError.not_callable", "TypeError.arg_count",
            "ValueError.invalid_number", "IndexError.out_of_range", "KeyError.missing_key",
            "ZeroDivisionError.divide", "note.stopped_at_first_error"]
    for key in keys:
        assert pack.explain_key(key).fallback_used is False, key


def test_english_message_reads_well():
    exp = LangPack.load("en-kid").explain(diagnose("pritn('hi')"))
    assert "Did you mean 'print'?" in exp.what_happened
