"""Developer command-line demo (the window is in app_tk/).

Examples:
    python dev_cli.py --list
    python dev_cli.py --demo masked --lang en-kid
    python dev_cli.py --demo ime --lang zh-Hant
    python dev_cli.py --demo runtime_name --run --technical
    python dev_cli.py --example turtle_square --run
    python dev_cli.py my_code.py --lang ja --run
Press Ctrl+C to stop a program that is running.
"""
import argparse
import sys
from pathlib import Path

from pycobuddy_core import LangPack, check_cards, precheck, run_cards
from pycobuddy_core.files import list_examples, load_example, read_text
from pycobuddy_core.runner import start

# Ready-made broken snippets so you can try things without creating files.
DEMOS = {
    "masked": "prin(15)\ndef foo(x,x): pass\n",
    "colon": "prin(15)\nif x == 1\n print(x)\n",
    "ime": 'print（"hi"）\nif True：\n　　print(1)\n',
    "curly": "print(“hello”)\n",
    "string_ok": 'print("你好，世界")  # 說明：這裡不會被標記\n',
    "indent": "def greet():\nprint('hi')\n",
    "runtime_name": "pritn('hi')\n",
    "runtime_type": "age = 10\nprint('I am ' + age)\n",
    "runtime_zero": "total = 10\ncount = 0\nprint(total / count)\n",
    "runtime_value": "n = int('abc')\n",
}


def print_cards(pack, cards):
    for card in cards:
        where = f"  (line {card.line})" if card.line else ""
        print(f"\n{card.emoji} {card.title}{where}")
        print(f"   {pack.ui('where_label')}: {card.where}")
        print(f"   {pack.ui('what_label')}: {card.what}")
        print(f"   {pack.ui('try_label')}: {card.todo}")
        if card.example_bad:
            print(f"   {pack.ui('example_bad_label')}: " + card.example_bad.replace("\n", "\n       "))
        if card.example_good:
            print(f"   {pack.ui('example_good_label')}: " + card.example_good.replace("\n", "\n       "))
        if card.technical:
            print(f"   {pack.ui('technical_label')}: {card.technical}")


def ask(prompt):
    """Answer a program's input() question from the keyboard (the prompt was already printed)."""
    try:
        return input()
    except EOFError:
        return None


def main():
    # Make Chinese/Japanese print correctly on Windows consoles.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Project 1 developer demo")
    parser.add_argument("file", nargs="?", help="a .py file to check")
    parser.add_argument("--demo", choices=sorted(DEMOS), help="use a built-in broken snippet")
    parser.add_argument("--example", choices=[n[:-3] for n in list_examples()], help="use an example program")
    parser.add_argument("--lang", default="en-kid", help="en-kid, zh-Hant or ja")
    parser.add_argument("--technical", action="store_true", help="show Python's original message")
    parser.add_argument("--run", action="store_true", help="also run the code if the pre-check finds nothing blocking")
    parser.add_argument("--folder", help="folder to run in (files the program makes go here)")
    parser.add_argument("--list", action="store_true", help="list the built-in examples")
    args = parser.parse_args()

    if args.list or not (args.file or args.demo or args.example):
        print("Built-in snippets (use --demo NAME):")
        for name, code in DEMOS.items():
            print(f"  {name:14} {code.splitlines()[0]!r}")
        print("Example programs (use --example NAME):")
        for name in list_examples():
            print(f"  {name[:-3]}")
        return

    if args.file:
        source = read_text(args.file)
    elif args.example:
        source = load_example(args.example + ".py")
    else:
        source = DEMOS[args.demo]
    pack = LangPack.load(args.lang)

    print("=== Code ===")
    for number, text in enumerate(source.rstrip("\n").split("\n"), 1):
        print(f"{number:3} | {text}")

    result = precheck(source)
    print_cards(pack, check_cards(pack, result, source, args.technical))

    if args.run and not result.blocks_run:
        print("\n=== Running (press Ctrl+C to stop) ===")
        handle = start(source, cwd=args.folder, on_output=lambda s: (sys.stdout.write(s), sys.stdout.flush()),
                       on_input=ask)
        try:
            outcome = handle.wait()
        except KeyboardInterrupt:
            handle.stop()
            outcome = handle.wait(5)
        print_cards(pack, run_cards(pack, outcome, source, args.technical))


if __name__ == "__main__":
    main()
