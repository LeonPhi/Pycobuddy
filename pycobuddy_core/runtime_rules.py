"""Rules for problems that appear WHILE the code runs (runtime errors).

Why this file exists: it covers the five error types in the Phase 1 plan - NameError,
TypeError, ValueError, IndexError, KeyError - plus ZeroDivisionError. Same idea as
syntax_rules.py: recognise the Python message, pick the language-pack entry, and collect
the values (name, suggestion, type...) that fill the {placeholders}.
Anything not covered here safely becomes the "generic" explanation.
"""
from __future__ import annotations

from .diagnostics import Certainty, Diagnostic, Span, Stage
from .name_scan import known_names, suggest_name
from .rules import Rule, add_rule, classify

# Show this note after a runtime error (it explains why later lines did not run).
RUNTIME_NOTE_KEY = "note.stopped_at_first_error"


def _name_details(match, source):
    """NameError: suggest a similar name (e.g. pritn -> print) if there is one."""
    name = match.group(1)
    suggestion = suggest_name(name, known_names(source))
    if suggestion:
        return {"suggestion": suggestion}
    return {"_key": "NameError.undefined_name_plain"}   # no good guess: use the plain wording


def _float_details(match, source):
    return {"func": "float"}


# ----- NameError -----
add_rule(Rule(("NameError",), r"name '(\w+)' is not defined",
              "NameError.undefined_name", ("name",), _name_details))

# ----- TypeError (most specific first) -----
add_rule(Rule(("TypeError",), r'can only concatenate str \(not "(\w+)"\) to str',
              "TypeError.concat_str", ("other",)))
add_rule(Rule(("TypeError",), r"unsupported operand type\(s\) for ([^:]+): '(\w+)' and '(\w+)'",
              "TypeError.bad_operands", ("op", "left", "right")))
add_rule(Rule(("TypeError",), r"'(\w+)' object is not callable",
              "TypeError.not_callable", ("type",)))
add_rule(Rule(("TypeError",), r"([\w.]+)\(\) (?:takes|missing)",
              "TypeError.arg_count", ("func",)))

# ----- ValueError -----
add_rule(Rule(("ValueError",), r"invalid literal for (int|float)\(\) with base \d+: (.+)",
              "ValueError.invalid_number", ("func", "value")))
add_rule(Rule(("ValueError",), r"could not convert string to float: (.+)",
              "ValueError.invalid_number", ("value",), _float_details))

# ----- IndexError -----
add_rule(Rule(("IndexError",), r"(?:list|tuple|string) index out of range",
              "IndexError.out_of_range"))

# ----- KeyError (Python's message is just the missing key, e.g. 'name') -----
add_rule(Rule(("KeyError",), r"(.+)", "KeyError.missing_key", ("key",)))

# ----- ZeroDivisionError (every wording means the same thing) -----
add_rule(Rule(("ZeroDivisionError",), r".*", "ZeroDivisionError.divide"))


def runtime_diagnostic(error_type: str, message: str, line: int,
                       source: str = "", col: int | None = None) -> Diagnostic:
    """Build a Diagnostic from a runtime error (type name, message, line number)."""
    key, details = classify(error_type, message, source)
    return Diagnostic(Stage.RUNTIME, Certainty.CONFIRMED, error_type, message,
                      Span(line, col or 1), key, details)
