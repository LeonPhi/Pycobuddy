"""Check that does not need PyInstaller: everything we plan to bundle exists."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from release import build  # noqa: E402


def test_everything_to_bundle_exists():
    assert build.check() == []


def test_command_has_data_hidden_imports_and_windowed_flag():
    cmd = build.command()
    assert "--windowed" in cmd and "--onedir" in cmd
    assert cmd.count("--add-data") == 2
    assert "turtle" in cmd and "tkinter.simpledialog" in cmd
    assert cmd[-1].endswith("entry.py")
