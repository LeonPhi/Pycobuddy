"""Rules for grammar (parse) and compile-time problems.

Why this file exists: these are the mistakes Python reports BEFORE any line runs.
Each rule = which Python message to recognise -> which language-pack entry explains it.
Importing this module registers the rules (see rules.py). Order matters: specific rules
first, the catch-all last.

Message wording is for Python 3.10+ (tested on 3.12). Older Pythons use different words
and will simply fall through to the generic SyntaxError explanation.
"""

import unicodedata
from .rules import SYNTAX_FAMILY, Rule, add_rule

def _unknown_character(match, source):
    """Python said 'invalid character ... (U+XXXX)'. Build details from the code point."""
    ch = chr(int(match.group(1), 16))
    return {
        "found": ch,
        "codepoint": f"U+{ord(ch):04X}",
        "unicode_name": unicodedata.name(ch, "UNKNOWN CHARACTER"),
    }

# Characters our IME table does not know: Python's own message is our safety net.
add_rule(Rule(SYNTAX_FAMILY, r"invalid (?:non-printable )?character.*?U\+([0-9A-Fa-f]{4,6})",
              "ime.unknown_char", extra=_unknown_character))
add_rule(Rule(SYNTAX_FAMILY, r"duplicate argument '(\w+)'",
              "SyntaxError.duplicate_argument", ("name",)))
add_rule(Rule(SYNTAX_FAMILY, r"'(return|yield|await)' outside function",
              "SyntaxError.outside_function", ("keyword",)))
add_rule(Rule(SYNTAX_FAMILY, r"'(break|continue)' (?:outside loop|not properly in loop)",
              "SyntaxError.outside_loop", ("keyword",)))
add_rule(Rule(SYNTAX_FAMILY, r"Missing parentheses in call to 'print'",
              "SyntaxError.py2_print"))
add_rule(Rule(SYNTAX_FAMILY, r"Maybe you meant '==' (?:or ':=' )?instead of '='",
              "SyntaxError.assign_in_condition"))
add_rule(Rule(SYNTAX_FAMILY, r"expected ':'",
              "SyntaxError.missing_colon"))
add_rule(Rule(SYNTAX_FAMILY, r"'(.)' was never closed",
              "SyntaxError.unclosed_bracket", ("bracket",)))
add_rule(Rule(SYNTAX_FAMILY, r"closing parenthesis '(.)' does not match opening parenthesis '(.)'",
              "SyntaxError.bracket_mismatch", ("bracket", "opened")))
add_rule(Rule(SYNTAX_FAMILY, r"unmatched '(.)'",
              "SyntaxError.bracket_mismatch", ("bracket",)))
add_rule(Rule(SYNTAX_FAMILY, r"unterminated (?:triple-quoted )?string literal",
              "SyntaxError.unterminated_string"))
add_rule(Rule(SYNTAX_FAMILY, r"unexpected indent",
              "SyntaxError.unexpected_indent"))
add_rule(Rule(SYNTAX_FAMILY, r"expected an indented block",
              "SyntaxError.expected_indent"))
add_rule(Rule(SYNTAX_FAMILY, r"unindent does not match any outer indentation level",
              "SyntaxError.unindent_mismatch"))
add_rule(Rule(SYNTAX_FAMILY, r"inconsistent use of tabs and spaces",
              "SyntaxError.tab_mix"))

# Catch-all for every other grammar error. Must stay LAST.
add_rule(Rule(SYNTAX_FAMILY, r".*", "SyntaxError.generic"))
