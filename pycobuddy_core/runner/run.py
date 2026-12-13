"""Run a learner's program in a separate process. No time limit; the learner can press Stop.

Why this file exists: some programs are supposed to run for a long time (a turtle drawing, a
game, a program that waits for you to type). So there is NO built-in time limit. Instead
start() gives you a handle with stop(). An optional timeout is still available for tests.

How it works:
  start(source) -> RunHandle        (returns immediately; callbacks report what happens)
  run(source)   -> RunResult        (the simple blocking version, handy for tests and the CLI)
"""
from __future__ import annotations

import codecs
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from ..diagnostics import Diagnostic
from ..runtime_rules import runtime_diagnostic
from .child import MARKER

CODE_NAME = "pyco_code.py"             # the learner's program is saved under this name
CHILD_PATH = Path(__file__).with_name("child.py")
_CLOSED_ERRORS = {"Terminator"}      # turtle raises this when its window is closed


@dataclass
class RunResult:
    status: str                      # "ok", "error", "stopped", "closed" or "timeout"
    stdout: str = ""
    stderr: str = ""
    error: Diagnostic | None = None
    warnings: list[str] = field(default_factory=list)
    returncode: int | None = None


def parse_error(stderr: str, source: str = "") -> tuple[bool, Diagnostic | None]:
    """Read a Python traceback. Returns (window_was_closed, diagnostic_or_None)."""
    lines = [ln for ln in stderr.splitlines() if ln.strip()]
    if not lines:
        return False, None
    # The learner's line number: the LAST traceback entry that points at the learner's file.
    hits = re.findall(r'File "[^"]*' + re.escape(CODE_NAME) + r'", line (\d+)', stderr)
    line_no = int(hits[-1]) if hits else 1
    match = re.match(r"^([\w.]+)(?:: (.*))?$", lines[-1])
    if match:
        error_type = match.group(1).split(".")[-1]   # turtle.Terminator -> Terminator
        message = match.group(2) or ""
    else:
        error_type, message = "Exception", lines[-1]
    if error_type in _CLOSED_ERRORS:
        return True, None
    if error_type == "TclError" and ("invalid command name" in message or "application has been destroyed" in message):
        return True, None
    return False, runtime_diagnostic(error_type, message, line_no, source)


class RunHandle:
    """Lets the caller stop a running program or wait for it to finish."""
 
    def __init__(self) -> None:
        self._proc: subprocess.Popen | None = None
        self._stopped = False
        self._timed_out = False
        self._finished = threading.Event()
        self.result: RunResult | None = None

    @property
    def running(self) -> bool:
        return not self._finished.is_set()

    def stop(self) -> None:
        """End the program now (this is what the Stop button does)."""
        self._stopped = True
        self._kill()

    def wait(self, timeout: float | None = None) -> RunResult | None:
        self._finished.wait(timeout)
        return self.result

    def _kill(self) -> None:
        proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass

    def _on_timeout(self) -> None:
        self._timed_out = True
        self._kill()


def console_python(exe: str) -> str:
    """pythonw.exe (used for double-click launches) has no console, so the program's output
    would be lost. If a normal python.exe sits next to it, use that one instead."""
    if exe.lower().endswith("pythonw.exe"):
        candidate = exe[:-len("pythonw.exe")] + "python.exe"
        if os.path.exists(candidate):
            return candidate
    return exe


def _child_command(path: str) -> list[str]:
    if getattr(sys, "frozen", False):                 # packaged app: the exe is the app itself
        return [sys.executable, "--pyco-child", path]
    return [console_python(sys.executable), "-X", "utf8", "-W", "always", "-u", str(CHILD_PATH), path]


def start(source: str, *, cwd: str | os.PathLike | None = None, timeout: float | None = None,
          on_output: Callable[[str], None] | None = None,
          on_input: Callable[[str], str | None] | None = None,
          on_done: Callable[[RunResult], None] | None = None) -> RunHandle:
    """Start the program and return at once.

    on_output(text)  : called with pieces of what the program prints (and its input prompts).
    on_input(prompt) : called when the program asks a question. Return the answer text,
                       or None to say "there is no more input" (the program gets EOFError).
    on_done(result)  : called once, when the program has ended (from a helper thread).
    cwd              : the folder the program runs in (so open("notes.txt") works there).
    timeout          : optional, seconds. None (the default) means no limit.
    All three callbacks are called from helper threads, not from your UI thread.
    """
    handle = RunHandle()
    thread = threading.Thread(target=_supervise, daemon=True,
                              args=(handle, source, cwd, timeout, on_output, on_input, on_done))
    thread.start()
    return handle


def _supervise(handle, source, cwd, timeout, on_output, on_input, on_done) -> None:
    out_parts: list[str] = []
    err_parts: list[str] = []
    result = RunResult("error")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            code_path = os.path.join(tmp, CODE_NAME)
            with open(code_path, "w", encoding="utf-8", newline="\n") as f:
                f.write(source)
            work = str(cwd) if cwd and os.path.isdir(str(cwd)) else tmp
            env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
            flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            proc = subprocess.Popen(_child_command(code_path), cwd=work, env=env,
                                    stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, creationflags=flags)
            handle._proc = proc
            if handle._stopped:                       # Stop was pressed before we got going
                handle._kill()

            def emit(text: str) -> None:
                if text:
                    out_parts.append(text)
                    if on_output:
                        on_output(text)

            def answer(prompt: str) -> None:
                emit(prompt)
                reply = on_input(prompt) if on_input else None
                try:
                    if reply is None:
                        proc.stdin.close()
                    else:
                        proc.stdin.write((reply + "\n").encode("utf-8"))
                        proc.stdin.flush()
                except (OSError, ValueError):
                    pass                              # the program has already ended

            readers = [threading.Thread(target=_pump_stdout, args=(proc.stdout, emit, answer), daemon=True),
                       threading.Thread(target=_pump_stderr, args=(proc.stderr, err_parts), daemon=True)]
            for r in readers:
                r.start()
            timer = None
            if timeout is not None:
                timer = threading.Timer(timeout, handle._on_timeout)
                timer.daemon = True
                timer.start()
            proc.wait()
            if timer:
                timer.cancel()
            for r in readers:
                r.join(timeout=3)

            stderr = "".join(err_parts)
            warnings = [ln for ln in stderr.splitlines() if "Warning:" in ln]
            result = RunResult("ok", "".join(out_parts), stderr, None, warnings, proc.returncode)
            if handle._stopped:
                result.status = "stopped"
            elif handle._timed_out:
                result.status = "timeout"
            elif proc.returncode != 0:
                closed, diag = parse_error(stderr, source)
                if closed:
                    result.status = "closed"
                else:
                    result.status, result.error = "error", diag
    except Exception as problem:                      # never raise into the caller
        result = RunResult("error", "".join(out_parts), f"{type(problem).__name__}: {problem}")
    handle.result = result
    handle._finished.set()
    if on_done:
        try:
            on_done(result)
        except Exception:
            pass


def _decoder():
    """UTF-8 decoder that turns Windows line endings (\\r\\n) into plain \\n, even when the
    pair is split between two chunks. Python on Windows prints \\r\\n; the rest of the app expects \\n."""
    return io.IncrementalNewlineDecoder(codecs.getincrementaldecoder("utf-8")(errors="replace"), translate=True)


def _pump_stderr(stream, parts: list[str]) -> None:
    decoder = _decoder()
    while True:
        chunk = stream.read1(4096)
        if not chunk:
            break
        parts.append(decoder.decode(chunk))
    parts.append(decoder.decode(b"", final=True))


def _pump_stdout(stream, emit, answer) -> None:
    """Read the program's output as it arrives; spot input requests hidden in it."""
    decoder = _decoder()
    buf = ""
    while True:
        chunk = stream.read1(4096)
        if not chunk:
            break
        buf = _drain(buf + decoder.decode(chunk), emit, answer)
    emit(buf + decoder.decode(b"", final=True))


def _drain(buf: str, emit, answer) -> str:
    """Send out everything in buf that is certainly plain output; return what must wait."""
    while True:
        i = buf.find(MARKER)
        if i == -1:
            keep = 0                                  # a partial marker at the end must wait
            for n in range(min(len(MARKER) - 1, len(buf)), 0, -1):
                if MARKER.startswith(buf[-n:]):
                    keep = n
                    break
            emit(buf[:len(buf) - keep])
            return buf[len(buf) - keep:]
        rest = buf[i + len(MARKER):]
        j = rest.find("\n")
        if j == -1:                                   # the question has not fully arrived yet
            emit(buf[:i])
            return buf[i:]
        emit(buf[:i])
        prompt = json.loads(rest[:j])
        buf = rest[j + 1:]
        answer(prompt)


def run(source: str, timeout: float | None = None, stdin_text: str = "",
        cwd: str | os.PathLike | None = None) -> RunResult:
    """Run the program and wait for it. Answers input() questions from stdin_text, line by line."""
    answers = iter(stdin_text.splitlines())
    handle = start(source, cwd=cwd, timeout=timeout, on_input=lambda prompt: next(answers, None))
    return handle.wait()
