"""Presenter: friendly cards for the screen."""
from pycobuddy_core import LangPack, check_cards, precheck, run_cards
from pycobuddy_core.runner import RunResult, run


def pack():
    return LangPack.load("en-kid")


def test_masked_example_gives_a_clue_card_then_a_maybe_card_then_a_note():
    source = "prin(15)\ndef foo(x,x): pass\n"
    cards = check_cards(pack(), precheck(source), source)
    assert [c.kind for c in cards] == ["confirmed", "possible", "note"]
    assert cards[0].title == "Clue found!"
    assert cards[0].example_bad == "def foo(x, x):" and cards[0].example_good == "def foo(x, y):"
    assert cards[1].example_good == "print"            # placeholder filled in the example
    assert cards[0].line == 2 and cards[1].line == 1


def test_ime_card_shows_the_look_alike_and_the_fix():
    source = "print（1）\n"
    card = check_cards(pack(), precheck(source), source)[0]
    assert card.emoji == "⌨" and card.example_bad == "（" and card.example_good == "("
    assert "Chinese or Japanese typing mode" in card.what


def test_clean_code_is_cheered():
    source = "print(1)\n"
    cards = check_cards(pack(), precheck(source), source)
    assert [c.kind for c in cards] == ["cheer"]
    assert check_cards(pack(), precheck(source), source, cheer_when_clean=False) == []


def test_turtle_without_done_gets_a_tip():
    source = "import turtle\nt = turtle.Turtle()\nt.forward(50)\n"
    cards = check_cards(pack(), precheck(source), source)
    assert [c.kind for c in cards] == ["cheer", "tip"] and "turtle.done()" in cards[1].example_good
    ok = source + "turtle.done()\n"
    assert [c.kind for c in check_cards(pack(), precheck(ok), ok)] == ["cheer"]


def test_technical_text_only_when_asked():
    source = "x = (1\n"
    assert check_cards(pack(), precheck(source), source)[0].technical == ""
    assert "never closed" in check_cards(pack(), precheck(source), source, True)[0].technical


def test_run_cards_for_each_outcome():
    p = pack()
    assert run_cards(p, run("print(1)"), "")[0].kind == "cheer"
    err = run_cards(p, run("print(1/0)"), "print(1/0)")
    assert [c.kind for c in err] == ["runtime", "note"] and err[0].line == 1
    assert run_cards(p, RunResult("stopped"), "")[0].what.startswith("You pressed Stop")
    assert run_cards(p, RunResult("closed"), "")[0].kind == "note"
    odd = run_cards(p, RunResult("timeout", stderr="boom"), "", True)
    assert odd[0].kind == "runtime" and odd[0].technical == "boom"


def test_other_languages_use_their_own_labels_and_fall_back_to_english():
    zh = LangPack.load("zh-Hant")
    source = "prin(1)\n"
    cards = check_cards(zh, precheck(source), source)
    assert cards[0].title.startswith("可能")                  # Chinese label
    assert "找不到" in cards[0].what                                # Chinese text
    assert zh.ui("btn_bigger") == "A+"                                         # missing -> English
