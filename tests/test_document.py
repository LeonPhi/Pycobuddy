"""Document: which file, changed or not, where to run."""
from pathlib import Path

import pytest

from pycobuddy_core import Document


def test_new_document_is_unchanged_until_you_type():
    doc = Document()
    assert not doc.is_dirty("") and doc.is_dirty("x = 1")
    assert doc.title("", "Code Detective") == "my_program.py - Code Detective"
    assert doc.title("x", "Code Detective") == "my_program.py* - Code Detective"


def test_save_as_then_save_again(tmp_path):
    doc = Document()
    with pytest.raises(ValueError):
        doc.save("x = 1")                                  # no name yet
    target = doc.save("x = 1\n", tmp_path / "square.py")
    assert target.name == "square.py" and doc.name == "square.py" and not doc.is_dirty("x = 1\n")
    doc.save("x = 2\n")
    assert (tmp_path / "square.py").read_text(encoding="utf-8").replace("\r\n", "\n") == "x = 2\n"


def test_save_without_extension_adds_py(tmp_path):
    doc = Document()
    assert doc.save("x = 1", tmp_path / "square").name == "square.py"


def test_open_sets_name_and_run_folder(tmp_path):
    (tmp_path / "a.py").write_text("print(1)\n", encoding="utf-8")
    doc = Document()
    text = doc.open(tmp_path / "a.py")
    assert text == "print(1)\n" and doc.name == "a.py" and doc.run_folder() == tmp_path
    assert doc.is_dirty("print(2)\n")


def test_example_counts_as_unchanged_and_runs_in_default_folder(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    doc = Document()
    doc.new("print('hi')\n", "hello.py")
    assert not doc.is_dirty("print('hi')\n") and doc.run_folder().is_dir()
