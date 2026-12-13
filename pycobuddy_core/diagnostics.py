"""Shared data structures for the Project 1 core.

Why this file exists: every other module (IME scanner, syntax rules, runtime rules,
language packs, and the future UI) speaks the same small set of "words" defined here.
No GUI imports are allowed anywhere inside project1_core.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

class Stage(str, Enum):
    """Where a problem lives in Python's checking order. Earlier stages hide later ones."""
    CHARACTERS = "characters"   # strange characters (input-method problems)
    PARSE = "parse"             # grammar problems (missing colon, unclosed bracket...)
    COMPILE = "compile"         # problems found just before running (duplicate argument...)
    RUNTIME = "runtime"         # problems found while the code runs (NameError...)

# Lower number = checked earlier by Python.
STAGE_ORDER = {Stage.CHARACTERS: 0, Stage.PARSE: 1, Stage.COMPILE: 2, Stage.RUNTIME: 3}

class Certainty(str, Enum):
    CONFIRMED = "confirmed"   # Python itself refuses (or refused) this
    POSSIBLE = "possible"     # found by our own scan; treat as a heads-up

@dataclass(frozen=True)
class Span:
    """A place in the source code. Lines and columns start at 1. end_col is exclusive."""
    line: int
    col: int = 1
    end_col: int | None = None

@dataclass(frozen=True)
class Fix:
    """A suggested one-line text replacement. It is only applied if the learner accepts it."""
    span: Span
    old: str
    new: str

@dataclass
class Diagnostic:
    """One problem found in the learner's code. Language-neutral: no learner-facing text here."""
    stage: Stage
    certainty: Certainty
    error_type: str          # e.g. "NameError", "SyntaxError", "InputMethodIssue"
    raw_message: str         # the original technical message
    span: Span | None        # where to look
    pack_key: str = "generic"                                   # which language-pack entry explains it
    details: dict[str, str] = field(default_factory=dict)       # values for {placeholders}
    fix: Fix | None = None                                      # optional suggested correction

@dataclass
class Explanation:
    """Learner-facing text produced by a language pack for one Diagnostic."""
    pack_key: str
    lang_used: str           # language of the pack that supplied the text
    stage: Stage | None
    certainty: Certainty | None
    error_type: str
    span: Span | None
    clue_location: str       # 1. where should I look?
    what_happened: str       # 2. what does it mean?
    how_to_investigate: str  # 3. what can I try?
    technical: str           # original Python message (for the technical toggle)
    fix: Fix | None = None
    fallback_used: bool = False   # True if no entry existed and the generic text was used
    emoji: str = ""               # a small symbol shown next to the message (BMP characters only)
    example_bad: str = ""         # optional "not quite" code example
    example_good: str = ""        # optional "better" code example

@dataclass
class CheckResult:
    """Everything the pre-run check found, before the learner's code is executed."""
    diagnostics: list[Diagnostic] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)   # pack keys such as "note.syntax_first"
 
    @property
    def confirmed(self) -> list[Diagnostic]:
        return [d for d in self.ordered if d.certainty == Certainty.CONFIRMED]
 
    @property
    def possible(self) -> list[Diagnostic]:
        return [d for d in self.ordered if d.certainty == Certainty.POSSIBLE]
 
    @property
    def blocks_run(self) -> bool:
        """True if Python would refuse to start the program (so no line runs at all)."""
        return any(
            d.certainty == Certainty.CONFIRMED and d.stage != Stage.RUNTIME
            for d in self.diagnostics
        )
 
    @property
    def ordered(self) -> list[Diagnostic]:
        """Confirmed first, then by Python's checking order, then by position."""
        def sort_key(d: Diagnostic):
            line = d.span.line if d.span else 0
            col = d.span.col if d.span else 0
            return (d.certainty != Certainty.CONFIRMED, STAGE_ORDER[d.stage], line, col)
        return sorted(self.diagnostics, key=sort_key)

def apply_fixes(source: str, diagnostics: list[Diagnostic], accepted: set[tuple[int, int]] | None = None) -> str:
    """Return new source text with fixes applied.
 
    accepted: set of (line, col) pairs the learner approved. None means "apply all".
    Fixes are applied right-to-left on each line so earlier columns stay valid.
    A fix is skipped if the text at its position is no longer what we expected.
    """
    fixes = [d.fix for d in diagnostics if d.fix is not None]
    if accepted is not None:
        fixes = [f for f in fixes if (f.span.line, f.span.col) in accepted]
    lines = source.split("\n")
    for fix in sorted(fixes, key=lambda f: (f.span.line, f.span.col), reverse=True):
        row = fix.span.line - 1
        start = fix.span.col - 1
        end = start + len(fix.old)
        if 0 <= row < len(lines) and lines[row][start:end] == fix.old:
            lines[row] = lines[row][:start] + fix.new + lines[row][end:]
    return "\n".join(lines)
