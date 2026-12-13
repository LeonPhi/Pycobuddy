"""Opening, saving and finding files. Pure Python (no GUI), so it can be tested.

Why this file exists: kids' programs and the app itself need a safe place for files.
  * read_text copes with files from Notepad that are not UTF-8 (very common with Chinese/Japanese).
  * write_text saves in one safe step, so a crash can never leave a half-written file.
  * default_folder() is where programs run and save when no folder was chosen.
"""
from __future__ import annotations

import locale
import os
import tempfile
from pathlib import Path

EXAMPLES_DIR = Path(__file__).parent / "examples"
FOLDER_NAME = "Pycobuddy Programs"


def default_folder() -> Path:
    """~/Documents/Pycobuddy Programs (created if missing). Falls back to the home folder."""
    home = Path.home()
    base = home / "Documents"
    folder = (base if base.is_dir() else home) / FOLDER_NAME
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError:
        return home
    return folder


def read_text(path: str | os.PathLike) -> str:
    """Read a text file. Tries UTF-8 (with or without BOM), then UTF-16 files that have a BOM,
    then the computer's own legacy encoding (for example Big5 or Shift-JIS), then Latin-1."""
    return _decode(Path(path).read_bytes()).replace("\r\n", "\n").replace("\r", "\n")


def _decode(data: bytes) -> str:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    attempts = ["utf-8-sig", locale.getpreferredencoding(False), "latin-1"]
    for encoding in attempts:
        try:
            return data.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return data.decode("utf-8", errors="replace")


def write_text(path: str | os.PathLike, text: str) -> None:
    """Save as UTF-8 (no BOM). Writes to a temporary file first, then swaps it in."""
    target = Path(path)
    fd, tmp = tempfile.mkstemp(dir=str(target.parent), prefix=".pbsave_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:   # same bytes on every computer
            f.write(text)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def with_py_suffix(name: str) -> str:
    """'square' -> 'square.py'. Names that already end in .py/.pyw/.txt are left alone."""
    name = name.strip() or "my_program"
    return name if Path(name).suffix.lower() in {".py", ".pyw", ".txt"} else name + ".py"


def list_examples() -> list[str]:
    """File names of the example programs that come with the app."""
    if not EXAMPLES_DIR.is_dir():
        return []
    return sorted(p.name for p in EXAMPLES_DIR.glob("*.py"))


def load_example(name: str) -> str:
    return read_text(EXAMPLES_DIR / name)
