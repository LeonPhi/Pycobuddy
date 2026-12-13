# Demo script (about 7 minutes)
 
Setup: `python -m app_tk` (or PycobuddyDemo.exe). Language: English. Text size: A+ once if projecting.
Switch your Windows input method to Chinese or Japanese before scenario 2.
 
## 1. A mistake hiding behind another (1 min)
Select all, type:
 
    prin(15)
    def foo(x,x): pass
 
Press **Run**. Python reads everything first. It finds the grammar clue on line 2 and has not run any line.
Red card (Not quite / Better), the orange "maybe a clue" for `prin`. Click "Where to look": the code jumps to the line.
 
## 2. The IME look-alike (1.5 min)
With the Chinese/Japanese IME in wide mode, type `print（"hi"）`. Press Run.
"These brackets look right but are wide look-alikes from typing mode."
Click **Fix it for me**, confirm, press Run: it prints hi. Press **Ctrl+Z**: the wide brackets come back. It never changes code without asking.
 
## 3. Not flagged on purpose (0.5 min)
Type `print("你好，世界")  # 說明：註解` and Run. Hooray card, no clues. Wide characters inside strings and comments are fine.
 
## 4. Turtle with no time limit (1.5 min)
File > Open an example > **turtle square** > Run. Let it finish; the window stays open. Close it: "You closed the window" (not an error).
Open **turtle spiral** > Run > press **■ Stop** while it draws.
 
## 5. input() (0.5 min)
Open **guess the number** > Run. Answer in the question box.
 
## 6. Files (1 min)
Open **save a note** > Run. Save As to the Desktop. Run again and show `note.txt` next to the file (menu: File > Show my programs folder). Close the window to show the "save changes?" question.
 
## 7. Right-click and languages (1 min)
Right-click the code box: Undo, Redo, Cut, Copy, Paste, Delete, Select all. Switch the language box to 繁體中文, then 日本語: buttons and clue cards change.
 
## If something goes wrong
- Window will not open: run `python -m app_tk` in PowerShell and read the red text.
- Turtle does not open: run `python -c "import turtle; turtle.forward(50); turtle.done()"`.
- Wide brackets do not appear: type them from the Windows character picker, or paste `（` `）`.
- Fall back to the command line: `python dev_cli.py --demo masked`, `--demo ime`.