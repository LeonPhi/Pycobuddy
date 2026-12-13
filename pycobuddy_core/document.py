"""Keeps track of "which file am I editing, and did I change it?" (no GUI inside).

The window asks this object for the title text, whether to offer saving, and which
folder a program should run in.
"""
from __future__ import annotations

from pathlib import Path

from .files import default_folder, read_text, with_py_suffix, write_text

UNTITLED = "my_program.py"


class Document:
    def __init__(self) -> None:
        self.path: Path | None = None
        self.name: str = UNTITLED
        self.saved_text: str = ""

    def new(self, text: str = "", name: str = UNTITLED) -> None:
        """Start an unsaved document. If text is given it counts as 'unchanged' (examples)."""
        self.path, self.name, self.saved_text = None, name, text

    def open(self, path) -> str:
        text = read_text(path)
        self.path, self.name, self.saved_text = Path(path), Path(path).name, text
        return text

    def save(self, text: str, path=None) -> Path:
        """Save to `path` (Save As) or to the current path. Raises if there is no path at all."""
        target = Path(path) if path else self.path
        if target is None:
            raise ValueError("no file name yet: use Save As")
        target = target.with_name(with_py_suffix(target.name)) if target.suffix == "" else target
        write_text(target, text)
        self.path, self.name, self.saved_text = target, target.name, text
        return target

    def is_dirty(self, text: str) -> bool:
        return text != self.saved_text

    def title(self, text: str, app_title: str) -> str:
        return f"{self.name}{'*' if self.is_dirty(text) else ''} - {app_title}"

    def run_folder(self) -> Path:
        """Programs run (and save their files) next to the saved file, or in the default folder."""
        if self.path is not None and self.path.parent.is_dir():
            return self.path.parent
        return default_folder()
