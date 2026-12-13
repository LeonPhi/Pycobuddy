"""The rule registry: turns a Python error (type + message) into a language-pack key.

Why this file exists: adding support for a new beginner mistake should mean adding ONE
rule (a few lines) plus language-pack text, never editing the pipeline.
Rules are checked in the order they were added; the first match wins.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

# SyntaxError has two special children in Python; we treat all three the same way.
SYNTAX_FAMILY = ("SyntaxError", "IndentationError", "TabError")

@dataclass(frozen=True)
class Rule:
    error_types: tuple[str, ...]          # which exception class names this rule handles
    pattern: str                          # regular expression searched in the Python message
    pack_key: str                         # which language-pack entry to use
    group_names: tuple[str, ...] = ()     # names for the regex groups -> {placeholders}
    # Optional: extra(match, source) -> dict. May contain "_key" to override pack_key.
    extra: Callable[[re.Match, str], dict] | None = None


RULES: list[Rule] = []

def add_rule(rule: Rule) -> None:
    RULES.append(rule)

def classify(error_type: str, message: str, source: str = "") -> tuple[str, dict[str, str]]:
    """Return (pack_key, details). Unknown errors get the key "generic"."""
    for rule in RULES:
        if error_type not in rule.error_types:
            continue
        match = re.search(rule.pattern, message, re.DOTALL)
        if not match:
            continue
        details = {name: (group or "") for name, group in zip(rule.group_names, match.groups())}
        key = rule.pack_key
        if rule.extra is not None:
            more = dict(rule.extra(match, source))
            key = more.pop("_key", key)
            details.update(more)
        return key, details
    return "generic", {}
