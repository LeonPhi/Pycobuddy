# Building the Windows app
 
## Prerequisites
- Windows 10/11, Python 3.10+ with tcl/tk (the normal python.org installer).
- The project folder with its virtual environment active.
 
## Build (PowerShell, in the project folder)
    pip install pyinstaller
    python release\build.py --check     # everything to bundle was found?
    python release\build.py             # takes a few minutes
    dist\PycobuddyDemo\PycobuddyDemo.exe  # try it
 
Output: `dist\PycobuddyDemo\` (a folder) and `dist\PycobuddyDemo.zip`.
Always copy the **whole folder** (or the zip), never only the .exe.
 
## How the packaged app runs your programs
The app starts a second copy of itself with `--pyco-child` to run each learner program
(that keeps the window from freezing and lets turtle open its own window). So the .exe
must be able to start itself. Do not rename it while it runs.
 
## Test on a clean PC (or a new Windows user account without Python)
1. Copy the zip, unzip it, run `PycobuddyDemo.exe`.
2. File > Open an example > hello > Run. Output must appear.
3. turtle square: a drawing window must open. Closing it must give a friendly message.
4. guess the number: the question box must work.
5. `import random` then `print(random.randint(1, 3))` must print a number.
6. Switch to 繁體中文 and 日本語: the labels must change.
7. save a note: `note.txt` must appear in `Documents\Pycobuddy Programs` (or next to a saved file).
 
## Troubleshooting
- **Antivirus / Defender removes or blocks the exe**: normal for unsigned PyInstaller apps. Add an exclusion for the `dist` folder, or demo from source with `python -m app_tk`.
- **SmartScreen "Windows protected your PC"**: click "More info", then "Run anyway".
- **Language box shows only English / Examples menu is empty**: `langpacks` or `examples` was not bundled. Run `python release\build.py --check`, then rebuild.
- **Turtle window does not open**: add `tkinter` and `turtle` to `HIDDEN` in `release\build.py` (they are there by default), rebuild, and look for "No module named" text in the output box.
- **A program prints nothing**: try a console build for debugging: remove `"--windowed"` from `command()` in `release\build.py` and rebuild.
- **"No module named X" in a learner program**: add X to the `HIDDEN` list and rebuild.
- **Build fails with "PyInstaller is not installed"**: run `pip install pyinstaller` in the active environment.