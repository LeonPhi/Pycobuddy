"""Project 1 core: explanations and checks for beginner Python. No GUI imports allowed here."""
from .diagnostics import (CheckResult, Certainty, Diagnostic, Explanation, Fix, Span,
                          Stage, apply_fixes)
from .document import Document
from .ime.scanner import scan
from .langpack import LangPack
from .precheck import precheck
from .present import Card, check_cards, run_cards
from .runtime_rules import RUNTIME_NOTE_KEY, runtime_diagnostic

__all__ = [
    "CheckResult", "Certainty", "Diagnostic", "Explanation", "Fix", "Span", "Stage",
    "apply_fixes", "scan", "LangPack", "precheck", "runtime_diagnostic", "RUNTIME_NOTE_KEY",
    "Document", "Card", "check_cards", "run_cards",
]
