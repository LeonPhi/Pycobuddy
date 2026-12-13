"""Colours and fonts for the kid-friendly window. Only this file decides how things look."""
import tkinter.font as tkfont

COLORS = {
    "bg": "#FFF8E7",            # warm cream background
    "header": "#4F46E5",        # indigo banner
    "header_text": "#FFFFFF",
    "header_sub": "#E0E7FF",
    "panel_title": "#3730A3",
    "button": "#E0E7FF", "button_text": "#312E81", "button_active": "#C7D2FE",
    "run": "#16A34A", "run_active": "#15803D",
    "stop": "#DC2626", "stop_active": "#B91C1C",
    "fix": "#F59E0B", "fix_active": "#D97706",
    "disabled_bg": "#E5E7EB", "disabled_fg": "#9CA3AF",
    "code_bg": "#FFFFFF", "code_fg": "#1F2937", "caret": "#4F46E5", "select": "#C7D2FE",
    "numbers_bg": "#EEF2FF", "numbers_fg": "#6B7280",
    "border": "#C7D2FE",
    "mark_err": "#FCA5A5", "mark_warn": "#FDBA74",
    "output_bg": "#F8FAFC", "output_fg": "#111827", "echo_fg": "#1D4ED8", "info_fg": "#6B7280",
    "status_bg": "#E0E7FF", "status_fg": "#312E81",
    # note cards: (background, text colour)
    "k_confirmed": ("#FEE2E2", "#7F1D1D"),
    "k_possible": ("#FFEDD5", "#7C2D12"),
    "k_runtime": ("#FEE2E2", "#7F1D1D"),
    "k_note": ("#E0F2FE", "#0C4A6E"),
    "k_tip": ("#FEF9C3", "#713F12"),
    "k_cheer": ("#DCFCE7", "#14532D"),
    "bad_bg": "#FFFFFF", "bad_fg": "#B91C1C", "good_bg": "#FFFFFF", "good_fg": "#15803D", "tech_fg": "#6B7280",
}

UI_FONTS = ("Segoe UI", "Calibri", "Arial")
CODE_FONTS = ("Consolas", "MS Gothic", "Courier New")


def pick_family(root, candidates, fallback_font_name):
    """The first font on the list that this computer has, else Tk's own default."""
    have = set(tkfont.families(root))
    for name in candidates:
        if name in have:
            return name
    return tkfont.nametofont(fallback_font_name).actual("family")
