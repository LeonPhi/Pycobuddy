"""Step 4 checks: the runner (separate process, no time limit, Stop, input, folders)."""
import inspect
import os
import time

from pycobuddy_core.runner import RunResult, parse_error, run, start
from pycobuddy_core.runner.run import console_python


def test_there_is_no_time_limit_by_default():
    assert inspect.signature(run).parameters["timeout"].default is None
    assert inspect.signature(start).parameters["timeout"].default is None


def test_simple_program_prints():
    result = run('print("hi")')
    assert result.status == "ok" and result.stdout == "hi\n" and result.error is None


def test_name_error_is_explained_with_the_learners_line():
    result = run("pritn('x')")
    assert result.status == "error"
    assert result.error.pack_key == "NameError.undefined_name" and result.error.span.line == 1


def test_error_on_line_three_and_inside_a_function():
    assert run("a = 1\nb = 2\nprint(1/0)").error.span.line == 3
    result = run("def f():\n    return 1 / 0\n\nf()\n")
    assert result.error.pack_key == "ZeroDivisionError.divide" and result.error.span.line == 2


def test_a_program_may_run_longer_than_five_seconds():
    """The old runner stopped everything after 5 seconds. This one waits (here only 6 s)."""
    started = time.time()
    result = run("import time\ntime.sleep(6)\nprint('done')")
    assert result.status == "ok" and result.stdout == "done\n" and time.time() - started >= 6


def test_stop_ends_an_endless_loop():
    handle = start("while True: pass")
    time.sleep(0.5)
    assert handle.running
    handle.stop()
    result = handle.wait(5)
    assert result is not None and result.status == "stopped" and not handle.running


def test_optional_timeout_still_works():
    started = time.time()
    result = run("while True: pass", timeout=1)
    assert result.status == "timeout" and time.time() - started < 4


def test_input_questions_are_answered_one_by_one():
    result = run("name = input('Name? ')\nage = input('Age? ')\nprint(name, age)", stdin_text="Ann\n9\n")
    assert result.status == "ok" and result.stdout == "Name? Age? Ann 9\n"


def test_input_callback_receives_the_prompt():
    asked = []
    handle = start("print('Hello ' + input('Your name? '))",
                   on_input=lambda prompt: asked.append(prompt) or "Bo")
    result = handle.wait(10)
    assert asked == ["Your name? "] and result.stdout == "Your name? Hello Bo\n"


def test_input_with_no_answer_gives_eof_error():
    result = run("input('x')")
    assert result.status == "error" and result.error.error_type == "EOFError"


def test_chinese_and_japanese_output_round_trips():
    result = run('print("\u4f60\u597d\uff0c\u4e16\u754c \u3053\u3093\u306b\u3061\u306f")')
    assert result.stdout == "\u4f60\u597d\uff0c\u4e16\u754c \u3053\u3093\u306b\u3061\u306f\n"


def test_warnings_are_collected():
    result = run("x = 5\nprint(x is 5)")
    assert any("Warning" in w for w in result.warnings)


def test_output_arrives_while_the_program_is_still_running():
    seen = []
    handle = start("import time\nprint('first', flush=True)\ntime.sleep(1.5)\nprint('second')",
                   on_output=seen.append)
    time.sleep(0.8)
    assert "".join(seen) == "first\n" and handle.running
    assert handle.wait(10).stdout == "first\nsecond\n"


def test_program_runs_in_the_chosen_folder_so_files_can_be_saved(tmp_path):
    result = run("with open('note.txt', 'w', encoding='utf-8') as f:\n    f.write('hello')\n", cwd=tmp_path)
    assert result.status == "ok" and (tmp_path / "note.txt").read_text(encoding="utf-8") == "hello"


def test_program_can_import_a_helper_from_its_folder(tmp_path):
    (tmp_path / "helper.py").write_text("VALUE = 42\n", encoding="utf-8")
    assert run("import helper\nprint(helper.VALUE)", cwd=tmp_path).stdout == "42\n"


def test_exit_call_is_a_normal_finish():
    assert run("print('a')\nexit()").status == "ok"


def test_closing_the_turtle_window_is_not_an_error():
    closed, diag = parse_error(
        'Traceback (most recent call last):\n  File "x/p1_code.py", line 3, in <module>\n'
        '    t.forward(10)\nturtle.Terminator\n')
    assert closed is True and diag is None
    closed, diag = parse_error('Traceback (most recent call last):\n  File "x/p1_code.py", line 2\n'
                               '_tkinter.TclError: invalid command name ".!canvas"\n')
    assert closed is True


def test_parse_error_reads_the_last_learner_line():
    text = ('Traceback (most recent call last):\n  File "C:\\Users\\me\\child.py", line 40, in main\n'
            '  File "C:\\Temp\\pyco_code.py", line 4, in <module>\n    1/0\nZeroDivisionError: division by zero\n')
    closed, diag = parse_error(text)
    assert not closed and diag.span.line == 4 and diag.pack_key == "ZeroDivisionError.divide"


def test_unexpected_problem_never_raises():
    result = run("print(1)", cwd=os.devnull)        # not a folder: falls back to a temp folder
    assert isinstance(result, RunResult) and result.status == "ok"


def test_pythonw_is_swapped_for_python_when_it_exists(tmp_path):
    (tmp_path / "python.exe").write_text("")
    (tmp_path / "pythonw.exe").write_text("")
    assert console_python(str(tmp_path / "pythonw.exe")) == str(tmp_path / "python.exe")
    assert console_python("/usr/bin/python3") == "/usr/bin/python3"
    lonely = tmp_path / "x" / "pythonw.exe"
    assert console_python(str(lonely)) == str(lonely)          # no python.exe beside it: leave alone


def test_windows_style_line_endings_in_output_become_plain_newlines():
    # Python on Windows prints \r\n. Simulate that on any computer.
    source = "import sys\nsys.stdout.buffer.write(b'one\\r\\ntwo\\r\\n')\nsys.stdout.flush()\n"
    result = run(source)
    assert result.stdout == "one\ntwo\n"
