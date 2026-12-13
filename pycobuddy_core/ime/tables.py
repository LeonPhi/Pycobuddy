"""Lookup table of look-alike characters that Chinese/Japanese input methods produce.

Why this file exists: the list of suspicious characters is DATA, so it can grow
without touching any logic. Every replacement is exactly ONE character, so
columns stay the same after a fix.

Deliberately NOT included:
  * full-width LETTERS (and the full-width underscore): Python treats them as valid
    identifier characters (they are normalised), so flagging them would be wrong.
  * the "..." ellipsis character: its fix would be 3 characters, not 1. Python's own
    "invalid character" message still catches it (see syntax_rules.py).
"""

# Each pair is look-alike character -> what the learner probably wanted
_PUNCTUATION = {
    "（": "(", "）": ")", "［": "[", "］": "]", "｛": "{", "｝": "}",
    "：": ":", "，": ",", "；": ";", "！": "!", "？": "?", "．": ".",
    "。": ".", "、": ",",
    "＝": "=", "＋": "+", "－": "-", "＊": "*", "／": "/", "＜": "<", "＞": ">",
    "％": "%", "＆": "&", "｜": "|", "＾": "^", "～": "~", "＃": "#", "＠": "@",
    "＼": "\\", "｀": "`", "＄": "$", "＂": '"', "＇": "'",
    "“": '"', "”": '"', "‘": "'", "’": "'",   # curly quotes (word processors, phones)
    "−": "-", "–": "-", "—": "-",             # minus sign, en dash, em dash
    "×": "*", "÷": "/",                       # maths symbols
    "「": '"', "」": '"', "『": '"', "』": '"',    # CJK corner brackets used as quotes
}

# Wide or invisible-looking spaces -> an ordinary space
_SPACES = ["　", " ", " ", " ", " ", " "]

# char -> (suggested replacement, language-pack key)
IME_TABLE: dict[str, tuple[str, str]] = {}
for _char, _fixed in _PUNCTUATION.items():
    IME_TABLE[_char] = (_fixed, "ime.punctuation")
for _char in _SPACES:
    IME_TABLE[_char] = (" ", "ime.space")
for _i in range(10):  # full-width digits 0-9
    IME_TABLE[chr(0xFF10 + _i)] = (str(_i), "ime.digit")

    
# opening quote -> (wide characters that can close it, the plain quote to use)
QUOTE_PAIRS = {
    "“": ("”“＂", '"'), "”": ("”“＂", '"'), "＂": ("＂”“", '"'),
    "‘": ("’‘＇", "'"), "’": ("’‘＇", "'"), "＇": ("＇’‘", "'"),
    "「": ("」", '"'), "『": ("』", '"'),
}