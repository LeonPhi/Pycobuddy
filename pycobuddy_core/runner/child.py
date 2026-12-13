"""The child side of the runner: runs ONE learner program inside its own process.

Why this file exists: the learner's code must never run inside the app itself. The app
starts a separate Python process that runs this file, which then runs the learner's file.
Two special things happen here:
  * input() is replaced, so the app can show a friendly question box instead of
    waiting on an invisible console.
  * the learner's folder is put first on sys.path, so `import my_helper` works for a
    file that sits next to the program.

This file uses only the standard library and does NOT import the rest of pycobuddy_core,
so it can also be started directly as a script (python child.py program.py).
"""
import builtins
import json
import os
import runpy
import sys
import traceback

MARKER = "\x01PBINPUT\x01"   # tells the app "the program is asking a question"


def _ask(prompt=""):
    """Replacement for input(): send the question to the app, then read one answer line."""
    sys.stdout.write(MARKER + json.dumps(str(prompt)) + "\n")
    sys.stdout.flush()
    line = sys.stdin.readline()
    if line == "":
        raise EOFError("EOF when reading a line")
    return line.rstrip("\r\n")


def main(path: str) -> None:
    builtins.input = _ask
    folder = os.getcwd()
    if not getattr(sys, "frozen", False) and sys.path:
        sys.path[0] = folder          # replace this file's own folder, so names cannot clash
    else:
        sys.path.insert(0, folder)
    sys.argv = [path]
    try:
        runpy.run_path(path, run_name="__main__")
    except SystemExit as stop:        # exit() / sys.exit() in the learner's code
        raise stop
    except BaseException:
        traceback.print_exc()
        sys.exit(1)
    sys.exit(0)


def maybe_run_child() -> None:
    """Call this FIRST in a packaged app: if started as a child, run the program and exit."""
    if len(sys.argv) >= 3 and sys.argv[1] == "--pyco-child":
        main(sys.argv[2])


if __name__ == "__main__":
    main(sys.argv[1])
