"""The golden list: broken snippets and exactly what the detective should say.

To protect a new fix, add one more line here. Each expected item is
(certainty, stage, pack_key, line).
"""

CASES = [
    {"name": "clean", "source": "print(1)\n", "expect": []},
    {"name": "masked error", "source": "prin(15)\ndef foo(x,x): pass\n",
     "expect": [("confirmed", "compile", "SyntaxError.duplicate_argument", 2),
                ("possible", "runtime", "NameError.undefined_name", 1)]},
    {"name": "missing colon hides a name problem", "source": "prin(15)\nif x == 1\n    print(x)\n",
     "expect": [("confirmed", "parse", "SyntaxError.missing_colon", 2),
                ("possible", "runtime", "NameError.undefined_name", 1)]},
    {"name": "full-width brackets", "source": "print（1）\n",
     "expect": [("confirmed", "characters", "ime.punctuation", 1)] * 2},
    {"name": "full-width colon", "source": "if True：\n    pass\n",
     "expect": [("confirmed", "characters", "ime.punctuation", 1)]},
    {"name": "ideographic spaces", "source": "if True:\n　　print(1)\n",
     "expect": [("confirmed", "characters", "ime.space", 2)] * 2},
    {"name": "curly quotes", "source": "print(“hi”)\n",
     "expect": [("confirmed", "characters", "ime.punctuation", 1)] * 2},
    {"name": "full-width digit", "source": "x = １\n",
     "expect": [("confirmed", "characters", "ime.digit", 1)]},
    {"name": "full-width text inside string and comment is fine",
     "source": 'print("你好，世界")  # 說明：註解\n', "expect": []},
    {"name": "full-width letters are valid Python", "source": "ｐｒｉｎｔ(1)\n", "expect": []},
    {"name": "python 2 print", "source": 'print "hi"\n',
     "expect": [("confirmed", "parse", "SyntaxError.py2_print", 1)]},
    {"name": "assignment in condition", "source": "x = 1\nif x = 1:\n    pass\n",
     "expect": [("confirmed", "parse", "SyntaxError.assign_in_condition", 2)]},
    {"name": "unclosed bracket", "source": "x = (1 + 2\nprint(x)\n",
     "expect": [("confirmed", "parse", "SyntaxError.unclosed_bracket", 1)]},
    {"name": "missing indent", "source": "if True:\nprint(1)\n",
     "expect": [("confirmed", "parse", "SyntaxError.expected_indent", 2)]},
    {"name": "return outside function", "source": "return 5\n",
     "expect": [("confirmed", "compile", "SyntaxError.outside_function", 1)]},
    {"name": "break outside loop", "source": "break\n",
     "expect": [("confirmed", "compile", "SyntaxError.outside_loop", 1)]},
    {"name": "tabs and spaces mixed", "source": "if True:\n        x = 1\n\ty = 2\n",
     "expect": [("confirmed", "parse", "SyntaxError.tab_mix", 3)]},
    {"name": "unknown character", "source": "x = 5 ≠ 3\n",
     "expect": [("confirmed", "parse", "ime.unknown_char", 1)]},
]

# (source, expected pack key, expected line)
RUNTIME_CASES = [
    ("pritn('hi')", "NameError.undefined_name", 1),
    ("age = 10\nprint('I am ' + age)", "TypeError.concat_str", 2),
    ("x = 5\nx()", "TypeError.not_callable", 2),
    ("int('abc')", "ValueError.invalid_number", 1),
    ("[1,2,3][5]", "IndexError.out_of_range", 1),
    ("d = {}\nd['k']", "KeyError.missing_key", 2),
    ("a = 1\nb = 0\nprint(a / b)", "ZeroDivisionError.divide", 3),
]
