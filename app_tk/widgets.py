"""Reusable window parts: the right-click menu, line numbers, and the code editor.

IME note: Tkinter on Windows handles input-method (IME) typing by itself, so we do NOT
catch ordinary typing keys. We only react to Return and Tab (to indent nicely).
"""
import re
import sys
import tkinter as tk
from tkinter import ttk


def select_all(widget):
    widget.tag_add("sel", "1.0", "end-1c")
    return "break"


def add_context_menu(widget, label, editable):
    """Give a Text widget a right-click menu (copy, paste, ...).

    label(name) -> text   returns the words for the current language.
    editable=False builds a smaller menu (only Copy and Select all).
    """
    def popup(event):
        widget.focus_set()
        menu = tk.Menu(widget, tearoff=0)
        has_selection = bool(widget.tag_ranges("sel"))
        on = tk.NORMAL if has_selection else tk.DISABLED
        if editable:
            try:
                has_clipboard = bool(widget.clipboard_get())
            except tk.TclError:
                has_clipboard = False
            menu.add_command(label=label("menu_undo"), command=lambda: widget.event_generate("<<Undo>>"))
            menu.add_command(label=label("menu_redo"), command=lambda: widget.event_generate("<<Redo>>"))
            menu.add_separator()
            menu.add_command(label=label("menu_cut"), state=on, command=lambda: widget.event_generate("<<Cut>>"))
        menu.add_command(label=label("menu_copy"), state=on, command=lambda: widget.event_generate("<<Copy>>"))
        if editable:
            menu.add_command(label=label("menu_paste"), state=tk.NORMAL if has_clipboard else tk.DISABLED,
                             command=lambda: widget.event_generate("<<Paste>>"))
            menu.add_command(label=label("menu_delete"), state=on,
                             command=lambda: widget.delete("sel.first", "sel.last"))
        menu.add_separator()
        menu.add_command(label=label("menu_select_all"), command=lambda: select_all(widget))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    widget.bind("<Button-3>", popup)                       # right-click (Windows, Linux)
    if sys.platform == "darwin":                           # Mac: two-finger click / Control-click
        widget.bind("<Button-2>", popup)
        widget.bind("<Control-Button-1>", popup)
    widget.bind("<Control-a>", lambda e: select_all(widget))
    widget.bind("<Control-A>", lambda e: select_all(widget))


class LineNumbers(tk.Canvas):
    """The little column of line numbers beside the code."""

    def __init__(self, master, text, font, colors):
        super().__init__(master, width=44, highlightthickness=0, bg=colors["numbers_bg"])
        self.text, self.font, self.fg = text, font, colors["numbers_fg"]

    def redraw(self, *_):
        self.delete("all")
        last = int(self.text.index("end-1c").split(".")[0])
        width = self.font.measure("0") * max(3, len(str(last))) + 14
        if int(self.cget("width")) != width:
            self.config(width=width)
        index = self.text.index("@0,0")
        for _ in range(500):                               # safety stop; a screen never has this many lines
            info = self.text.dlineinfo(index)
            if info is None:
                break
            self.create_text(width - 8, info[1], anchor="ne", text=index.split(".")[0],
                             font=self.font, fill=self.fg)
            index = self.text.index(f"{index}+1line")


class CodeEditor(tk.Frame):
    """A Text box for code with line numbers, scrollbars, tab/auto-indent and error marks."""

    def __init__(self, master, colors, font, on_change=None):
        super().__init__(master, bg=colors["border"], padx=1, pady=1)
        self.font, self.on_change = font, on_change
        self.text = tk.Text(self, wrap="none", undo=True, autoseparators=True, maxundo=-1, font=font,
                            bg=colors["code_bg"], fg=colors["code_fg"], insertbackground=colors["caret"],
                            selectbackground=colors["select"], selectforeground=colors["code_fg"],
                            relief="flat", padx=8, pady=6, highlightthickness=0, insertwidth=2)
        self.numbers = LineNumbers(self, self.text, font, colors)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self._yview)
        self.hbar = ttk.Scrollbar(self, orient="horizontal", command=self.text.xview)
        self.text.config(yscrollcommand=self._on_yscroll, xscrollcommand=self.hbar.set)
        self.numbers.grid(row=0, column=0, sticky="ns")
        self.text.grid(row=0, column=1, sticky="nsew")
        self.vbar.grid(row=0, column=2, sticky="ns")
        self.hbar.grid(row=1, column=1, sticky="ew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.text.tag_config("err", background=colors["mark_err"])
        self.text.tag_config("warn", background=colors["mark_warn"])
        self.text.tag_raise("sel")
        self.text.bind("<<Modified>>", self._modified)
        self.text.bind("<Configure>", lambda e: self.numbers.redraw())
        self.text.bind("<KeyRelease>", lambda e: self.numbers.redraw())
        self.text.bind("<Return>", self._on_return)
        self.text.bind("<Tab>", self._on_tab)
        self.font_changed()

    # --- scrolling and redraw
    def _yview(self, *args):
        self.text.yview(*args)
        self.numbers.redraw()

    def _on_yscroll(self, first, last):
        self.vbar.set(first, last)
        self.numbers.redraw()

    def _modified(self, _event=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self.numbers.redraw()
            if self.on_change:
                self.on_change()

    def font_changed(self):
        """Call after the shared font's size changed."""
        self.text.config(tabs=(self.font.measure("    "),))
        self.numbers.redraw()

    # --- typing helpers
    def _on_return(self, _event):
        """Enter keeps the indent of the line above, and adds 4 spaces after a colon."""
        if self.text.tag_ranges("sel"):
            self.text.delete("sel.first", "sel.last")
        before = self.text.get("insert linestart", "insert")
        indent = re.match(r"[ ]*", before).group(0)
        if before.rstrip().endswith(":"):
            indent += "    "
        self.text.insert("insert", "\n" + indent)
        self.text.see("insert")
        return "break"

    def _on_tab(self, _event):
        """Tab types 4 spaces (Python likes spaces better than Tab characters)."""
        self.text.insert("insert", "    ")
        return "break"

    # --- text access
    def get_text(self):
        return self.text.get("1.0", "end-1c")

    def set_text(self, new_text):
        """Replace everything (used by New/Open). Clears undo history and marks."""
        self.text.delete("1.0", "end")
        self.text.insert("1.0", new_text)
        self.text.edit_reset()
        self.text.edit_modified(False)
        self.text.mark_set("insert", "1.0")
        self.clear_marks()
        self.numbers.redraw()

    def replace_text(self, new_text):
        """Replace everything but keep the cursor and let Undo bring the old text back."""
        where = self.text.index("insert")
        self.text.edit_separator()
        self.text.delete("1.0", "end")
        self.text.insert("1.0", new_text)
        self.text.mark_set("insert", where)
        self.text.edit_separator()
        self.numbers.redraw()

    # --- marks and jumping
    def clear_marks(self):
        self.text.tag_remove("err", "1.0", "end")
        self.text.tag_remove("warn", "1.0", "end")

    def mark(self, line, col, end_col, tag):
        start = f"{line}.{max(col - 1, 0)}"
        if end_col:
            end = f"{line}.{end_col - 1}"
        else:
            end = self.text.index(f"{start} wordend")
            if self.text.compare(end, "<=", start):
                end = self.text.index(f"{start}+1c")
        self.text.tag_add(tag, start, end)

    def mark_line(self, line, tag):
        self.text.tag_add(tag, f"{line}.0", f"{line}.0 lineend")

    def goto(self, line, col=1, end_col=None):
        start = f"{line}.{max((col or 1) - 1, 0)}"
        end = f"{line}.{end_col - 1}" if end_col else f"{line}.0 lineend"
        self.text.focus_set()
        self.text.see(start)
        self.text.mark_set("insert", start)
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_add("sel", start, end)
        self.numbers.redraw()
