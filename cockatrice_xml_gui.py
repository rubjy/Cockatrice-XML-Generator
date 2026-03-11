#!/usr/bin/env python3
"""
Cockatrice Custom Card Set XML Generator — GUI Edition
Requires Python 3.9+ (tkinter is included in standard library)
"""

import os
import glob
import uuid
import json
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, ElementTree, indent


# ── Constants ────────────────────────────────────────────────────────────────
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}

def _exe_dir() -> str:
    """Return the directory of the running exe (or script if not frozen)."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(_exe_dir(), "cockatrice_generator_config.json")

# ── Palette ───────────────────────────────────────────────────────────────────
BG        = "#0f0f13"
PANEL     = "#17171f"
BORDER    = "#2a2a3a"
GOLD      = "#c9a84c"
GOLD_DIM  = "#7a6030"
TEXT      = "#e8e0d0"
TEXT_DIM  = "#7a7570"
INPUT_BG  = "#1e1e28"
SUCCESS   = "#4caf7a"
ERROR     = "#e05a5a"
FONT_BODY = ("Georgia", 11)
FONT_MONO = ("Courier", 10)
FONT_H1   = ("Georgia", 18, "bold")
FONT_H2   = ("Georgia", 11, "bold")
FONT_SMALL= ("Courier", 9)


# ── Helpers ───────────────────────────────────────────────────────────────────
def collect_images(folder: str) -> list[tuple[str, str]]:
    images = []
    for entry in sorted(os.scandir(folder), key=lambda e: e.name.lower()):
        if entry.is_file():
            stem, ext = os.path.splitext(entry.name)
            if ext.lower() in IMAGE_EXTENSIONS:
                images.append((entry.name, stem))
    return images


def build_xml(set_code, set_longname, set_release, images) -> Element:
    root = Element("cockatrice_carddatabase", version="4")

    sets_el = SubElement(root, "sets")
    set_el  = SubElement(sets_el, "set")
    SubElement(set_el, "name").text        = set_code
    SubElement(set_el, "longname").text    = set_longname
    SubElement(set_el, "settype").text     = "Custom"
    SubElement(set_el, "releasedate").text = set_release

    cards_el = SubElement(root, "cards")
    for num, (filename, card_name) in enumerate(images, start=1):
        card_el = SubElement(cards_el, "card")
        SubElement(card_el, "name").text = card_name
        SubElement(card_el, "text").text = ""
        prop = SubElement(card_el, "prop")
        SubElement(prop, "layout").text        = "normal"
        SubElement(prop, "side").text          = "front"
        SubElement(prop, "type").text          = ""
        SubElement(prop, "maintype").text      = ""
        SubElement(prop, "manacost").text      = ""
        SubElement(prop, "cmc").text           = "0"
        SubElement(prop, "colors").text        = ""
        SubElement(prop, "coloridentity").text = ""
        set_ref = SubElement(
            card_el, "set",
            rarity="common",
            uuid=str(uuid.uuid4()),
            num=str(num),
            picurl=filename,
        )
        set_ref.text = set_code
        SubElement(card_el, "tablerow").text = "2"
    return root


def output_filename(out_dir: str, set_code: str) -> str:
    existing = glob.glob(os.path.join(out_dir, "[0-9][0-9].*.xml"))
    if existing:
        last = max(int(os.path.basename(f).split(".")[0]) for f in existing)
        prefix = f"{last + 1:02d}"
    else:
        prefix = "01"
    return os.path.join(out_dir, f"{prefix}.{set_code.lower()}cards.xml")


# ── Styled widgets ────────────────────────────────────────────────────────────
def styled_label(parent, text, font=FONT_BODY, fg=TEXT_DIM, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=PANEL, **kw)


def styled_entry(parent, textvariable=None, width=38):
    return tk.Entry(
        parent,
        textvariable=textvariable,
        width=width,
        font=FONT_MONO,
        bg=INPUT_BG,
        fg=TEXT,
        insertbackground=GOLD,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=GOLD,
    )


def separator(parent):
    return tk.Frame(parent, height=1, bg=BORDER)


# ── Main Application ──────────────────────────────────────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cockatrice XML Generator")
        self.resizable(False, False)
        self.configure(bg=BG)

        # ── Variables ─────────────────────────────────────────────────
        today = datetime.today().strftime("%Y-%m-%d")
        self.var_folder  = tk.StringVar()
        self.var_outdir  = tk.StringVar(value=_exe_dir())
        self.var_name    = tk.StringVar()
        self.var_code    = tk.StringVar()
        self.var_date    = tk.StringVar(value=today)

        self._build_ui()
        self._center()
        self._load_config()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ── Layout ────────────────────────────────────────────────────────────
    def _build_ui(self):
        outer = tk.Frame(self, bg=BG, padx=18, pady=18)
        outer.pack()

        panel = tk.Frame(outer, bg=PANEL, bd=0, highlightthickness=1,
                         highlightbackground=BORDER)
        panel.pack(fill="both", expand=True)

        # Header
        header = tk.Frame(panel, bg=GOLD, height=4)
        header.pack(fill="x")

        title_row = tk.Frame(panel, bg=PANEL, padx=24, pady=20)
        title_row.pack(fill="x")
        tk.Label(title_row, text="⬡", font=("Georgia", 22), fg=GOLD,
                 bg=PANEL).pack(side="left", padx=(0, 10))
        col = tk.Frame(title_row, bg=PANEL)
        col.pack(side="left")
        tk.Label(col, text="Cockatrice XML Generator",
                 font=FONT_H1, fg=TEXT, bg=PANEL).pack(anchor="w")
        tk.Label(col, text="Custom card set builder for Cockatrice",
                 font=FONT_SMALL, fg=TEXT_DIM, bg=PANEL).pack(anchor="w")

        separator(panel).pack(fill="x", padx=24)

        body = tk.Frame(panel, bg=PANEL, padx=24, pady=20)
        body.pack(fill="both")

        # ── Section: Folders ──────────────────────────────────────────
        self._section_label(body, "FOLDERS")

        self._folder_row(body, "Image folder",
                         "Folder containing your card images",
                         self.var_folder, self._browse_images)

        tk.Frame(body, height=8, bg=PANEL).pack()

        self._folder_row(body, "Output folder",
                         "Where to save the generated XML file",
                         self.var_outdir, self._browse_output)

        # ── Section: Set details ──────────────────────────────────────
        tk.Frame(body, height=16, bg=PANEL).pack()
        self._section_label(body, "SET DETAILS")

        self._field_row(body, "Set long name",
                        "e.g.  My Awesome Custom Set",
                        self.var_name)
        tk.Frame(body, height=8, bg=PANEL).pack()

        two = tk.Frame(body, bg=PANEL)
        two.pack(fill="x")
        self._field_col(two, "Set code", "e.g.  MCS", self.var_code, width=12)
        tk.Frame(two, width=16, bg=PANEL).pack(side="left")
        self._field_col(two, "Release date", "YYYY-MM-DD",
                        self.var_date, width=16)

        # ── Generate button ───────────────────────────────────────────
        tk.Frame(body, height=20, bg=PANEL).pack()
        separator(body).pack(fill="x")
        tk.Frame(body, height=16, bg=PANEL).pack()

        btn = tk.Button(
            body,
            text="Generate XML  →",
            font=("Georgia", 12, "bold"),
            fg=BG,
            bg=GOLD,
            activebackground=GOLD_DIM,
            activeforeground=TEXT,
            relief="flat",
            bd=0,
            padx=28,
            pady=10,
            cursor="hand2",
            command=self._generate,
        )
        btn.pack(anchor="e")

        # ── Log box ───────────────────────────────────────────────────
        tk.Frame(body, height=14, bg=PANEL).pack()
        self.log = tk.Text(
            body,
            height=7,
            font=FONT_SMALL,
            bg=INPUT_BG,
            fg=TEXT_DIM,
            insertbackground=GOLD,
            relief="flat",
            bd=0,
            highlightthickness=1,
            highlightbackground=BORDER,
            state="disabled",
            wrap="word",
        )
        self.log.pack(fill="x")
        self.log.tag_config("ok",   foreground=SUCCESS)
        self.log.tag_config("err",  foreground=ERROR)
        self.log.tag_config("info", foreground=GOLD)
        self.log.tag_config("dim",  foreground=TEXT_DIM)

        # Footer
        tk.Frame(panel, height=4, bg=GOLD_DIM).pack(fill="x", side="bottom")

    # ── Reusable sub-widgets ──────────────────────────────────────────────
    def _section_label(self, parent, text):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", pady=(0, 8))
        tk.Label(row, text=text, font=("Courier", 9, "bold"),
                 fg=GOLD, bg=PANEL).pack(side="left")
        tk.Frame(row, height=1, bg=BORDER).pack(
            side="left", fill="x", expand=True, padx=(10, 0), pady=6)

    def _folder_row(self, parent, label, hint, var, command):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x")
        styled_label(row, label, font=FONT_H2, fg=TEXT).pack(anchor="w")
        styled_label(row, hint).pack(anchor="w")
        tk.Frame(row, height=4, bg=PANEL).pack()
        inner = tk.Frame(row, bg=PANEL)
        inner.pack(fill="x")
        entry = styled_entry(inner, textvariable=var, width=44)
        entry.pack(side="left", fill="x", expand=True, ipady=5, padx=(0, 8))
        tk.Button(
            inner,
            text="Browse…",
            font=("Courier", 9),
            fg=GOLD,
            bg=INPUT_BG,
            activebackground=BORDER,
            activeforeground=GOLD,
            relief="flat",
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            highlightthickness=1,
            highlightbackground=GOLD_DIM,
            command=command,
        ).pack(side="left")

    def _field_row(self, parent, label, hint, var):
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x")
        styled_label(row, label, font=FONT_H2, fg=TEXT).pack(anchor="w")
        styled_label(row, hint).pack(anchor="w")
        tk.Frame(row, height=4, bg=PANEL).pack()
        styled_entry(row, textvariable=var, width=52).pack(
            anchor="w", fill="x", ipady=5)

    def _field_col(self, parent, label, hint, var, width=20):
        col = tk.Frame(parent, bg=PANEL)
        col.pack(side="left")
        styled_label(col, label, font=FONT_H2, fg=TEXT).pack(anchor="w")
        styled_label(col, hint).pack(anchor="w")
        tk.Frame(col, height=4, bg=PANEL).pack()
        styled_entry(col, textvariable=var, width=width).pack(
            anchor="w", ipady=5)

    # ── Actions ────────────────────────────────────────────────────────────
    def _browse_images(self):
        d = filedialog.askdirectory(title="Select folder containing card images")
        if d:
            self.var_folder.set(d)
            if not self.var_outdir.get():
                self.var_outdir.set(_exe_dir())
            self._scan_preview(d)
            self._save_config()

    def _browse_output(self):
        d = filedialog.askdirectory(title="Select output folder for XML file")
        if d:
            self.var_outdir.set(d)

    # ── Persistence ───────────────────────────────────────────────────────
    def _save_config(self):
        try:
            data = {"image_folder": self.var_folder.get()}
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _load_config(self):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            folder = data.get("image_folder", "")
            if folder and os.path.isdir(folder):
                self.var_folder.set(folder)
                self._scan_preview(folder)
        except Exception:
            pass

    def _on_close(self):
        self._save_config()
        self.destroy()

    def _scan_preview(self, folder):
        images = collect_images(folder)
        self._log_clear()
        if images:
            self._log(f"Found {len(images)} image(s) in folder:\n", "info")
            for fname, stem in images[:12]:
                self._log(f"  • {fname}\n", "dim")
            if len(images) > 12:
                self._log(f"  … and {len(images) - 12} more\n", "dim")
        else:
            self._log("No supported images found in that folder.\n", "err")

    def _generate(self):
        folder  = self.var_folder.get().strip()
        outdir  = self.var_outdir.get().strip()
        name    = self.var_name.get().strip()
        code    = self.var_code.get().strip().upper()
        release = self.var_date.get().strip()

        self._log_clear()

        # Validation
        errors = []
        if not folder or not os.path.isdir(folder):
            errors.append("Image folder path is missing or invalid.")
        if not outdir or not os.path.isdir(outdir):
            errors.append("Output folder path is missing or invalid.")
        if not name:
            errors.append("Set long name is required.")
        if not code:
            errors.append("Set code is required.")
        try:
            datetime.strptime(release, "%Y-%m-%d")
        except ValueError:
            errors.append("Release date must be in YYYY-MM-DD format.")

        if errors:
            for e in errors:
                self._log(f"✗  {e}\n", "err")
            return

        images = collect_images(folder)
        if not images:
            self._log("✗  No supported images found in the selected folder.\n", "err")
            return

        # Build & write XML
        root = build_xml(code, name, release, images)
        try:
            indent(root, space="  ")
        except AttributeError:
            pass

        out_path = output_filename(outdir, code)
        tree = ElementTree(root)
        tree.write(out_path, encoding="UTF-8", xml_declaration=True)

        self._log(f"✓  XML generated successfully!\n\n", "ok")
        self._log(f"File : {out_path}\n", "info")
        self._log(f"Set  : {code}  —  {name}\n", "info")
        self._log(f"Date : {release}\n", "info")
        self._log(f"Cards: {len(images)}\n", "info")

    # ── Log helpers ───────────────────────────────────────────────────────
    def _log(self, msg, tag="dim"):
        self.log.config(state="normal")
        self.log.insert("end", msg, tag)
        self.log.see("end")
        self.log.config(state="disabled")

    def _log_clear(self):
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

    # ── Utilities ─────────────────────────────────────────────────────────
    def _center(self):
        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"+{(sw - w) // 2}+{(sh - h) // 2}")


if __name__ == "__main__":
    app = App()
    app.mainloop()
