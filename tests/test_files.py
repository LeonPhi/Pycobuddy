"""Open/save helpers, example programs, default folder."""
from pathlib import Path

from pycobuddy_core import precheck
from pycobuddy_core.files import (default_folder, list_examples, load_example, read_text,
                                 with_py_suffix, write_text)
from pycobuddy_core.runner import run


def test_read_utf8_with_and_without_bom(tmp_path):
    f = tmp_path / "a.py"
    f.write_bytes("print('你好')".encode("utf-8"))
    assert read_text(f) == "print('你好')"
    f.write_bytes(b"\xef\xbb\xbf" + "print('你好')".encode("utf-8"))
    assert read_text(f) == "print('你好')"


def test_read_utf16_file_saved_by_old_tools(tmp_path):
    f = tmp_path / "a.py"
    f.write_bytes("print('hi 你好')".encode("utf-16"))
    assert read_text(f) == "print('hi 你好')"


def test_read_odd_encoding_never_crashes(tmp_path):
    f = tmp_path / "a.py"
    f.write_bytes(b"caf\xe9 = 1")                  # not valid UTF-8
    assert read_text(f).startswith("caf")


def test_write_then_read_round_trip_and_no_temp_files_left(tmp_path):
    f = tmp_path / "a.py"
    write_text(f, "x = 'こんにちは'\nprint(x)\n")
    assert read_text(f).replace("\r\n", "\n") == "x = 'こんにちは'\nprint(x)\n"
    assert not f.read_bytes().startswith(b"\xef\xbb\xbf")          # no BOM
    assert [p.name for p in tmp_path.iterdir()] == ["a.py"]


def test_with_py_suffix():
    assert with_py_suffix("square") == "square.py"
    assert with_py_suffix("square.py") == "square.py"
    assert with_py_suffix("  ") == "my_program.py"
    assert with_py_suffix("notes.txt") == "notes.txt"


def test_default_folder_is_created(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    folder = default_folder()
    assert folder.is_dir() and folder.name == "Pycobuddy Programs"


def test_examples_exist_and_the_good_ones_are_clean():
    names = list_examples()
    assert {"hello.py", "turtle_square.py", "turtle_spiral.py", "guess_the_number.py",
            "save_a_note.py", "oops_find_the_clues.py"} <= set(names)
    for name in names:
        result = precheck(load_example(name))
        if name.startswith("oops"):
            assert result.blocks_run and result.possible          # it has mistakes on purpose
        else:
            assert result.diagnostics == [], name                 # includes the turtle_done tip logic


def test_examples_that_need_no_window_really_run(tmp_path):
    assert run(load_example("hello.py")).stdout == "Hello, Code Detective!\nHello, world\n"
    assert run(load_example("guess_the_number.py"), stdin_text="5\n").status == "ok"
    note = run(load_example("save_a_note.py"), cwd=tmp_path)
    assert note.status == "ok" and (tmp_path / "note.txt").exists()


def test_windows_line_endings_are_read_as_plain_newlines(tmp_path):
    path = tmp_path / "crlf.py"
    path.write_bytes(b"print(1)\r\nprint(2)\r\n")
    assert read_text(path) == "print(1)\nprint(2)\n"


def test_saved_files_use_plain_newlines_on_every_computer(tmp_path):
    path = tmp_path / "out.py"
    write_text(path, "a\nb\n")
    assert path.read_bytes() == b"a\nb\n"
