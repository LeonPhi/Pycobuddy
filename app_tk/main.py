"""Code Detective: the kid-friendly window. Start it with:  python -m app_tk.main

Everything clever (finding clues, wording, running programs, files) lives in project1_core
and is tested without a window. This file only draws things and reacts to clicks.
"""
# A packaged app starts itself again to run the learner's program. That must happen FIRST,
# before any window exists.
from pycobuddy_core.runner import maybe_run_child

maybe_run_child()

import os
import queue
import sys
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox, simpledialog, ttk

from pycobuddy_core import Document, LangPack, apply_fixes, check_cards, precheck, run_cards
from pycobuddy_core.files import list_examples, load_example
from pycobuddy_core.runner import start

from .theme import CODE_FONTS, COLORS as C, UI_FONTS, pick_family
from .widgets import CodeEditor, add_context_menu

LANGS = [("English (kid-friendly)", "en-kid"), ("繁體中文", "zh-Hant"), ("日本語", "ja")]
STARTER = '# Type your code here, then press Run!\nprint("Hello!")\n'
KINDS = ("confirmed", "possible", "runtime", "note", "tip", "cheer")


class App:
    def __init__(self, root):
        self.root = root
        self.doc = Document()
        self.pack = LangPack.load("en-kid")
        self.check = None            # the last pre-run check
        self.run_result = None       # the last run
        self.checked_source = ""
        self.handle = None           # the running program, if any
        self.events = queue.Queue()  # messages from helper threads to the window
        self.status = ("status_ready", {})
        self.labelled = []           # (widget, language key) pairs, relabelled when the language changes
        self.link_tags = []
        self.size = 14

        root.geometry("1180x740")
        root.minsize(900, 600)
        root.configure(bg=C["bg"])
        ui = pick_family(root, UI_FONTS, "TkDefaultFont")
        mono = pick_family(root, CODE_FONTS, "TkFixedFont")
        self.f_ui = tkfont.Font(root=root, family=ui, size=12)
        self.f_bold = tkfont.Font(root=root, family=ui, size=12, weight="bold")
        self.f_title = tkfont.Font(root=root, family=ui, size=22, weight="bold")
        self.f_code = tkfont.Font(root=root, family=mono, size=self.size)
        self.f_note = tkfont.Font(root=root, family=ui, size=self.size - 1)
        self.f_note_bold = tkfont.Font(root=root, family=ui, size=self.size - 1, weight="bold")
        self.f_head = tkfont.Font(root=root, family=ui, size=self.size + 2, weight="bold")
        self.f_small = tkfont.Font(root=root, family=ui, size=4)

        self.build_ui()
        self.configure_note_tags()
        self.doc.new(STARTER)
        self.editor.set_text(STARTER)
        self.apply_language()
        root.protocol("WM_DELETE_WINDOW", self.on_quit)
        self.bind_keys()
        self.poll()

    # ------------------------------------------------------------------ small helpers
    def t(self, key):
        return self.pack.ui(key)

    def label(self, widget, key):
        """Remember that `widget` shows the words for `key`, so a language change can update it."""
        self.labelled.append((widget, key))
        widget.config(text=self.t(key))
        return widget

    def button(self, parent, key, command, bg, fg="#FFFFFF", active=None, bold=True):
        b = tk.Button(parent, command=command, bg=bg, fg=fg, activebackground=active or bg, activeforeground=fg,
                      font=self.f_bold if bold else self.f_ui, relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                      disabledforeground=C["disabled_fg"])
        return self.label(b, key)

    def set_status(self, key, **values):
        self.status = (key, values)
        text = self.t(key)
        self.status_label.config(text=text.format(**values) if values else text)

    # ------------------------------------------------------------------ building the window
    def build_ui(self):
        root = self.root
        header = tk.Frame(root, bg=C["header"])
        header.pack(fill="x")
        titles = tk.Frame(header, bg=C["header"])
        titles.pack(side="left", padx=18, pady=8)
        self.title_label = tk.Label(titles, bg=C["header"], fg=C["header_text"], font=self.f_title, anchor="w")
        self.title_label.pack(anchor="w")
        self.subtitle_label = tk.Label(titles, bg=C["header"], fg=C["header_sub"], font=self.f_ui, anchor="w")
        self.subtitle_label.pack(anchor="w")
        lang_box = tk.Frame(header, bg=C["header"])
        lang_box.pack(side="right", padx=18)
        self.lang_text = tk.Label(lang_box, bg=C["header"], fg=C["header_sub"], font=self.f_ui)
        self.lang_text.pack(side="left", padx=(0, 8))
        self.lang_combo = ttk.Combobox(lang_box, state="readonly", width=22, font=self.f_ui,
                                       values=[name for name, _ in LANGS])
        self.lang_combo.current(0)
        self.lang_combo.pack(side="left")
        self.lang_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_language())

        bar = tk.Frame(root, bg=C["bg"])
        bar.pack(fill="x", padx=12, pady=8)
        for key, cmd in (("btn_new", self.new_file), ("btn_open", self.open_file), ("btn_save", self.save_file)):
            self.button(bar, key, cmd, C["button"], C["button_text"], C["button_active"]).pack(side="left", padx=(0, 6))
        tk.Frame(bar, width=14, bg=C["bg"]).pack(side="left")
        self.run_btn = self.button(bar, "btn_run", self.on_run, C["run"], active=C["run_active"])
        self.run_btn.pack(side="left", padx=(0, 6))
        self.stop_btn = self.button(bar, "btn_stop", self.on_stop, C["stop"], active=C["stop_active"])
        self.stop_btn.pack(side="left", padx=(0, 6))
        self.stop_btn.config(state="disabled", bg=C["disabled_bg"])
        self.fix_btn = self.button(bar, "btn_fix", self.on_fix, C["fix"], "#1F2937", C["fix_active"])
        # (the Fix button is only packed while there is something to fix: see update_fix_button)
        self.tech_var = tk.BooleanVar(value=False)
        self.tech_check = tk.Checkbutton(bar, variable=self.tech_var, command=self.render_cards, bg=C["bg"],
                                         activebackground=C["bg"], font=self.f_ui, fg=C["button_text"])
        self.label(self.tech_check, "chk_technical").pack(side="right")
        self.button(bar, "btn_bigger", lambda: self.zoom(+1), C["button"], C["button_text"], C["button_active"]).pack(side="right", padx=4)
        self.button(bar, "btn_smaller", lambda: self.zoom(-1), C["button"], C["button_text"], C["button_active"]).pack(side="right", padx=4)

        self.status_label = tk.Label(root, anchor="w", bg=C["status_bg"], fg=C["status_fg"], font=self.f_ui, padx=14, pady=5)
        self.status_label.pack(side="bottom", fill="x")

        paned = ttk.PanedWindow(root, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        left = tk.Frame(paned, bg=C["bg"])
        right = tk.Frame(paned, bg=C["bg"])
        paned.add(left, weight=3)
        paned.add(right, weight=2)

        self.code_title = self.label(self.panel_title(left), "lbl_code")
        self.editor = CodeEditor(left, C, self.f_code, on_change=self.on_edit)
        self.editor.pack(fill="both", expand=True)
        add_context_menu(self.editor.text, self.t, editable=True)

        right_paned = ttk.PanedWindow(right, orient="vertical")
        right_paned.pack(fill="both", expand=True)
        notes_frame = tk.Frame(right_paned, bg=C["bg"])
        output_frame = tk.Frame(right_paned, bg=C["bg"])
        right_paned.add(notes_frame, weight=3)
        right_paned.add(output_frame, weight=1)
        self.label(self.panel_title(notes_frame), "lbl_notes")
        self.notes = self.read_only_text(notes_frame, "#FFFFFF", C["code_fg"], self.f_note)
        self.label(self.panel_title(output_frame), "lbl_output")
        self.output = self.read_only_text(output_frame, C["output_bg"], C["output_fg"], self.f_code)
        self.output.tag_config("echo", foreground=C["echo_fg"])
        self.output.tag_config("info", foreground=C["info_fg"])

    def panel_title(self, parent):
        lab = tk.Label(parent, bg=C["bg"], fg=C["panel_title"], font=self.f_bold, anchor="w")
        lab.pack(fill="x", pady=(0, 2))
        return lab

    def read_only_text(self, parent, bg, fg, font):
        frame = tk.Frame(parent, bg=C["border"], padx=1, pady=1)
        frame.pack(fill="both", expand=True)
        text = tk.Text(frame, wrap="word", state="disabled", font=font, bg=bg, fg=fg, relief="flat", padx=12, pady=8,
                       cursor="arrow", highlightthickness=0, selectbackground=C["select"], selectforeground=fg)
        bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.config(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        add_context_menu(text, self.t, editable=False)
        return text

    def configure_note_tags(self):
        n = self.notes
        for kind in KINDS:
            bg, fg = C["k_" + kind]
            n.tag_config("k_" + kind, background=bg, foreground=fg, lmargin1=12, lmargin2=12, rmargin=12,
                         spacing1=2, spacing3=2)
        n.tag_config("head", font=self.f_head)
        n.tag_config("label", font=self.f_note_bold)
        n.tag_config("body", font=self.f_note)
        n.tag_config("tech", foreground=C["tech_fg"], font=self.f_note)
        n.tag_config("bad", font=self.f_code, foreground=C["bad_fg"], background=C["bad_bg"], lmargin1=28, lmargin2=28)
        n.tag_config("good", font=self.f_code, foreground=C["good_fg"], background=C["good_bg"], lmargin1=28, lmargin2=28)
        n.tag_config("gap", font=self.f_small)

    # ------------------------------------------------------------------ language and menus
    def apply_language(self):
        code = LANGS[self.lang_combo.current()][1]
        self.pack = LangPack.load(code)
        self.title_label.config(text="★ " + self.t("app_title"))
        self.subtitle_label.config(text=self.t("app_subtitle"))
        self.lang_text.config(text=self.t("lbl_language"))
        for widget, key in self.labelled:
            widget.config(text=self.t(key))
        self.build_menus()
        self.render_cards()
        self.set_status(*self.status[:1], **self.status[1])
        self.on_edit()

    def build_menus(self):
        t, root = self.t, self.root
        bar = tk.Menu(root)
        file_menu = tk.Menu(bar, tearoff=0)
        file_menu.add_command(label=t("menu_new"), accelerator="Ctrl+N", command=self.new_file)
        file_menu.add_command(label=t("menu_open"), accelerator="Ctrl+O", command=self.open_file)
        examples = tk.Menu(file_menu, tearoff=0)
        for name in list_examples():
            examples.add_command(label=name[:-3].replace("_", " "), command=lambda n=name: self.open_example(n))
        file_menu.add_cascade(label=t("menu_examples"), menu=examples)
        file_menu.add_separator()
        file_menu.add_command(label=t("menu_save"), accelerator="Ctrl+S", command=self.save_file)
        file_menu.add_command(label=t("menu_save_as"), accelerator="Ctrl+Shift+S", command=self.save_as)
        file_menu.add_command(label=t("menu_folder"), command=self.show_folder)
        file_menu.add_separator()
        file_menu.add_command(label=t("menu_quit"), command=self.on_quit)
        edit_menu = tk.Menu(bar, tearoff=0)
        for key, event, accel in (("menu_undo", "<<Undo>>", "Ctrl+Z"), ("menu_redo", "<<Redo>>", "Ctrl+Y"),
                                  (None, None, None), ("menu_cut", "<<Cut>>", "Ctrl+X"),
                                  ("menu_copy", "<<Copy>>", "Ctrl+C"), ("menu_paste", "<<Paste>>", "Ctrl+V")):
            if key is None:
                edit_menu.add_separator()
            else:
                edit_menu.add_command(label=t(key), accelerator=accel, command=lambda e=event: self.edit_event(e))
        edit_menu.add_separator()
        edit_menu.add_command(label=t("menu_select_all"), accelerator="Ctrl+A", command=self.select_all_here)
        run_menu = tk.Menu(bar, tearoff=0)
        run_menu.add_command(label=t("btn_run"), accelerator="F5", command=self.on_run)
        run_menu.add_command(label=t("btn_stop"), accelerator="Shift+F5", command=self.on_stop)
        bar.add_cascade(label=t("menu_file"), menu=file_menu)
        bar.add_cascade(label=t("menu_edit"), menu=edit_menu)
        bar.add_cascade(label=t("menu_run"), menu=run_menu)
        root.config(menu=bar)

    def edit_event(self, event):
        widget = self.root.focus_get() or self.editor.text
        widget.event_generate(event)

    def select_all_here(self):
        widget = self.root.focus_get()
        if isinstance(widget, tk.Text):
            widget.tag_add("sel", "1.0", "end-1c")

    def bind_keys(self):
        keys = {"<Control-n>": self.new_file, "<Control-o>": self.open_file, "<Control-s>": self.save_file,
                "<Control-Shift-S>": self.save_as, "<F5>": self.on_run, "<Shift-F5>": self.on_stop}

        def wrap(func):
            return lambda event: (func(), "break")[1]       # "break" stops Text's own use of Ctrl+O / Ctrl+N

        for sequence, func in keys.items():
            self.root.bind(sequence, wrap(func))
            self.editor.text.bind(sequence, wrap(func))
        self.root.bind_all("<Control-MouseWheel>", lambda e: (self.zoom(1 if e.delta > 0 else -1), "break")[1])

    def zoom(self, delta):
        self.size = max(9, min(34, self.size + delta))
        self.f_code.configure(size=self.size)
        self.f_note.configure(size=self.size - 1)
        self.f_note_bold.configure(size=self.size - 1)
        self.f_head.configure(size=self.size + 2)
        self.editor.font_changed()

    # ------------------------------------------------------------------ files
    def on_edit(self):
        self.root.title(self.doc.title(self.editor.get_text(), self.t("app_title")))

    def file_types(self):
        return [(self.t("dialog_python_files"), "*.py *.pyw"), (self.t("dialog_all_files"), "*.*")]

    def reset_results(self):
        self.check, self.run_result = None, None
        self.editor.clear_marks()
        self.update_fix_button()
        self.render_cards()

    def maybe_save(self):
        """True if it is fine to continue (saved, or the learner chose not to save)."""
        if not self.doc.is_dirty(self.editor.get_text()):
            return True
        answer = messagebox.askyesnocancel(self.t("ask_save_title"), self.t("ask_save_text"), parent=self.root)
        if answer is None:
            return False
        return self.save_file() if answer else True

    def new_file(self):
        if self.maybe_save():
            self.doc.new()
            self.editor.set_text("")
            self.reset_results()
            self.set_status("status_ready")
            self.on_edit()

    def open_file(self):
        if not self.maybe_save():
            return
        path = filedialog.askopenfilename(parent=self.root, initialdir=str(self.doc.run_folder()),
                                          filetypes=self.file_types())
        if not path:
            return
        try:
            text = self.doc.open(path)
        except OSError as problem:
            messagebox.showerror(self.t("err_title"), f"{self.t('err_open')}\n{problem}", parent=self.root)
            return
        self.editor.set_text(text)
        self.reset_results()
        self.set_status("status_opened")
        self.on_edit()

    def open_example(self, name):
        if self.maybe_save():
            self.doc.new(load_example(name), name)
            self.editor.set_text(load_example(name))
            self.reset_results()
            self.set_status("status_opened")
            self.on_edit()

    def save_file(self):
        if self.doc.path is None:
            return self.save_as()
        return self._save(None)

    def save_as(self):
        path = filedialog.asksaveasfilename(parent=self.root, initialdir=str(self.doc.run_folder()),
                                            initialfile=self.doc.name, defaultextension=".py",
                                            filetypes=self.file_types())
        return self._save(path) if path else False

    def _save(self, path):
        try:
            self.doc.save(self.editor.get_text(), path)
        except OSError as problem:
            messagebox.showerror(self.t("err_title"), f"{self.t('err_save')}\n{problem}", parent=self.root)
            return False
        self.set_status("status_saved")
        self.on_edit()
        return True

    def show_folder(self):
        folder = self.doc.run_folder()
        if sys.platform == "win32":
            os.startfile(str(folder))                         # opens File Explorer
        else:
            messagebox.showinfo(self.t("folder_title"), str(folder), parent=self.root)

    def on_quit(self):
        if self.handle is not None and self.handle.running:
            self.handle.stop()
        if self.maybe_save():
            self.root.destroy()

    # ------------------------------------------------------------------ checking and running
    def on_run(self):
        if self.handle is not None and self.handle.running:
            return
        source = self.editor.get_text()
        self.checked_source, self.run_result = source, None
        self.check = precheck(source)
        self.show_marks()
        self.update_fix_button()
        self.render_cards()
        if self.check.blocks_run:
            self.set_status("status_fix_first")
            return
        self.output_clear()
        folder = self.doc.run_folder()
        self.output_write(self.t("files_go_here").format(folder=folder) + "\n", "info")
        self.set_running(True)
        self.set_status("status_running")
        self.handle = start(source, cwd=str(folder),
                            on_output=lambda s: self.events.put(("out", s)),
                            on_input=self.ask_from_thread,
                            on_done=lambda r: self.events.put(("done", r)))

    def on_stop(self):
        if self.handle is not None and self.handle.running:
            self.handle.stop()

    def ask_from_thread(self, prompt):
        """Called in a helper thread when the program uses input(): ask in the window, wait for the answer."""
        reply = queue.Queue()
        self.events.put(("input", prompt, reply))
        return reply.get()

    def poll(self):
        """Every 40 ms: move messages from the helper threads into the window (only this thread may draw)."""
        try:
            while True:
                item = self.events.get_nowait()
                if item[0] == "out":
                    self.output_write(item[1])
                elif item[0] == "input":
                    self.answer_input(item[1], item[2])
                elif item[0] == "done":
                    self.finish_run(item[1])
        except queue.Empty:
            pass
        self.root.after(40, self.poll)

    def answer_input(self, prompt, reply):
        answer = simpledialog.askstring(self.t("ask_input_title"), prompt or " ", parent=self.root)
        if answer is not None:
            self.output_write(answer + "\n", "echo")
        reply.put(answer)                                      # None (Cancel) means "no more input"

    def finish_run(self, result):
        self.handle, self.run_result = None, result
        self.set_running(False)
        self.set_status("status_finished")
        if result.status == "error" and result.error is not None and result.error.span:
            self.editor.mark_line(result.error.span.line, "err")
        self.render_cards()

    def set_running(self, running):
        self.run_btn.config(state="disabled" if running else "normal", bg=C["disabled_bg"] if running else C["run"])
        self.stop_btn.config(state="normal" if running else "disabled", bg=C["stop"] if running else C["disabled_bg"])

    def show_marks(self):
        self.editor.clear_marks()
        for diag in self.check.diagnostics:
            if diag.span:
                tag = "err" if diag.certainty.value == "confirmed" else "warn"
                self.editor.mark(diag.span.line, diag.span.col, diag.span.end_col, tag)

    # ------------------------------------------------------------------ fixing
    def update_fix_button(self):
        has_fix = bool(self.check and any(d.fix for d in self.check.diagnostics))
        if has_fix and not self.fix_btn.winfo_ismapped():
            self.fix_btn.pack(side="left", padx=(6, 0))
        elif not has_fix:
            self.fix_btn.pack_forget()

    def on_fix(self):
        if not self.check:
            return
        count = sum(1 for d in self.check.diagnostics if d.fix)
        if not count or not messagebox.askyesno(self.t("ask_fix_title"), self.t("fix_ask").format(count=count),
                                                parent=self.root):
            return
        fixed = apply_fixes(self.editor.get_text(), self.check.diagnostics)   # nothing changes before this click
        self.editor.replace_text(fixed)
        self.checked_source, self.run_result = fixed, None
        self.check = precheck(fixed)
        self.show_marks()
        self.update_fix_button()
        self.render_cards()
        self.set_status("status_fixed")

    # ------------------------------------------------------------------ drawing the detective notes
    def render_cards(self):
        n = self.notes
        for tag in self.link_tags:
            n.tag_delete(tag)
        self.link_tags = []
        n.config(state="normal")
        n.delete("1.0", "end")
        cards = []
        technical = self.tech_var.get()
        if self.check is not None:
            cards += check_cards(self.pack, self.check, self.checked_source, technical,
                                 cheer_when_clean=self.run_result is None)
        if self.run_result is not None:
            cards += run_cards(self.pack, self.run_result, self.checked_source, technical)
        for index, card in enumerate(cards):
            self.draw_card(index, card)
        n.config(state="disabled")

    def draw_card(self, index, card):
        n, kind = self.notes, "k_" + card.kind
        n.insert("end", f"{card.emoji} {card.title}\n".strip() + "\n", (kind, "head"))
        problem = card.kind in ("confirmed", "possible", "runtime")
        if problem:
            self.section(kind, "where_label", card.where, link=card if card.line else None, index=index)
            self.section(kind, "what_label", card.what)
            self.section(kind, "try_label", card.todo)
        else:                                                  # notes, tips and cheers: just friendly words
            n.insert("end", card.what + "\n", (kind, "body"))
            n.insert("end", card.todo + "\n", (kind, "body"))
        if card.example_bad:
            n.insert("end", self.t("example_bad_label") + "\n", (kind, "label"))
            n.insert("end", card.example_bad + "\n", ("bad",))
        if card.example_good:
            n.insert("end", self.t("example_good_label") + "\n", (kind, "label"))
            n.insert("end", card.example_good + "\n", ("good",))
        if card.technical:
            n.insert("end", f"{self.t('technical_label')}: {card.technical}\n", (kind, "tech"))
        n.insert("end", "\n", ("gap",))

    def section(self, kind, label_key, text, link=None, index=0):
        n = self.notes
        n.insert("end", self.t(label_key) + "\n", (kind, "label"))
        tags = (kind, "body")
        if link is not None:                                   # "Where to look" jumps to the code when clicked
            name = f"link{index}"
            self.link_tags.append(name)
            n.tag_config(name, underline=True)
            n.tag_bind(name, "<Button-1>", lambda e, c=link: self.editor.goto(c.line, c.col, c.end_col))
            n.tag_bind(name, "<Enter>", lambda e: n.config(cursor="hand2"))
            n.tag_bind(name, "<Leave>", lambda e: n.config(cursor="arrow"))
            tags = (kind, "body", name)
        n.insert("end", text + "\n", tags)

    # ------------------------------------------------------------------ the output box
    def output_clear(self):
        self.output.config(state="normal")
        self.output.delete("1.0", "end")
        self.output.config(state="disabled")

    def output_write(self, text, tag=None):
        self.output.config(state="normal")
        self.output.insert("end", text, (tag,) if tag else ())
        self.output.see("end")
        self.output.config(state="disabled")


def main():
    if sys.platform == "win32":
        try:                                                   # sharp text on high-resolution screens
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    try:
        App(root)
    except Exception as problem:                               # never leave the learner with a blank crash
        messagebox.showerror("Code Detective", f"Sorry, the app could not start:\n{problem}")
        raise
    root.mainloop()


if __name__ == "__main__":
    main()
