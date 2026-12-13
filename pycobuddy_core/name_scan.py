"""Static scan for names that are used but never created (possible NameErrors).

Why this file exists: Python only reports a NameError when the line actually RUNS, which is
too late if an earlier error stopped everything. This scan reads the code's structure
(never runs it) and gives a heads-up. It ignores scopes on purpose (simple and forgiving),
so it can miss some real problems but should rarely cry wolf.
"""
from __future__ import annotations

import ast
import builtins
import difflib

from .diagnostics import Certainty, Diagnostic, Span, Stage

BUILTIN_NAMES = set(dir(builtins)) | {"__file__", "__name__", "__doc__"}
 
# Syntax nodes (added in newer Pythons) that create a name; matched by class name.
_NAME_NODES = {"MatchAs", "MatchStar", "TypeVar", "ParamSpec", "TypeVarTuple"}

def bound_names(tree: ast.AST) -> set[str]:
    """Every name the program creates anywhere (variables, functions, imports, parameters...)."""
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            names.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                names.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            names.add(node.name)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            names.update(node.names)
        elif type(node).__name__ in _NAME_NODES and getattr(node, "name", None):
            names.add(node.name)
        elif type(node).__name__ == "MatchMapping" and getattr(node, "rest", None):
            names.add(node.rest)
    return names


def known_names(source: str) -> set[str]:
    """Built-in names plus names created in `source` (if it can be parsed)."""
    try:
        return BUILTIN_NAMES | bound_names(ast.parse(source))
    except SyntaxError:
        return set(BUILTIN_NAMES)


def suggest_name(name: str, known: set[str]) -> str:
    """The most similar known name, or "" if nothing is close enough."""
    matches = difflib.get_close_matches(name, sorted(known), n=1, cutoff=0.6)
    return matches[0] if matches else ""


def _char_col(lines: list[str], lineno: int, byte_offset: int) -> int:
    """ast gives UTF-8 BYTE offsets; learners need CHARACTER columns (matters for 中文/日本語)."""
    text = lines[lineno - 1].encode("utf-8")[:byte_offset].decode("utf-8", errors="ignore")
    return len(text) + 1


def static_name_scan(tree: ast.AST, source: str, ignore: set[str] | None = None) -> list[Diagnostic]:
    """Return POSSIBLE NameError diagnostics (first use of each unknown name only)."""
    # `from x import *` can create any name, so we cannot judge: stay quiet.
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and any(a.name == "*" for a in node.names):
            return []
    known = bound_names(tree) | BUILTIN_NAMES
    skip = ignore or set()
    lines = source.split("\n")
    seen: set[str] = set()
    found: list[Diagnostic] = []
    uses = [n for n in ast.walk(tree) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)]
    for node in sorted(uses, key=lambda n: (n.lineno, n.col_offset)):
        name = node.id
        if name in known or name in skip or name in seen:
            continue
        seen.add(name)
        suggestion = suggest_name(name, known)
        col = _char_col(lines, node.lineno, node.col_offset)
        found.append(Diagnostic(
            stage=Stage.RUNTIME,
            certainty=Certainty.POSSIBLE,
            error_type="NameError",
            raw_message=f"name '{name}' is not defined",
            span=Span(node.lineno, col, col + len(name)),
            pack_key="NameError.undefined_name" if suggestion else "NameError.undefined_name_plain",
            details={"name": name, "suggestion": suggestion},
        ))
    return found
