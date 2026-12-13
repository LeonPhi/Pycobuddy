r"""Build the Windows app folder with PyInstaller.

Run from the project folder (with the virtual environment active):
    pip install pyinstaller
    python release\build.py            # build
    python release\build.py --check    # only check that everything to bundle exists
Result: dist\PycobuddyDemo\PycobuddyDemo.exe  and  dist\PycobuddyDemo.zip
Copy the WHOLE PycobuddyDemo folder (or the zip), not only the .exe.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAME = "PycobuddyDemo"

# Data files that the code finds with Path(__file__).parent (source folder, folder inside the app).
DATA = [
    ("pycobuddy_core/langpacks", "pycobuddy_core/langpacks"),
    ("pycobuddy_core/examples", "pycobuddy_core/examples"),
]

# Learner programs may import these, and PyInstaller cannot see that by reading our code.
HIDDEN = [
    "random", "math", "time", "datetime", "string", "collections", "itertools", "json",
    "statistics", "turtle", "tkinter", "tkinter.simpledialog", "tkinter.filedialog",
    "tkinter.messagebox", "tkinter.ttk", "copy", "re", "os", "sys", "functools", "decimal",
    "fractions", "textwrap", "pprint", "csv", "pathlib",
]


def check():
    """Return a list of problems (empty list = good). Works without PyInstaller."""
    problems = []
    for src, _ in DATA:
        if not (ROOT / src).is_dir():
            problems.append(f"missing folder: {src}")
    for needed in ("release/entry.py", "app_tk/main.py", "pycobuddy_core/langpacks/en-kid.json"):
        if not (ROOT / needed).is_file():
            problems.append(f"missing file: {needed}")
    return problems


def command():
    sep = ";"                                   # Windows uses ';' in --add-data (Linux/Mac use ':')
    cmd = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
           "--name", NAME, "--onedir", "--windowed", "--paths", str(ROOT)]
    for src, dest in DATA:
        cmd += ["--add-data", f"{ROOT / src}{sep}{dest}"]
    for module in HIDDEN:
        cmd += ["--hidden-import", module]
    cmd.append(str(ROOT / "release" / "entry.py"))
    return cmd


def main():
    problems = check()
    if problems:
        print("Cannot build:\n  " + "\n  ".join(problems))
        return 1
    if "--check" in sys.argv:
        print("OK: everything to bundle was found.")
        return 0
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("PyInstaller is not installed. Run:  pip install pyinstaller")
        return 1
    print("Building... this takes a few minutes.")
    if subprocess.call(command(), cwd=ROOT) != 0:
        print("BUILD FAILED. Read the red text above. See release\\BUILD.md.")
        return 1
    folder = ROOT / "dist" / NAME
    readme = ROOT / "README.md"
    if readme.is_file():
        shutil.copy(readme, folder / "README.md")
    shutil.make_archive(str(ROOT / "dist" / NAME), "zip", ROOT / "dist", NAME)
    print(f"\nSUCCESS: {folder / (NAME + '.exe')}\nZip: {ROOT / 'dist' / (NAME + '.zip')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
