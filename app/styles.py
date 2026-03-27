import tkinter as tk
from tkinter import ttk


# ─── Color Palette ────────────────────────────────────────────────────────────

C = {
    # Surfaces
    "bg":            "#F1F5F9",   # page background
    "surface":       "#FFFFFF",   # cards / frames
    "surface_raised":"#F8FAFC",   # slightly lifted surface

    # Primary (blue)
    "primary":       "#3B82F6",
    "primary_hover": "#2563EB",
    "primary_light": "#DBEAFE",

    # Accent (cyan)
    "accent":        "#06B6D4",
    "accent_hover":  "#0891B2",

    # Text
    "text_primary":  "#1E293B",
    "text_secondary":"#64748B",
    "text_inverse":  "#FFFFFF",

    # Borders & dividers
    "border":        "#E2E8F0",
    "border_focus":  "#3B82F6",

    # Semantic
    "success":       "#10B981",
    "success_light": "#D1FAE5",
    "error":         "#EF4444",
    "error_light":   "#FEE2E2",
    "warning":       "#F59E0B",
    "warning_light": "#FEF3C7",

    # Nav rail
    "nav_bg":        "#1E293B",
    "nav_text":      "#94A3B8",
    "nav_active":    "#3B82F6",
    "nav_hover":     "#334155",
}


# ─── Font Helpers ─────────────────────────────────────────────────────────────

def _font(size: int, weight: str = "normal", family: str = "Segoe UI") -> tuple:
    return (family, size, weight)


FONT = {
    "h1":       _font(18, "bold"),
    "h2":       _font(14, "bold"),
    "h3":       _font(12, "bold"),
    "body":     _font(10),
    "body_sm":  _font(9),
    "label":    _font(10),
    "label_sm": _font(9),
    "mono":     _font(10, family="Consolas"),
}


# ─── Style Configuration ──────────────────────────────────────────────────────

def configure(root: tk.Tk | ttk.Frame | None = None):
    """Apply the Toolbox theme to the current ttk style registry."""
    style = ttk.Style(root)

    # ── General theme ────────────────────────────────────────────────────────
    style.theme_use("clam")   # closest to modern flat look on Windows

    # ── Frame / LabelFrame ────────────────────────────────────────────────────
    style.configure("TFrame", background=C["bg"])
    style.configure("Card.TFrame", background=C["surface"])

    style.configure(
        "TLabelFrame", background=C["surface"],
        foreground=C["text_primary"],
        font=FONT["h3"],
        bordercolor=C["border"],
        relief="solid",
    )
    style.configure(
        "TLabelFrame.Label",
        background=C["surface"],
        foreground=C["text_primary"],
        font=FONT["h3"],
    )
    # Padding around the label frame's label
    style.layout("TLabelFrame", [
        ("LabelFrame.border", {"children": [
            ("LabelFrame.frame", {"children": [
                ("LabelFrame.pad", {"sticky": "nswe", "children": [
                    ("LabelFrame.content", {"sticky": "nswe"})
                ]})
            ]})
        ]})
    ])

    # ── Labels ────────────────────────────────────────────────────────────────
    style.configure("TLabel", background=C["surface"], foreground=C["text_primary"])
    style.configure("Secondary.TLabel", foreground=C["text_secondary"])
    style.configure("H1.TLabel", font=FONT["h1"], foreground=C["text_primary"])
    style.configure("H2.TLabel", font=FONT["h2"], foreground=C["text_primary"])

    # ── Buttons ────────────────────────────────────────────────────────────────
    # Default
    style.configure(
        "TButton", font=FONT["label"], padding=(12, 6),
        background=C["surface"], foreground=C["text_primary"],
        bordercolor=C["border"], lightcolor=C["surface"],
        darkcolor=C["border"], relief="solid",
    )
    style.map(
        "TButton",
        background=[("active", C["primary_light"]), ("pressed", C["border"])],
        foreground=[("active", C["primary"])],
        bordercolor=[("focus", C["primary"])],
    )

    # Primary action
    style.configure(
        "Primary.TButton",
        font=FONT["label"], padding=(16, 8),
        background=C["primary"], foreground=C["text_inverse"],
        bordercolor=C["primary"], lightcolor=C["primary"],
        darkcolor=C["primary_hover"], relief="solid",
    )
    style.map(
        "Primary.TButton",
        background=[
            ("active", C["primary_hover"]),
            ("pressed", C["primary_hover"]),
            ("disabled", C["border"]),
        ],
        foreground=[("disabled", C["text_secondary"])],
        bordercolor=[("focus", C["primary"])],
    )

    # Accent / secondary action
    style.configure(
        "Accent.TButton",
        font=FONT["label"], padding=(12, 6),
        background=C["accent"], foreground=C["text_inverse"],
        bordercolor=C["accent"], lightcolor=C["accent"],
        darkcolor=C["accent_hover"], relief="solid",
    )
    style.map(
        "Accent.TButton",
        background=[("active", C["accent_hover"]), ("pressed", C["accent_hover"])],
    )

    # ── Entry ──────────────────────────────────────────────────────────────────
    style.configure(
        "TEntry", fieldbackground=C["surface"],
        foreground=C["text_primary"],
        bordercolor=C["border"], lightcolor=C["surface"],
        darkcolor=C["border"], padding=(8, 4),
    )
    style.map(
        "TEntry",
        fieldbackground=[("focus", C["surface"])],
        bordercolor=[("focus", C["primary"])],
    )

    # ── Combobox ───────────────────────────────────────────────────────────────
    style.configure(
        "TCombobox", fieldbackground=C["surface"],
        foreground=C["text_primary"], background=C["surface"],
        bordercolor=C["border"], arrowcolor=C["text_secondary"],
        padding=(8, 4),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", C["surface"])],
        bordercolor=[("focus", C["primary"])],
        arrowcolor=[("active", C["primary"])],
    )

    # ── Treeview ───────────────────────────────────────────────────────────────
    style.configure(
        "Treeview",
        background=C["surface"],
        foreground=C["text_primary"],
        fieldbackground=C["surface"],
        bordercolor=C["border"],
        rowheight=28,
        font=FONT["body"],
    )
    style.configure(
        "Treeview.Heading",
        background=C["surface_raised"],
        foreground=C["text_primary"],
        font=FONT["label_sm"],
        bordercolor=C["border"],
        relief="flat",
    )
    style.map(
        "Treeview",
        background=[("selected", C["primary_light"])],
        foreground=[("selected", C["primary"])],
    )
    style.map(
        "Treeview.Heading",
        background=[("active", C["border"])],
    )

    # ── Nav button style ──────────────────────────────────────────────────────
    style.configure(
        "Nav.TButton",
        font=FONT["label"],
        padding=(16, 12),
        background=C["nav_bg"],
        foreground=C["nav_text"],
        bordercolor=C["nav_bg"],
        lightcolor=C["nav_bg"],
        darkcolor=C["nav_bg"],
        relief="flat",
    )
    style.map(
        "Nav.TButton",
        background=[("active", C["nav_hover"]), ("pressed", C["nav_hover"])],
        foreground=[("active", C["text_inverse"])],
    )
    style.map(
        "Nav.Active.TButton",
        background=[("!active", C["nav_bg"])],
        foreground=[("!active", C["nav_active"])],
    )

    # ── Checkbutton ────────────────────────────────────────────────────────────
    style.configure(
        "TCheckbutton",
        background=C["surface"],
        foreground=C["text_primary"],
        font=FONT["label"],
    )
    style.map(
        "TCheckbutton",
        background=[("active", C["surface_raised"])],
    )

    return style
