# -*- coding: utf-8 -*-
"""
============================================================
  SISTEM RUTE OPTIMAL MOBIL HIS - VISUALISASI GRAFIS
  Studi Kasus : Mobil HIS Mengantarkan Penumpang
  Metode      : Generate and Test (TSP)
  GUI         : Tkinter (built-in Python)
============================================================
"""

import itertools
import math
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Dict, List, Tuple, Optional
import random
import time
import threading


# ─────────────────────────────────────────────────
#  Warna & Tema
# ─────────────────────────────────────────────────
THEME = {
    "bg_dark":      "#0d1117",
    "bg_panel":     "#161b22",
    "bg_card":      "#1c2333",
    "border":       "#30363d",
    "accent":       "#58a6ff",
    "accent2":      "#7ee787",
    "accent3":      "#f79000",
    "accent4":      "#ff7b72",
    "text_primary": "#e6edf3",
    "text_muted":   "#8b949e",
    "node_default": "#21262d",
    "node_active":  "#1f6feb",
    "node_best":    "#238636",
    "edge_default": "#30363d",
    "edge_current": "#f79000",
    "edge_best":    "#2ea043",
    "highlight":    "#ffd700",
    "white":        "#ffffff",
}

# Jarak default 6 lokasi Mobil HIS (a-f)
DEFAULT_JARAK = {
    ('a','b'): 2, ('a','c'): 4, ('a','d'): 1,
    ('a','e'): 3, ('a','f'): 5,
    ('b','c'): 3, ('b','d'): 4, ('b','e'): 2,
    ('b','f'): 1,
    ('c','d'): 3, ('c','e'): 5, ('c','f'): 2,
    ('d','e'): 1, ('d','f'): 4,
    ('e','f'): 3,
}
DEFAULT_KOTA = ['a', 'b', 'c', 'd', 'e', 'f']


# ─────────────────────────────────────────────────
#  Fungsi Algoritma TSP - Rute Mobil HIS
# ─────────────────────────────────────────────────
def hitung_panjang(lintasan: tuple, jarak: dict, kembali: bool = True) -> Optional[float]:
    total = 0.0
    kota_list = list(lintasan)
    if kembali:
        kota_list.append(lintasan[0])
    for i in range(len(kota_list) - 1):
        a, b = kota_list[i], kota_list[i + 1]
        if (a, b) in jarak:
            total += jarak[(a, b)]
        elif (b, a) in jarak:
            total += jarak[(b, a)]
        else:
            return None
    return total


def format_lintasan(lintasan: tuple, kembali: bool = True) -> str:
    nama = [k.upper() for k in lintasan]
    if kembali:
        nama.append(lintasan[0].upper())
    return " → ".join(nama)


def generate_all(kota_list: list, jarak: dict, kembali: bool = True) -> list:
    kota_awal = kota_list[0]
    lainnya = kota_list[1:]
    results = []
    best_path, best_len = None, float('inf')
    for perm in itertools.permutations(lainnya):
        path = (kota_awal,) + perm
        panjang = hitung_panjang(path, jarak, kembali)
        is_update = False
        if panjang is not None and panjang < best_len:
            best_path = path
            best_len = panjang
            is_update = True
        results.append({
            "lintasan":  path,
            "panjang":   panjang,
            "is_update": is_update,
            "valid":     panjang is not None,
            "best_path": best_path,
            "best_len":  best_len if best_path else None,
        })
    return results


# ─────────────────────────────────────────────────
#  Dialog Input Lokasi & Jarak Mobil HIS
# ─────────────────────────────────────────────────
class InputDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Input Data Lokasi — Mobil HIS")
        self.configure(bg=THEME["bg_dark"])
        self.resizable(False, False)
        self.result = None

        self._build_ui()
        self.grab_set()
        self.wait_window()

    def _build_ui(self):
        pad = {"padx": 14, "pady": 8}

        # ─ Header ─
        tk.Label(self, text="⚙  Konfigurasi Rute Mobil HIS", font=("Segoe UI", 14, "bold"),
                 bg=THEME["bg_dark"], fg=THEME["accent"]).pack(**pad, anchor="w")
        tk.Frame(self, height=1, bg=THEME["border"]).pack(fill="x", padx=14)

        # ─ Kota ─
        frm = tk.Frame(self, bg=THEME["bg_dark"])
        frm.pack(fill="x", **pad)
        tk.Label(frm, text="Nama Lokasi (pisah spasi):", font=("Segoe UI", 10),
                 bg=THEME["bg_dark"], fg=THEME["text_primary"]).grid(row=0, column=0, sticky="w")
        self.kota_var = tk.StringVar(value="a b c d e f")
        tk.Entry(frm, textvariable=self.kota_var, width=30, bg=THEME["bg_card"],
                 fg=THEME["text_primary"], insertbackground=THEME["accent"],
                 relief="flat", font=("Consolas", 10)).grid(row=0, column=1, padx=8)

        # ─ Mode Jarak ─
        tk.Label(frm, text="Mode Input Jarak:", font=("Segoe UI", 10),
                 bg=THEME["bg_dark"], fg=THEME["text_primary"]).grid(row=1, column=0, sticky="w", pady=(8,0))
        self.mode_var = tk.StringVar(value="default")
        modes = [("Default 6 lokasi (a-f)", "default"), ("Acak (Random)", "random")]
        rf = tk.Frame(frm, bg=THEME["bg_dark"])
        rf.grid(row=1, column=1, sticky="w", padx=8, pady=(8,0))
        for text, val in modes:
            tk.Radiobutton(rf, text=text, variable=self.mode_var, value=val,
                           bg=THEME["bg_dark"], fg=THEME["text_primary"],
                           selectcolor=THEME["bg_card"], activebackground=THEME["bg_dark"],
                           font=("Segoe UI", 9)).pack(side="left", padx=4)

        # ─ Kembali ke awal ─
        self.kembali_var = tk.BooleanVar(value=True)
        tk.Checkbutton(frm, text="Mobil HIS kembali ke pool/garasi awal",
                       variable=self.kembali_var,
                       bg=THEME["bg_dark"], fg=THEME["text_primary"],
                       selectcolor=THEME["bg_card"], activebackground=THEME["bg_dark"],
                       font=("Segoe UI", 10)).grid(row=2, column=0, columnspan=2, sticky="w", pady=(8,0))

        # ─ Tombol ─
        tf = tk.Frame(self, bg=THEME["bg_dark"])
        tf.pack(fill="x", padx=14, pady=14)
        tk.Button(tf, text="✓  Mulai", command=self._ok,
                  bg=THEME["accent"], fg=THEME["white"], font=("Segoe UI", 10, "bold"),
                  relief="flat", padx=16, pady=6, cursor="hand2").pack(side="right", padx=4)
        tk.Button(tf, text="✕  Batal", command=self.destroy,
                  bg=THEME["bg_card"], fg=THEME["text_muted"], font=("Segoe UI", 10),
                  relief="flat", padx=16, pady=6, cursor="hand2").pack(side="right", padx=4)

    def _ok(self):
        raw = self.kota_var.get().strip()
        kota_list = [k.strip().lower() for k in raw.split() if k.strip()]
        if len(kota_list) < 2:
            messagebox.showerror("Error", "Minimal 2 lokasi!", parent=self)
            return
        if len(set(kota_list)) != len(kota_list):
            messagebox.showerror("Error", "Nama lokasi tidak boleh duplikat!", parent=self)
            return
        n_perm = math.factorial(len(kota_list) - 1)
        if n_perm > 40320:
            if not messagebox.askyesno("Peringatan",
               f"{len(kota_list)} lokasi → {n_perm:,} kombinasi rute. Lanjutkan?", parent=self):
                return

        # Build jarak
        mode = self.mode_var.get()
        if mode == "default" and set(kota_list) == set(DEFAULT_KOTA):
            kota_map = {DEFAULT_KOTA[i]: kota_list[i] for i in range(len(kota_list))}
            jarak = {}
            for (k1, k2), v in DEFAULT_JARAK.items():
                nk1, nk2 = kota_map.get(k1, k1), kota_map.get(k2, k2)
                if nk1 in kota_list and nk2 in kota_list:
                    jarak[(nk1, nk2)] = v
        elif mode == "default" and len(kota_list) <= 6:
            vals = list(DEFAULT_JARAK.values())
            random.shuffle(vals)
            jarak = {}
            idx = 0
            for i in range(len(kota_list)):
                for j in range(i+1, len(kota_list)):
                    jarak[(kota_list[i], kota_list[j])] = vals[idx % len(vals)]
                    idx += 1
        else:
            random.seed(42)
            jarak = {}
            for i in range(len(kota_list)):
                for j in range(i+1, len(kota_list)):
                    jarak[(kota_list[i], kota_list[j])] = random.randint(1, 10)

        self.result = {
            "kota_list": kota_list,
            "jarak": jarak,
            "kembali": self.kembali_var.get(),
        }
        self.destroy()


# ─────────────────────────────────────────────────
#  Komponen: Canvas Graf
# ─────────────────────────────────────────────────
class GraphCanvas(tk.Frame):
    NODE_R = 22

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_panel"], **kwargs)
        self.canvas = tk.Canvas(self, bg=THEME["bg_panel"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.kota_list = []
        self.jarak = {}
        self.pos = {}
        self.kembali = True
        self._edge_items = {}
        self._node_items = {}
        self._label_items = {}
        self._weight_items = {}
        self._path_items = []

    def setup(self, kota_list: list, jarak: dict, kembali: bool):
        self.kota_list = kota_list
        self.jarak = jarak
        self.kembali = kembali
        self._compute_positions()
        self._draw_graph()

    def _compute_positions(self):
        n = len(self.kota_list)
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width() or 400
        h = self.canvas.winfo_height() or 400
        cx, cy = w / 2, h / 2
        r = min(w, h) * 0.36
        self.pos = {}
        for i, kota in enumerate(self.kota_list):
            angle = 2 * math.pi * i / n - math.pi / 2
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            self.pos[kota] = (x, y)

    def _draw_graph(self):
        self.canvas.delete("all")
        self._edge_items.clear()
        self._node_items.clear()
        self._label_items.clear()
        self._weight_items.clear()
        self._path_items.clear()

        # Title
        self.canvas.create_text(
            self.canvas.winfo_width() / 2 or 200, 18,
            text="GRAF RUTE MOBIL HIS", font=("Segoe UI", 11, "bold"),
            fill=THEME["accent"], tags="title"
        )

        # Draw edges
        visited_edges = set()
        for (k1, k2), w in self.jarak.items():
            if (k2, k1) in visited_edges:
                continue
            visited_edges.add((k1, k2))
            x1, y1 = self.pos[k1]
            x2, y2 = self.pos[k2]
            line = self.canvas.create_line(
                x1, y1, x2, y2, fill=THEME["edge_default"],
                width=2, tags=f"edge_{k1}_{k2}"
            )
            mx, my = (x1+x2)/2, (y1+y2)/2
            # Small offset to avoid overlap at center
            dx, dy = y2-y1, x1-x2
            d = math.hypot(dx, dy) or 1
            ox, oy = dx/d*12, dy/d*12
            wt = self.canvas.create_text(
                mx+ox, my+oy, text=str(int(w)),
                font=("Segoe UI", 8, "bold"),
                fill=THEME["text_muted"], tags=f"weight_{k1}_{k2}"
            )
            self._edge_items[(k1, k2)] = line
            self._weight_items[(k1, k2)] = wt

        # Draw nodes
        r = self.NODE_R
        for kota in self.kota_list:
            x, y = self.pos[kota]
            oval = self.canvas.create_oval(
                x-r, y-r, x+r, y+r,
                fill=THEME["node_default"], outline=THEME["border"],
                width=2, tags=f"node_{kota}"
            )
            label = self.canvas.create_text(
                x, y, text=kota.upper(),
                font=("Segoe UI", 12, "bold"),
                fill=THEME["text_primary"], tags=f"label_{kota}"
            )
            self._node_items[kota] = oval
            self._label_items[kota] = label

    def highlight_path(self, lintasan: tuple, color_edge: str, color_node: str, width: int = 3):
        """Sorot lintasan tertentu di graf."""
        kota_path = list(lintasan)
        if self.kembali:
            kota_path.append(lintasan[0])

        ids = []
        for i in range(len(kota_path) - 1):
            a, b = kota_path[i], kota_path[i+1]
            x1, y1 = self.pos[a]
            x2, y2 = self.pos[b]
            line = self.canvas.create_line(
                x1, y1, x2, y2, fill=color_edge,
                width=width, arrow=tk.LAST,
                arrowshape=(12, 14, 5), tags="path_highlight"
            )
            ids.append(line)

        for kota in lintasan:
            self.canvas.itemconfigure(self._node_items[kota], fill=color_node, outline=color_edge)
        self._path_items.extend(ids)

    def reset_highlight(self):
        """Reset semua highlight ke default."""
        self.canvas.delete("path_highlight")
        self._path_items.clear()
        for kota in self.kota_list:
            if kota in self._node_items:
                self.canvas.itemconfigure(
                    self._node_items[kota],
                    fill=THEME["node_default"],
                    outline=THEME["border"]
                )

    def show_best_path(self, lintasan: tuple):
        """Tampilkan rute terbaik akhir."""
        self.reset_highlight()
        self.highlight_path(lintasan, THEME["edge_best"], THEME["node_best"], width=4)

    def on_resize(self, event=None):
        if self.kota_list:
            self._compute_positions()
            self._draw_graph()


# ─────────────────────────────────────────────────
#  Komponen: Tabel Permutasi
# ─────────────────────────────────────────────────
class PermutationTable(tk.Frame):
    COLS = ("No", "Rute Perjalanan", "Jarak(km)", "Rute Dipilih", "Jarak Terbaik", "Update?")

    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_panel"], **kwargs)
        self._build()

    def _build(self):
        tk.Label(self, text="📋  Tabel Kombinasi Rute Mobil HIS",
                 font=("Segoe UI", 11, "bold"),
                 bg=THEME["bg_panel"], fg=THEME["accent"]).pack(anchor="w", padx=10, pady=(8,4))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TSP.Treeview",
                        background=THEME["bg_card"],
                        foreground=THEME["text_primary"],
                        fieldbackground=THEME["bg_card"],
                        rowheight=22,
                        font=("Consolas", 9))
        style.configure("TSP.Treeview.Heading",
                        background=THEME["bg_panel"],
                        foreground=THEME["accent"],
                        font=("Segoe UI", 9, "bold"),
                        relief="flat")
        style.map("TSP.Treeview",
                  background=[("selected", THEME["node_active"])],
                  foreground=[("selected", THEME["white"])])

        frm = tk.Frame(self, bg=THEME["bg_panel"])
        frm.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tree = ttk.Treeview(frm, columns=self.COLS, show="headings",
                                 style="TSP.Treeview", selectmode="browse")

        col_widths = [40, 170, 70, 170, 80, 70]
        for col, w in zip(self.COLS, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", minwidth=40)

        vsb = ttk.Scrollbar(frm, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # Tags warna
        self.tree.tag_configure("best",    background="#0d4a1a", foreground="#7ee787")
        self.tree.tag_configure("current", background="#1a3a5c", foreground="#79c0ff")
        self.tree.tag_configure("invalid", background="#3a1010", foreground="#ff7b72")
        self.tree.tag_configure("normal",  background=THEME["bg_card"], foreground=THEME["text_primary"])

    def clear(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def add_row(self, no: int, result: dict, kembali: bool, is_current: bool = False):
        lin = format_lintasan(result["lintasan"], kembali)
        pan = f"{result['panjang']:.1f}" if result["panjang"] is not None else "N/A"

        if result["best_path"]:
            best_lin = format_lintasan(result["best_path"], kembali)
            best_pan = f"{result['best_len']:.1f}"
        else:
            best_lin, best_pan = "-", "-"

        update_str = "✓ Ya" if result["is_update"] else "Tidak"

        if result["is_update"]:
            tag = "best"
        elif not result["valid"]:
            tag = "invalid"
        elif is_current:
            tag = "current"
        else:
            tag = "normal"

        iid = self.tree.insert("", "end", iid=str(no),
                                values=(no, lin, pan, best_lin, best_pan, update_str),
                                tags=(tag,))
        self.tree.see(iid)
        return iid

    def highlight_row(self, no: int):
        try:
            self.tree.see(str(no))
            self.tree.selection_set(str(no))
        except Exception:
            pass


# ─────────────────────────────────────────────────
#  Komponen: Panel Info & Kontrol
# ─────────────────────────────────────────────────
class InfoPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_panel"], **kwargs)
        self._build()

    def _build(self):
        tk.Label(self, text="📊  Status & Informasi",
                 font=("Segoe UI", 11, "bold"),
                 bg=THEME["bg_panel"], fg=THEME["accent"]).pack(anchor="w", padx=10, pady=(8,4))

        # Cards
        cards = tk.Frame(self, bg=THEME["bg_panel"])
        cards.pack(fill="x", padx=10, pady=4)

        self.lbl_step   = self._make_card(cards, "Langkah",      "–",  THEME["accent"])
        self.lbl_cur    = self._make_card(cards, "Rute Saat Ini", "–",  THEME["accent3"])
        self.lbl_curlen = self._make_card(cards, "Jarak (km)",    "–",  THEME["text_primary"])
        self.lbl_best   = self._make_card(cards, "Rute Terbaik",  "–",  THEME["accent2"])
        self.lbl_bestl  = self._make_card(cards, "Jarak Terbaik", "–",  THEME["accent2"])

        # Progress bar
        tk.Label(self, text="Progress:", font=("Segoe UI", 9),
                 bg=THEME["bg_panel"], fg=THEME["text_muted"]).pack(anchor="w", padx=10, pady=(6,0))
        style = ttk.Style()
        style.configure("TSP.Horizontal.TProgressbar",
                        troughcolor=THEME["bg_card"],
                        background=THEME["accent"],
                        thickness=10)
        self.progress = ttk.Progressbar(self, style="TSP.Horizontal.TProgressbar",
                                        orient="horizontal", mode="determinate")
        self.progress.pack(fill="x", padx=10, pady=(2,8))

        # Status text
        self.status_var = tk.StringVar(value="Siap. Klik ▶ Mulai untuk mencari rute optimal Mobil HIS.")
        tk.Label(self, textvariable=self.status_var,
                 font=("Segoe UI", 9, "italic"),
                 bg=THEME["bg_panel"], fg=THEME["text_muted"],
                 wraplength=500).pack(anchor="w", padx=10)

    def _make_card(self, parent, label: str, value: str, color: str):
        frm = tk.Frame(parent, bg=THEME["bg_card"], padx=10, pady=6)
        frm.pack(side="left", fill="both", expand=True, padx=3)
        tk.Label(frm, text=label, font=("Segoe UI", 8),
                 bg=THEME["bg_card"], fg=THEME["text_muted"]).pack(anchor="w")
        lbl = tk.Label(frm, text=value, font=("Consolas", 10, "bold"),
                       bg=THEME["bg_card"], fg=color, wraplength=120, justify="left")
        lbl.pack(anchor="w")
        return lbl

    def update_info(self, step: int, total: int, result: dict, kembali: bool):
        self.lbl_step.config(text=f"{step} / {total}")
        self.lbl_cur.config(text=format_lintasan(result["lintasan"], kembali))
        p = result["panjang"]
        self.lbl_curlen.config(text=f"{p:.1f}" if p is not None else "N/A")
        if result["best_path"]:
            self.lbl_best.config(text=format_lintasan(result["best_path"], kembali))
            self.lbl_bestl.config(text=f"{result['best_len']:.1f}")
        self.progress["maximum"] = total
        self.progress["value"]   = step

    def set_status(self, msg: str):
        self.status_var.set(msg)


# ─────────────────────────────────────────────────
#  Komponen: Panel Matriks Jarak
# ─────────────────────────────────────────────────
class MatrixPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_panel"], **kwargs)
        tk.Label(self, text="🗺  Matriks Jarak Antar Lokasi (km)",
                 font=("Segoe UI", 11, "bold"),
                 bg=THEME["bg_panel"], fg=THEME["accent"]).pack(anchor="w", padx=10, pady=(8,4))
        self.inner = tk.Frame(self, bg=THEME["bg_panel"])
        self.inner.pack(fill="both", expand=True, padx=10, pady=(0,8))

    def setup(self, kota_list: list, jarak: dict):
        for w in self.inner.winfo_children():
            w.destroy()
        n = len(kota_list)
        cell_cfg = dict(font=("Consolas", 9), relief="flat", padx=4, pady=3, bd=0)

        # Header row
        tk.Label(self.inner, text="", bg=THEME["bg_panel"],
                 font=("Consolas", 9), width=3).grid(row=0, column=0)
        for j, k in enumerate(kota_list):
            tk.Label(self.inner, text=k.upper(),
                     bg=THEME["bg_panel"], fg=THEME["accent"],
                     font=("Consolas", 9, "bold"), width=4).grid(row=0, column=j+1)

        for i, k1 in enumerate(kota_list):
            tk.Label(self.inner, text=k1.upper(),
                     bg=THEME["bg_panel"], fg=THEME["accent"],
                     font=("Consolas", 9, "bold"), width=3).grid(row=i+1, column=0)
            for j, k2 in enumerate(kota_list):
                if i == j:
                    txt, fg = "0", THEME["text_muted"]
                else:
                    key = (k1, k2) if (k1, k2) in jarak else (k2, k1) if (k2, k1) in jarak else None
                    txt = str(int(jarak[key])) if key else "∞"
                    fg  = THEME["text_primary"] if key else THEME["accent4"]
                tk.Label(self.inner, text=txt, fg=fg, bg=THEME["bg_card"],
                         **cell_cfg, width=4,
                         highlightbackground=THEME["border"], highlightthickness=1
                         ).grid(row=i+1, column=j+1, padx=1, pady=1)


# ─────────────────────────────────────────────────
#  Komponen: Panel Hasil Akhir
# ─────────────────────────────────────────────────
class ResultPanel(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=THEME["bg_panel"], **kwargs)
        tk.Label(self, text="🏆  Rute Optimal Mobil HIS",
                 font=("Segoe UI", 11, "bold"),
                 bg=THEME["bg_panel"], fg=THEME["accent"]).pack(anchor="w", padx=10, pady=(8,4))
        self.lbl_path = tk.Label(self, text="–",
                                  font=("Consolas", 11, "bold"),
                                  bg=THEME["bg_panel"], fg=THEME["accent2"],
                                  wraplength=500, justify="left")
        self.lbl_path.pack(anchor="w", padx=10)
        self.lbl_len = tk.Label(self, text="",
                                 font=("Segoe UI", 10),
                                 bg=THEME["bg_panel"], fg=THEME["text_primary"])
        self.lbl_len.pack(anchor="w", padx=10)
        self.lbl_info = tk.Label(self, text="",
                                  font=("Segoe UI", 9, "italic"),
                                  bg=THEME["bg_panel"], fg=THEME["text_muted"])
        self.lbl_info.pack(anchor="w", padx=10, pady=(2,8))

    def set_result(self, lintasan: tuple, panjang: float, total: int, kembali: bool):
        self.lbl_path.config(text=f"Rute Terpendek:  {format_lintasan(lintasan, kembali)}")
        self.lbl_len.config(text=f"Total Jarak: {panjang:.1f} km")
        self.lbl_info.config(text=f"Ditemukan dari {total} kombinasi rute yang diuji.")

    def reset(self):
        self.lbl_path.config(text="–")
        self.lbl_len.config(text="")
        self.lbl_info.config(text="")


# ─────────────────────────────────────────────────
#  Aplikasi Utama
# ─────────────────────────────────────────────────
class TSPVisualApp(tk.Tk):
    SPEED_MAP = {"Lambat": 0.9, "Sedang": 0.3, "Cepat": 0.08, "Instan": 0.0}

    def __init__(self):
        super().__init__()
        self.title("Sistem Rute Optimal Mobil HIS — Generate and Test")
        self.configure(bg=THEME["bg_dark"])
        self.geometry("1300x780")
        self.minsize(900, 600)

        self.kota_list: List[str] = []
        self.jarak:     Dict      = {}
        self.kembali:   bool      = True
        self.results:   list      = []
        self._running   = False
        self._paused    = False
        self._thread:   Optional[threading.Thread] = None

        self._build_ui()
        self._load_default()

    # ── UI Construction ──────────────────────────
    def _build_ui(self):
        # ── Top bar ──
        topbar = tk.Frame(self, bg=THEME["bg_dark"], pady=8)
        topbar.pack(fill="x", padx=14)

        tk.Label(topbar, text="🚗  Rute Optimal Mobil HIS — Generate and Test",
                 font=("Segoe UI", 16, "bold"),
                 bg=THEME["bg_dark"], fg=THEME["accent"]).pack(side="left")

        # Controls
        ctrl = tk.Frame(topbar, bg=THEME["bg_dark"])
        ctrl.pack(side="right")

        tk.Label(ctrl, text="Kecepatan:", font=("Segoe UI", 9),
                 bg=THEME["bg_dark"], fg=THEME["text_muted"]).pack(side="left", padx=(0,4))
        self.speed_var = tk.StringVar(value="Sedang")
        speed_cb = ttk.Combobox(ctrl, textvariable=self.speed_var,
                                 values=list(self.SPEED_MAP.keys()), width=8,
                                 state="readonly", font=("Segoe UI", 9))
        speed_cb.pack(side="left", padx=4)

        btn_cfg = dict(font=("Segoe UI", 9, "bold"), relief="flat",
                       padx=12, pady=5, cursor="hand2")
        self.btn_input = tk.Button(ctrl, text="⚙  Input", command=self._do_input,
                                    bg=THEME["bg_card"], fg=THEME["text_primary"], **btn_cfg)
        self.btn_input.pack(side="left", padx=3)

        self.btn_start = tk.Button(ctrl, text="▶  Mulai", command=self._do_start,
                                    bg=THEME["accent"], fg=THEME["white"], **btn_cfg)
        self.btn_start.pack(side="left", padx=3)

        self.btn_pause = tk.Button(ctrl, text="⏸  Pause", command=self._do_pause,
                                    bg=THEME["accent3"], fg=THEME["bg_dark"], **btn_cfg,
                                    state="disabled")
        self.btn_pause.pack(side="left", padx=3)

        self.btn_reset = tk.Button(ctrl, text="↺  Reset", command=self._do_reset,
                                    bg=THEME["accent4"], fg=THEME["white"], **btn_cfg)
        self.btn_reset.pack(side="left", padx=3)

        # ── Separator ──
        tk.Frame(self, height=1, bg=THEME["border"]).pack(fill="x")

        # ── Main layout ──
        main = tk.Frame(self, bg=THEME["bg_dark"])
        main.pack(fill="both", expand=True, padx=8, pady=8)

        # Left column: Graf + Matriks + Hasil
        left = tk.Frame(main, bg=THEME["bg_dark"])
        left.pack(side="left", fill="both", expand=False)
        left.configure(width=420)

        self.graph_canvas = GraphCanvas(left)
        self.graph_canvas.pack(fill="both", expand=True, pady=(0,4))
        self.graph_canvas.configure(width=420, height=330)

        self.matrix_panel = MatrixPanel(left, height=160)
        self.matrix_panel.pack(fill="x", pady=(0,4))

        self.result_panel = ResultPanel(left)
        self.result_panel.pack(fill="x")

        # Right column: Info + Tabel
        right = tk.Frame(main, bg=THEME["bg_dark"])
        right.pack(side="right", fill="both", expand=True, padx=(8,0))

        self.info_panel = InfoPanel(right)
        self.info_panel.pack(fill="x", pady=(0,4))

        self.perm_table = PermutationTable(right)
        self.perm_table.pack(fill="both", expand=True)

    # ── Data Loading ─────────────────────────────
    def _load_default(self):
        self.kota_list = DEFAULT_KOTA[:]
        self.jarak     = dict(DEFAULT_JARAK)
        self.kembali   = True
        self._refresh_display()

    def _refresh_display(self):
        self.after(10, self._do_refresh)

    def _do_refresh(self):
        self.graph_canvas.setup(self.kota_list, self.jarak, self.kembali)
        self.matrix_panel.setup(self.kota_list, self.jarak)
        self.result_panel.reset()
        self.perm_table.clear()
        n_perm = math.factorial(len(self.kota_list) - 1)
        self.info_panel.set_status(
            f"Data siap: {len(self.kota_list)} lokasi Mobil HIS, "
            f"{len(self.jarak)} ruas jalan, {n_perm} kombinasi rute. "
            f"Klik ▶ Mulai untuk mencari rute terpendek!"
        )

    # ── Button Handlers ──────────────────────────
    def _do_input(self):
        if self._running:
            messagebox.showinfo("Info", "Hentikan terlebih dahulu sebelum mengubah input.")
            return
        dlg = InputDialog(self)
        if dlg.result:
            self.kota_list = dlg.result["kota_list"]
            self.jarak     = dlg.result["jarak"]
            self.kembali   = dlg.result["kembali"]
            self._refresh_display()

    def _do_start(self):
        if self._running:
            return
        self.perm_table.clear()
        self.result_panel.reset()
        self.graph_canvas.reset_highlight()
        self.results = generate_all(self.kota_list, self.jarak, self.kembali)
        if not self.results:
            messagebox.showerror("Error", "Tidak ada rute yang dapat dibangkitkan untuk Mobil HIS.")
            return

        self._running = True
        self._paused  = False
        self.btn_start.config(state="disabled")
        self.btn_pause.config(state="normal")
        self._thread = threading.Thread(target=self._run_animation, daemon=True)
        self._thread.start()

    def _do_pause(self):
        if not self._running:
            return
        if self._paused:
            self._paused = False
            self.btn_pause.config(text="⏸  Pause")
            self.info_panel.set_status("Dilanjutkan...")
        else:
            self._paused = True
            self.btn_pause.config(text="▶  Lanjut")
            self.info_panel.set_status("Dijeda. Klik 'Lanjut' untuk melanjutkan.")

    def _do_reset(self):
        self._running = False
        self._paused  = False
        self.btn_start.config(state="normal")
        self.btn_pause.config(state="disabled", text="⏸  Pause")
        self.perm_table.clear()
        self.result_panel.reset()
        self.graph_canvas.reset_highlight()
        self.info_panel.set_status("Reset. Klik ▶ Mulai untuk mencari rute optimal Mobil HIS.")
        self.info_panel.progress["value"] = 0

    # ── Animation Thread ─────────────────────────
    def _run_animation(self):
        total = len(self.results)
        delay = self.SPEED_MAP.get(self.speed_var.get(), 0.3)

        for i, result in enumerate(self.results):
            if not self._running:
                break

            # Wait if paused
            while self._paused and self._running:
                time.sleep(0.1)
            if not self._running:
                break

            # Update speed dynamically
            delay = self.SPEED_MAP.get(self.speed_var.get(), 0.3)

            # Schedule UI update on main thread
            self.after(0, self._update_step, i + 1, total, result)

            if delay > 0:
                time.sleep(delay)

        if self._running:
            self.after(0, self._on_done)

    def _update_step(self, step: int, total: int, result: dict):
        if not self._running:
            return

        # Update info panel
        self.info_panel.update_info(step, total, result, self.kembali)

        # Update table
        self.perm_table.add_row(step, result, self.kembali)

        # Update graph
        self.graph_canvas.reset_highlight()
        color = THEME["edge_best"] if result["is_update"] else THEME["edge_current"]
        node_c = THEME["node_best"] if result["is_update"] else THEME["node_active"]
        self.graph_canvas.highlight_path(result["lintasan"], color, node_c, width=3)

        status = ""
        if result["is_update"]:
            status = f"✓ Rute terpendek baru Mobil HIS ditemukan! Jarak: {result['panjang']:.1f} km"
        elif not result["valid"]:
            status = "✗ Rute tidak valid (tidak ada jalan langsung antar lokasi)"
        else:
            status = f"Rute diuji: {result['panjang']:.1f} km (bukan yang terpendek)"
        self.info_panel.set_status(status)

    def _on_done(self):
        self._running = False
        self.btn_start.config(state="normal")
        self.btn_pause.config(state="disabled", text="⏸  Pause")

        # Tampilkan hasil terbaik
        if self.results:
            last = self.results[-1]
            if last["best_path"]:
                self.graph_canvas.show_best_path(last["best_path"])
                self.result_panel.set_result(
                    last["best_path"], last["best_len"],
                    len(self.results), self.kembali
                )
                self.info_panel.set_status(
                    f"✅ Selesai! Rute optimal Mobil HIS: "
                    f"{format_lintasan(last['best_path'], self.kembali)} "
                    f"— Total jarak: {last['best_len']:.1f} km (paling hemat BBM!)"
                )
            else:
                self.info_panel.set_status("⚠ Tidak ditemukan rute valid untuk Mobil HIS!")


# ─────────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────────
if __name__ == "__main__":
    app = TSPVisualApp()
    app.mainloop()
