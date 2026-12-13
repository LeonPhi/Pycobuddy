"""The pre-run check: finds ALL the problems it can before the learner's code is executed.

Why this file exists: Python checks in stages and stops at the first stage that fails, so a
grammar error hides every NameError behind it. This pipeline mirrors Python's order but keeps
going, then reports what is CONFIRMED (Python will refuse it) separately from what is only
POSSIBLE (our own heads-up). It never runs the learner's code.

Order: 1 IME scan -> 2 parse -> 3 compile -> 4 name scan
"""
from __future__ import annotations

import ast
import re

from . import syntax_rules  # noqa: F401  (importing registers the syntax rules)
from .diagnostics import CheckResult, Certainty, Diagnostic, Span, Stage, apply_fixes
from .ime.scanner import scan
from .name_scan import static_name_scan
from .rules import classify

MAX_RECOVERY_TRIES = 5


def _syntax_diagnostic(err: SyntaxError, source: str, stage: Stage, certainty: Certainty) -> Diagnostic:
    """Turn a Python SyntaxError into one of our Diagnostics."""
    error_type = type(err).__name__
    message = err.msg or ""
    key, details = classify(error_type, message, source)
    line = err.lineno or 1
    col = err.offset or 1   # compile-stage errors have no column
    return Diagnostic(stage, certainty, error_type, message, Span(line, col), key, details)


def _recover(source: str, first_error: SyntaxError):
    """Blank out broken lines one at a time so the rest of the file can still be examined.

    Returns (tree, recovered_source, later_errors, blanked_text). tree is None if we gave up.
    Line numbers never change because we replace lines instead of deleting them.
    """
    lines = source.split("\n")
    error = first_error
    later: list[SyntaxError] = []
    blanked: list[str] = []
    seen: set[tuple] = set()
    for _ in range(MAX_RECOVERY_TRIES):
        row = (error.lineno or 1) - 1
        marker = (error.lineno, error.msg)
        if not (0 <= row < len(lines)) or marker in seen:
            break   # same problem again: give up politely
        seen.add(marker)
        indent = re.match(r"\s*", lines[row]).group(0)
        blanked.append(lines[row])
        if isinstance(error, IndentationError):
            lines[row] = ""            # a stray indented line: just remove it
        else:
            lines[row] = indent + "pass"
            # Also blank the lines indented under it, so they are not left orphaned.
            j = row + 1
            while j < len(lines) and lines[j].strip() and len(lines[j]) - len(lines[j].lstrip()) > len(indent):
                blanked.append(lines[j])
                lines[j] = ""
                j += 1
        text = "\n".join(lines)
        try:
            return ast.parse(text), text, later, "\n".join(blanked)
        except SyntaxError as new_error:
            later.append(new_error)
            error = new_error
    return None, "\n".join(lines), [], "\n".join(blanked)


def precheck(source: str) -> CheckResult:
    """Check `source` without running it and return a CheckResult."""
    result = CheckResult()

    # 1. IME scan on the ORIGINAL text.
    ime_findings = scan(source)
    result.diagnostics.extend(ime_findings)

    # Analyse a copy with every IME fix applied, so we can still find the problems BEHIND them.
    # (The learner's real code is never changed here. All fixes are one character long, so
    # line and column numbers stay valid.)
    analysis = apply_fixes(source, ime_findings)
    tree = None
    tree_source = analysis
    ignore_names: set[str] = set()

    # 2. Parse (grammar).
    try:
        tree = ast.parse(analysis)
    except SyntaxError as err:
        result.diagnostics.append(_syntax_diagnostic(err, analysis, Stage.PARSE, Certainty.CONFIRMED))
        tree, tree_source, later, blanked = _recover(analysis, err)
        if tree is not None:
            ignore_names = set(re.findall(r"\w+", blanked))   # names defined on lines we blanked
            for later_error in later:
                result.diagnostics.append(
                    _syntax_diagnostic(later_error, analysis, Stage.PARSE, Certainty.POSSIBLE))
            # 3b. Compile checks on the recovered text (anything found is only POSSIBLE).
            try:
                compile(tree_source, "<learner>", "exec")
            except SyntaxError as compile_error:
                result.diagnostics.append(
                    _syntax_diagnostic(compile_error, tree_source, Stage.COMPILE, Certainty.POSSIBLE))
    else:
        # 3. Compile: duplicate arguments, 'return' outside a function, and similar.
        try:
            compile(analysis, "<learner>", "exec")
        except SyntaxError as err:
            result.diagnostics.append(_syntax_diagnostic(err, analysis, Stage.COMPILE, Certainty.CONFIRMED))

    # 4. Names that are used but never created (a heads-up, because nothing has run).
    if tree is not None:
        result.diagnostics.extend(static_name_scan(tree, tree_source, ignore_names))
 
    if result.blocks_run:
        result.notes.append("note.syntax_first")
    return result
