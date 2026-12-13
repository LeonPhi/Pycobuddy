"""Turns results into friendly "cards" for the screen. No GUI here, so it can be tested.

The window only has to draw cards. All the wording decisions (which label, which note,
cheering when everything is fine) are made here.
"""
from __future__ import annotations

from dataclasses import dataclass

from .diagnostics import Certainty, CheckResult, Diagnostic, Explanation
from .hints import extra_notes
from .langpack import LangPack
from .runner.run import RunResult


@dataclass
class Card:
    kind: str                 # "confirmed", "possible", "runtime", "note", "tip" or "cheer"
    emoji: str
    title: str
    where: str
    what: str
    todo: str
    example_bad: str = ""
    example_good: str = ""
    technical: str = ""
    line: int | None = None   # where to jump in the code (None = nothing to point at)
    col: int | None = None
    end_col: int | None = None


def _card(kind: str, title: str, exp: Explanation, show_technical: bool, diag: Diagnostic | None = None) -> Card:
    span = diag.span if diag else None
    return Card(kind, exp.emoji, title, exp.clue_location, exp.what_happened, exp.how_to_investigate,
                exp.example_bad, exp.example_good,
                exp.technical if show_technical else "",
                span.line if span else None, span.col if span else None, span.end_col if span else None)


def _note(pack: LangPack, key: str, kind: str, title_key: str) -> Card:
    return _card(kind, pack.ui(title_key), pack.explain_key(key), False)


def check_cards(pack: LangPack, check: CheckResult, source: str, show_technical: bool = False,
                cheer_when_clean: bool = True) -> list[Card]:
    """Cards for the pre-run check: clues first, then notes and tips."""
    cards: list[Card] = []
    for diag in check.ordered:
        confirmed = diag.certainty == Certainty.CONFIRMED
        title = pack.ui("confirmed_label" if confirmed else "possible_label")
        cards.append(_card("confirmed" if confirmed else "possible", title, pack.explain(diag), show_technical, diag))
    for key in check.notes:
        cards.append(_note(pack, key, "note", "note_label"))
    if not check.diagnostics and cheer_when_clean:
        cards.append(_note(pack, "note.no_problems", "cheer", "cheer_label"))
    for key in extra_notes(source):
        cards.append(_note(pack, key, "tip", "tip_label"))
    return cards


def run_cards(pack: LangPack, result: RunResult, source: str, show_technical: bool = False) -> list[Card]:
    """Cards that describe how the run went."""
    if result.status == "ok":
        return [_note(pack, "note.run_ok", "cheer", "cheer_label")]
    if result.status == "stopped":
        return [_note(pack, "note.stopped", "note", "note_label")]
    if result.status == "closed":
        return [_note(pack, "note.closed", "note", "note_label")]
    if result.status == "error" and result.error is not None:
        return [_card("runtime", pack.ui("runtime_label"), pack.explain(result.error), show_technical, result.error),
                _note(pack, "note.stopped_at_first_error", "note", "note_label")]
    # timeout, or an error we could not read: still say something kind
    raw = result.stderr.strip().splitlines()[-1] if result.stderr.strip() else ""
    exp = pack.explain_key("generic", {"line": "?"})
    card = _card("runtime", pack.ui("runtime_label"), exp, show_technical)
    card.technical = raw if show_technical else ""
    return [card]
