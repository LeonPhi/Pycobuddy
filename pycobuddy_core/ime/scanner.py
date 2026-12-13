"""IME Detective scanner: finds suspicious full-width characters BEFORE the code runs.

Why this file exists: this is the feature that makes Project 1 different. It reads the
code character by character and remembers whether it is inside a string or a comment,
so text such as print("你好，世界") is left alone and only real code is flagged.
(We cannot use Python's `tokenize` module for this: it stops at the very characters
we are looking for.)
"""
from __future__ import annotations

import bisect
import unicodedata
from dataclasses import dataclass

from ..diagnostics import Certainty, Diagnostic, Fix, Span, Stage
from .tables import IME_TABLE, QUOTE_PAIRS

_STRING_PREFIXES = {"r", "u", "b", "f", "br", "rb", "fr", "rf"}


@dataclass
class _Code:
    """We are reading normal code. is_fexpr=True means: inside {...} of an f-string."""
    is_fexpr: bool = False
    depth: int = 0   # extra { } pairs opened inside an f-string expression


@dataclass
class _Str:
    """We are inside a string literal."""
    quote: str
    triple: bool
    fstring: bool


def _string_prefix(source: str, i: int) -> str:
    """Letters just before a quote, if they form a string prefix such as f, r, rb."""
    j = i
    while j > 0 and source[j - 1].isascii() and source[j - 1].isalpha():
        j -= 1
    if j > 0 and (source[j - 1].isalnum() or source[j - 1] == "_"):
        return ""   # the letters are the end of a longer name, not a prefix
    run = source[j:i]
    return run if run.lower() in _STRING_PREFIXES else ""


def _make_diagnostic(line: int, col: int, ch: str) -> Diagnostic:
    suggested, key = IME_TABLE[ch]
    codepoint = f"U+{ord(ch):04X}"
    name = unicodedata.name(ch, "UNKNOWN CHARACTER")
    span = Span(line, col, col + 1)
    return Diagnostic(
        stage=Stage.CHARACTERS,
        certainty=Certainty.CONFIRMED,
        error_type="InputMethodIssue",
        raw_message=f"{name} ({codepoint})",
        span=span,
        pack_key=key,
        details={"found": ch, "suggested": suggested, "codepoint": codepoint, "unicode_name": name},
        fix=Fix(span, ch, suggested),
    )


def _wide_string(source: str, i: int):
    """A string opened with a wide quote: return (findings as (index, quote), where to resume).

    Only the two quote marks are reported. The text between them is left alone.
    """
    closers, plain = QUOTE_PAIRS[source[i]]
    end = source.find("\n", i)
    end = len(source) if end == -1 else end
    # Prefer a wide closing quote; accept a plain one (mixed typing) only if there is none.
    j = next((k for k in range(i + 1, end) if source[k] in closers), -1)
    if j == -1:
        j = source.find(plain, i + 1, end)
    inner = source[i + 1:end if j == -1 else j]
    if plain in inner:                       # choose a quote that the text does not contain
        plain = "'" if plain == '"' else '"'
        if plain in inner:
            plain = None                     # both kinds inside: report it, but offer no auto-fix
    marks = [(i, plain)]
    if j == -1:
        return marks, end                    # never closed: do not touch the rest of the line
    if source[j] in IME_TABLE:               # a plain closing quote needs no finding
        marks.append((j, plain))
    return marks, j + 1


def scan(source: str) -> list[Diagnostic]:
    """Return one Diagnostic per suspicious character that sits in CODE (not strings/comments)."""
    findings: list[Diagnostic] = []
    n = len(source)
    # line_starts[k] = index where line k+1 begins; lets us turn an index into (line, col)
    line_starts = [0] + [i + 1 for i, c in enumerate(source) if c == "\n"]
    stack: list = [_Code()]   # what we are "inside" right now; the last item is the current one
    in_ident = False          # True while reading a name such as x1 or 名字
    i = 0
    while i < n:
        ch = source[i]
        frame = stack[-1]

        # ---------- inside a string ----------
        if isinstance(frame, _Str):
            in_ident = False
            if ch == "\\":                                   # escape: skip the next character too
                i += 2
            elif frame.triple and source.startswith(frame.quote * 3, i):
                stack.pop()
                i += 3
            elif not frame.triple and ch == frame.quote:
                stack.pop()
                i += 1
            elif not frame.triple and ch == "\n":            # unterminated string: Python will report it
                stack.pop()
                i += 1
            elif frame.fstring and ch == "{":
                if source.startswith("{{", i):               # {{ is a literal brace
                    i += 2
                else:                                        # {expression}: that part is code
                    stack.append(_Code(is_fexpr=True))
                    i += 1
            elif frame.fstring and ch == "}" and source.startswith("}}", i):
                i += 2
            else:
                i += 1
            continue

        # ---------- inside code ----------
        # Names (including full-width letters/digits and CJK names) are valid; skip them.
        if in_ident and (ch.isalnum() or ch == "_"):
            i += 1
            continue
        in_ident = ch.isalpha() or ch == "_"
        if in_ident:
            i += 1
            continue

        if ch == "#":                                        # comment: skip to end of line
            end = source.find("\n", i)
            i = n if end == -1 else end
            continue

        if ch in "'\"":                                      # a string starts here
            prefix = _string_prefix(source, i)
            triple = source.startswith(ch * 3, i)
            stack.append(_Str(ch, triple, "f" in prefix.lower()))
            i += 3 if triple else 1
            continue

        if frame.is_fexpr:                                   # track { } inside fstring expressions
            if ch == "{":
                frame.depth += 1
                i += 1
                continue
            if ch == "}":
                if frame.depth == 0:
                    stack.pop()                              # back to the f-string text
                else:
                    frame.depth -= 1
                i += 1
                continue

        if ch in QUOTE_PAIRS:                                # a string typed with wide quotes
            marks, i = _wide_string(source, i)
            for index, quote in marks:
                line = bisect.bisect_right(line_starts, index)
                col = index - line_starts[line - 1] + 1
                diag = _make_diagnostic(line, col, source[index])
                if quote is None:
                    diag.fix = None
                else:
                    diag.details["suggested"] = quote
                    diag.fix = Fix(diag.span, source[index], quote)
                findings.append(diag)
            continue
                    
        if ch in IME_TABLE:
            line = bisect.bisect_right(line_starts, i)
            col = i - line_starts[line - 1] + 1
            findings.append(_make_diagnostic(line, col, ch))
        i += 1
    return findings
