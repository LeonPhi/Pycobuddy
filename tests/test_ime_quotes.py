import pytest

from pycobuddy_core.diagnostics import apply_fixes
from pycobuddy_core.ime.scanner import scan


@pytest.mark.parametrize("before, after", [
    ('print(“你好，世界！”)', 'print("你好，世界！")'),
    ('print(「こんにちは、世界」)', 'print("こんにちは、世界")'),
    ('print(“He said "hi"”)', 'print(\'He said "hi"\')'),
])
def test_wide_quotes_keep_the_message(before, after):
    assert apply_fixes(before, scan(before)) == after
