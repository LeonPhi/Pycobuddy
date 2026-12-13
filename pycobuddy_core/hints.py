"""Friendly extra tips that are not errors (found by reading the code, never running it)."""
from __future__ import annotations

import re


def extra_notes(source: str) -> list[str]:
    """Return language-pack keys for tips that fit this program."""
    notes: list[str] = []
    uses_turtle = re.search(r"^\s*(import\s+turtle|from\s+turtle\s+import)", source, re.M)
    if uses_turtle and not re.search(r"\b(done|mainloop|exitonclick)\s*\(", source):
        notes.append("note.turtle_done")      # the drawing window would close at once
    return notes
