"""STOCKLYTICS - Intelligent Inventory & Supply Chain Analytics System
GUI front end (CustomTkinter) connected to the C++ linked-list backend."""
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import customtkinter as ctk
import pandas as pd
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from backend_client import Backend, ensure_backend

# ------------------------------- theme -------------------------------
BG, SIDEBAR, CARD, CARD2 = "#0b1220", "#0f172a", "#162033", "#1c2940"
TEXT, MUTED, BORDER = "#e5e7eb", "#8b98ad", "#243049"
ACCENT, ACCENT_H = "#6366f1", "#4f46e5"
GREEN, RED, AMBER, CYAN = "#10b981", "#ef4444", "#f59e0b", "#22d3ee"
FONT = "Segoe UI"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def money(v):
    return f"Rs. {float(v):,.0f}"


def font(size=13, weight="normal"):
    return ctk.CTkFont(family=FONT, size=size, weight=weight)


# ------------------------------ widgets ------------------------------
class DataTable(ctk.CTkFrame):
    def __init__(self, master, columns, height=12):
        super().__init__(master, fg_color=CARD, corner_radius=12, border_width=1, border_color=BORDER)
        self.keys = [c[0] for c in columns]
        self.tree = ttk.Treeview(self, columns=self.keys, show="headings", height=height,
                                 style="Stock.Treeview", selectmode="browse")
        for key, title, width, anchor in columns:
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor, stretch=True)
        vsb = ctk.CTkScrollbar(self, orientation="vertical", command=self.tree.yview, width=12, fg_color=CARD, button_color=BORDER, button_hover_color=MUTED)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        vsb.pack(side="right", fill="y", pady=10, padx=(0, 4))
        self.tree.tag_configure("odd", background=CARD)
        self.tree.tag_configure("even", background=CARD2)
        self.tree.tag_configure("LOW", foreground=AMBER)
        self.tree.tag_configure("OUT", foreground=RED)
        self.tree.tag_configure("IN", foreground=GREEN)

    def load(self, rows, tag_col=None):
        self.tree.delete(*self.tree.get_children())
        for i, r in enumerate(rows):
            tags = ["even" if i % 2 else "odd"]
            if tag_col is not None and r[tag_col] in ("LOW", "OUT", "IN"):
                tags = [r[tag_col]]
                tags.append("even" if i % 2 else "odd")
            self.tree.insert("", "end", values=r, tags=tuple(tags))

    def selected(self):
        sel = self.tree.selection()
        return self.tree.item(sel[0])["values"] if sel else None


class KPI(ctk.CTkFrame):
    def __init__(self, master, title, color, icon):
        super().__init__(master, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER, height=88)
        self.pack_propagate(False)
        bar = ctk.CTkFrame(self, width=5, height=10, fg_color=color, corner_radius=3)
        bar.pack(side="left", fill="y", padx=(10, 0), pady=14)
        box = ctk.CTkFrame(self, fg_color="transparent")
        box.pack(side="left", fill="both", expand=True, padx=14, pady=12)
        ctk.CTkLabel(box, text=f"{icon}  {title}", font=font(12), text_color=MUTED, anchor="w").pack(fill="x")
        self.value = ctk.CTkLabel(box, text="-", font=font(21, "bold"), text_color=TEXT, anchor="w")
        self.value.pack(fill="x", pady=(4, 0))

    def set(self, text):
        self.value.configure(text=text)


class FormDialog(ctk.CTkToplevel):
    """fields: list of (key, label, readonly)"""
    def __init__(self, app, title, fields, on_submit, values=None):
        super().__init__(app)
        self.on_submit, self.fields = on_submit, fields
        self.title(title)
        self.configure(fg_color=BG)
        self.resizable(False, False)
        values = values or {}
        ctk.CTkLabel(self, text=title, font=font(20, "bold"), text_color=TEXT).pack(anchor="w", padx=28, pady=(24, 14))
        self.entries = {}
        for key, label, readonly in fields:
            ctk.CTkLabel(self, text=label, font=font(12), text_color=MUTED, anchor="w").pack(fill="x", padx=28)
            e = ctk.CTkEntry(self, width=380, height=38, font=font(13), fg_color=CARD, border_color=BORDER,
                             text_color=TEXT)
            e.pack(padx=28, pady=(2, 10))
            e.insert(0, str(values.get(key, "")))
            if readonly:
                e.configure(state="disabled", text_color=MUTED)
            self.entries[key] = e
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=28, pady=(8, 24))
        ctk.CTkButton(row, text="Save", height=38, width=170, fg_color=ACCENT, hover_color=ACCENT_H,
                      font=font(13, "bold"), command=self.submit).pack(side="left")
        ctk.CTkButton(row, text="Cancel", height=38, width=170, fg_color=CARD2, hover_color=BORDER,
                      font=font(13), command=self.destroy).pack(side="right")
        self.bind("<Return>", lambda e: self.submit())
        self.bind("<Escape>", lambda e: self.destroy())
        self.after(120, self._focus)

    def _focus(self):
        try:
            self.grab_set()
            self.lift()
            for key, _, ro in self.fields:
                if not ro:
                    self.entries[key].focus_set()
                    break
        except tk.TclError:
            pass

    def submit(self):
        data = {k: e.get().strip() for k, e in self.entries.items()}
        if self.on_submit(data):
            self.destroy()


def primary_btn(master, text, cmd, color=ACCENT, hover=ACCENT_H, width=130):
    return ctk.CTkButton(master, text=text, command=cmd, width=width, height=36, corner_radius=9,
                         fg_color=color, hover_color=hover, font=font(13, "bold"))


class Page(ctk.CTkFrame):
    title, subtitle = "", ""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=30, pady=(26, 14))
        ctk.CTkLabel(head, text=self.title, font=font(26, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(head, text=self.subtitle, font=font(13), text_color=MUTED, anchor="w").pack(fill="x")

    def refresh(self):
        pass


def chart_card(master, w, h):
    card = ctk.CTkFrame(master, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER)
    fig = Figure(figsize=(w, h), dpi=100, facecolor=CARD, layout="constrained")
    canvas = FigureCanvasTkAgg(fig, master=card)
    canvas.get_tk_widget().configure(bg=CARD, highlightthickness=0)
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
    return card, fig, canvas


def style_axes(ax, title):
    ax.set_facecolor(CARD)
    ax.set_title(title, color=TEXT, fontsize=11, fontweight="bold", loc="left", pad=10)
    ax.tick_params(colors=MUTED, labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(BORDER)
    ax.grid(axis="y", color=BORDER, linewidth=0.6, alpha=0.7)
    ax.set_axisbelow(True)


# ------------------------------ dashboard ------------------------------
class Dashboard(Page):
    title, subtitle = "Analytics Dashboard", "Live overview of inventory health, value and stock movement"

    def __init__(self, master, app):
        super().__init__(master, app)
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18)
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x", padx=12)
        specs = [("Total Products", ACCENT, "▣"), ("Units in Stock", CYAN, "▤"), ("Inventory Value", GREEN, "₨"),
                 ("Low Stock", AMBER, "▲"), ("Out of Stock", RED, "✕")]
        self.kpis = []
        for i, (t, c, ic) in enumerate(specs):
            k = KPI(row, t, c, ic)
            k.grid(row=0, column=i, sticky="nsew", padx=6, pady=4)
            row.columnconfigure(i, weight=1, uniform="k")
            self.kpis.append(k)

        charts = ctk.CTkFrame(body, fg_color="transparent")
        charts.pack(fill="x", padx=12, pady=(10, 0))
        self.c1, self.f1, self.cv1 = chart_card(charts, 3.2, 2.8)
        self.c2, self.f2, self.cv2 = chart_card(charts, 4.0, 2.8)
        self.c3, self.f3, self.cv3 = chart_card(charts, 2.4, 2.8)
        self.c1.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        self.c2.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
        self.c3.grid(row=0, column=2, sticky="nsew", padx=6, pady=6)
        charts.columnconfigure(0, weight=4, uniform="c")
        charts.columnconfigure(1, weight=5, uniform="c")
        charts.columnconfigure(2, weight=3, uniform="c")

        bottom = ctk.CTkFrame(body, fg_color="transparent")
        bottom.pack(fill="both", padx=12, pady=(6, 18))
        left = ctk.CTkFrame(bottom, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=6)
        right = ctk.CTkFrame(bottom, fg_color="transparent")
        right.grid(row=0, column=1, sticky="nsew", padx=6)
        bottom.columnconfigure(0, weight=3, uniform="b")
        bottom.columnconfigure(1, weight=2, uniform="b")
        ctk.CTkLabel(left, text="Needs attention", font=font(15, "bold"), text_color=TEXT, anchor="w").pack(fill="x", pady=(0, 6))
        self.low_table = DataTable(left, [("id", "ID", 60, "w"), ("name", "Product", 200, "w"), ("qty", "Qty", 60, "center"),
                                          ("re", "Reorder", 70, "center"), ("st", "Status", 70, "center")], height=7)
        self.low_table.pack(fill="both", expand=True)
        ctk.CTkLabel(right, text="Recent activity", font=font(15, "bold"), text_color=TEXT, anchor="w").pack(fill="x", pady=(0, 6))
        self.act = ctk.CTkTextbox(right, height=230, fg_color=CARD, border_width=1, border_color=BORDER,
                                  corner_radius=12, font=font(12), text_color=TEXT, wrap="word")
        self.act.pack(fill="both", expand=True)

    def refresh(self):
        res = self.app.call("STATS")
        if not res:
            return
        summary = next(r for r in res.rows if r[0] == "S")
        for k, v in zip(self.kpis, [summary[1], f"{int(summary[2]):,}", money(summary[3]), summary[4], summary[5]]):
            k.set(v)
        cats = pd.DataFrame([r[1:] for r in res.rows if r[0] == "C"], columns=["cat", "units", "value", "n"])
        trend = pd.DataFrame([r[1:] for r in res.rows if r[0] == "T"], columns=["date", "in", "out"])
        for c in ("units", "value", "n"):
            cats[c] = pd.to_numeric(cats[c])
        for c in ("in", "out"):
            trend[c] = pd.to_numeric(trend[c])

        # 1. value by category
        self.f1.clear(); ax = self.f1.add_subplot(111); style_axes(ax, "Inventory value by category")
        if not cats.empty:
            cats = cats.sort_values("value")
            ax.barh(cats["cat"], cats["value"] / 1000, color=ACCENT, height=0.55)
            ax.set_xlabel("Rs. thousands", color=MUTED, fontsize=8)
            ax.grid(axis="x", color=BORDER, linewidth=0.6); ax.grid(axis="y", visible=False)
        self.cv1.draw()

        # 2. movement trend
        self.f2.clear(); ax = self.f2.add_subplot(111); style_axes(ax, "Stock-in vs stock-out trend")
        if not trend.empty:
            x = [d[5:] for d in trend["date"]]
            ax.plot(x, trend["in"], color=GREEN, marker="o", linewidth=2, label="Stock in")
            ax.plot(x, trend["out"], color=RED, marker="o", linewidth=2, label="Stock out")
            ax.fill_between(x, trend["in"], alpha=0.12, color=GREEN)
            ax.fill_between(x, trend["out"], alpha=0.12, color=RED)
            ax.tick_params(axis="x", rotation=40)
            ax.legend(facecolor=CARD, edgecolor=BORDER, labelcolor=TEXT, fontsize=8, frameon=True)
        self.cv2.draw()

        # 3. stock health donut
        total, low, out = int(summary[1]), int(summary[4]), int(summary[5])
        self.f3.clear(); ax = self.f3.add_subplot(111); ax.set_facecolor(CARD)
        ax.set_title("Stock health", color=TEXT, fontsize=11, fontweight="bold", loc="left", pad=10)
        vals = [max(total - low - out, 0), low, out]
        if sum(vals) > 0:
            ax.pie(vals, colors=[GREEN, AMBER, RED], startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.38, edgecolor=CARD, linewidth=2))
            ax.text(0, 0, f"{vals[0]}/{total}\nhealthy", ha="center", va="center", color=TEXT, fontsize=10, fontweight="bold")
            ax.legend(["Healthy", "Low", "Out"], loc="lower center", ncol=3, facecolor=CARD, edgecolor=CARD,
                      labelcolor=MUTED, fontsize=8, bbox_to_anchor=(0.5, -0.12))
        self.cv3.draw()

        r = self.app.call("REORDER")
        self.low_table.load([[x[0], x[1], x[3], x[4], x[7]] for x in r.rows], tag_col=4) if r else None

        a = self.app.call("ACTIVITY")
        self.act.configure(state="normal"); self.act.delete("1.0", "end")
        if a:
            for row in a.rows:
                self.act.insert("end", f"{row[0]}\n", "t")
                self.act.insert("end", f"   {row[1]}\n")
        self.act.configure(state="disabled")


# ------------------------------ products ------------------------------
PRODUCT_FIELDS = [("id", "Product ID", False), ("name", "Product name", False), ("category", "Category", False),
                  ("qty", "Quantity", False), ("price", "Unit price (Rs.)", False), ("reorder", "Reorder level", False)]


class ProductsPage(Page):
    title, subtitle = "Products", "Manage the product catalogue  •  stored in a singly linked list"

    def __init__(self, master, app):
        super().__init__(master, app)
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 10))
        self.search = ctk.CTkEntry(bar, placeholder_text="🔍  Search by ID, name or category...", width=340, height=36,
                                   fg_color=CARD, border_color=BORDER, font=font(13))
        self.search.pack(side="left")
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        primary_btn(bar, "＋ Add Product", self.add, GREEN, "#059669", 140).pack(side="right")
        primary_btn(bar, "✎ Edit", self.edit, ACCENT, ACCENT_H, 90).pack(side="right", padx=8)
        primary_btn(bar, "🗑 Delete", self.delete, RED, "#dc2626", 100).pack(side="right")
        self.table = DataTable(self, [("id", "ID", 80, "w"), ("name", "Product", 240, "w"), ("cat", "Category", 130, "w"),
                                      ("qty", "Qty", 80, "center"), ("price", "Unit price", 110, "e"),
                                      ("re", "Reorder lvl", 90, "center"), ("val", "Value", 120, "e"),
                                      ("st", "Status", 80, "center")])
        self.table.pack(fill="both", expand=True, padx=30, pady=(0, 24))
        self.table.tree.bind("<Double-1>", lambda e: self.edit())
        self.rows = []

    def refresh(self):
        term = self.search.get().strip()
        res = self.app.call("PRODUCT_SEARCH", term)
        if not res:
            return
        self.rows = res.rows
        self.table.load([[r[0], r[1], r[2], r[3], money(r[4]), r[5], money(int(r[3]) * float(r[4])), r[6]] for r in res.rows], tag_col=7)

    def _row(self, pid):
        return next((r for r in self.rows if r[0] == pid), None)

    def add(self):
        def submit(d):
            r = self.app.call("PRODUCT_ADD", *[d[k] for k, _, _ in PRODUCT_FIELDS], success=True)
            if r:
                self.refresh()
            return bool(r)
        FormDialog(self.app, "Add Product", PRODUCT_FIELDS, submit)

    def edit(self):
        sel = self.table.selected()
        if not sel:
            return messagebox.showinfo("Edit product", "Select a product in the table first.")
        r = self._row(str(sel[0]))
        vals = dict(zip([k for k, _, _ in PRODUCT_FIELDS], r[:6]))
        fields = [(k, l, k == "id") for k, l, _ in PRODUCT_FIELDS]

        def submit(d):
            res = self.app.call("PRODUCT_UPD", *[d[k] for k, _, _ in PRODUCT_FIELDS], success=True)
            if res:
                self.refresh()
            return bool(res)
        FormDialog(self.app, "Edit Product", fields, submit, vals)

    def delete(self):
        sel = self.table.selected()
        if not sel:
            return messagebox.showinfo("Delete product", "Select a product in the table first.")
        if messagebox.askyesno("Delete product", f"Delete '{sel[1]}' ({sel[0]})? This cannot be undone."):
            if self.app.call("PRODUCT_DEL", sel[0], success=True):
                self.refresh()


# ------------------------------ suppliers ------------------------------
SUPPLIER_FIELDS = [("id", "Supplier ID", False), ("company", "Company name", False), ("phone", "Phone", False),
                   ("email", "Email", False), ("products", "Supplied products", False)]


class SuppliersPage(Page):
    title, subtitle = "Suppliers", "Supplier directory  •  stored in a circular linked list"

    def __init__(self, master, app):
        super().__init__(master, app)
        self.current = ""
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(0, 10))
        primary_btn(bar, "＋ Add Supplier", self.add, GREEN, "#059669", 150).pack(side="right")
        primary_btn(bar, "✎ Edit", self.edit, ACCENT, ACCENT_H, 90).pack(side="right", padx=8)
        primary_btn(bar, "🗑 Delete", self.delete, RED, "#dc2626", 100).pack(side="right")

        # circular spotlight card
        self.spot = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER)
        self.spot.pack(fill="x", padx=30, pady=(0, 12))
        left = ctk.CTkFrame(self.spot, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True, padx=20, pady=14)
        ctk.CTkLabel(left, text="CIRCULAR VIEW  •  last node links back to first", font=font(11), text_color=ACCENT,
                     anchor="w").pack(fill="x")
        self.s_name = ctk.CTkLabel(left, text="-", font=font(20, "bold"), text_color=TEXT, anchor="w")
        self.s_name.pack(fill="x", pady=(2, 0))
        self.s_info = ctk.CTkLabel(left, text="", font=font(12), text_color=MUTED, anchor="w", justify="left")
        self.s_info.pack(fill="x")
        primary_btn(self.spot, "Next supplier  ▶", self.next, ACCENT, ACCENT_H, 160).pack(side="right", padx=20)

        self.table = DataTable(self, [("id", "ID", 80, "w"), ("co", "Company", 220, "w"), ("ph", "Phone", 150, "w"),
                                      ("em", "Email", 220, "w"), ("pr", "Supplied products", 300, "w")])
        self.table.pack(fill="both", expand=True, padx=30, pady=(0, 24))
        self.table.tree.bind("<Double-1>", lambda e: self.edit())
        self.rows = []

    def refresh(self):
        res = self.app.call("SUPPLIER_LIST")
        if not res:
            return
        self.rows = res.rows
        self.table.load(res.rows)
        if self.rows:
            cur = next((r for r in self.rows if r[0] == self.current), self.rows[0])
            self.show(cur)
        else:
            self.current = ""
            self.s_name.configure(text="No suppliers yet")
            self.s_info.configure(text="Add your first supplier using the button above.")

    def show(self, r):
        self.current = r[0]
        self.s_name.configure(text=f"{r[1]}   ({r[0]})")
        self.s_info.configure(text=f"☎ {r[2]}     ✉ {r[3]}\nSupplies: {r[4]}")

    def next(self):
        res = self.app.call("SUPPLIER_NEXT", self.current)
        if res and res.rows:
            self.show(res.rows[0])

    def add(self):
        def submit(d):
            r = self.app.call("SUPPLIER_ADD", *[d[k] for k, _, _ in SUPPLIER_FIELDS], success=True)
            if r:
                self.refresh()
            return bool(r)
        FormDialog(self.app, "Add Supplier", SUPPLIER_FIELDS, submit)

    def edit(self):
        sel = self.table.selected()
        if not sel:
            return messagebox.showinfo("Edit supplier", "Select a supplier in the table first.")
        r = next(x for x in self.rows if x[0] == str(sel[0]))
        vals = dict(zip([k for k, _, _ in SUPPLIER_FIELDS], r))
        fields = [(k, l, k == "id") for k, l, _ in SUPPLIER_FIELDS]

        def submit(d):
            res = self.app.call("SUPPLIER_UPD", *[d[k] for k, _, _ in SUPPLIER_FIELDS], success=True)
            if res:
                self.refresh()
            return bool(res)
        FormDialog(self.app, "Edit Supplier", fields, submit, vals)

    def delete(self):
        sel = self.table.selected()
        if not sel:
            return messagebox.showinfo("Delete supplier", "Select a supplier in the table first.")
        if messagebox.askyesno("Delete supplier", f"Delete '{sel[1]}' ({sel[0]})?"):
            if self.app.call("SUPPLIER_DEL", sel[0], success=True):
                self.refresh()


# ------------------------------ stock movement ------------------------------
class StockPage(Page):
    title, subtitle = "Stock Movement", "Record stock-in / stock-out  •  history kept in a doubly linked list"

    def __init__(self, master, app):
        super().__init__(master, app)
        form = ctk.CTkFrame(self, fg_color=CARD, corner_radius=14, border_width=1, border_color=BORDER)
        form.pack(fill="x", padx=30, pady=(0, 12))
        inner = ctk.CTkFrame(form, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=16)
        self.prod_map = {}
        col = ctk.CTkFrame(inner, fg_color="transparent"); col.pack(side="left")
        ctk.CTkLabel(col, text="Product", font=font(12), text_color=MUTED, anchor="w").pack(fill="x")
        self.combo = ctk.CTkComboBox(col, width=300, height=36, values=[""], command=lambda v: self.update_balance(),
                                     fg_color=CARD2, border_color=BORDER, button_color=ACCENT, font=font(13))
        self.combo.pack()
        col = ctk.CTkFrame(inner, fg_color="transparent"); col.pack(side="left", padx=12)
        ctk.CTkLabel(col, text="Quantity", font=font(12), text_color=MUTED, anchor="w").pack(fill="x")
        self.qty = ctk.CTkEntry(col, width=100, height=36, fg_color=CARD2, border_color=BORDER, font=font(13))
        self.qty.pack()
        col = ctk.CTkFrame(inner, fg_color="transparent"); col.pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(col, text="Note / reference", font=font(12), text_color=MUTED, anchor="w").pack(fill="x")
        self.note = ctk.CTkEntry(col, height=36, fg_color=CARD2, border_color=BORDER, font=font(13))
        self.note.pack(fill="x")
        btns = ctk.CTkFrame(inner, fg_color="transparent"); btns.pack(side="right", padx=(12, 0))
        ctk.CTkLabel(btns, text=" ", font=font(12)).pack()
        row = ctk.CTkFrame(btns, fg_color="transparent"); row.pack()
        primary_btn(row, "▲ Stock In", lambda: self.move("STOCK_IN"), GREEN, "#059669", 110).pack(side="left", padx=(0, 8))
        primary_btn(row, "▼ Stock Out", lambda: self.move("STOCK_OUT"), RED, "#dc2626", 110).pack(side="left")
        self.balance = ctk.CTkLabel(form, text="", font=font(12), text_color=CYAN, anchor="w")
        self.balance.pack(fill="x", padx=20, pady=(0, 12))

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=30, pady=(0, 6))
        ctk.CTkLabel(top, text="Transaction history", font=font(15, "bold"), text_color=TEXT).pack(side="left")
        self.order = ctk.CTkSegmentedButton(top, values=["Newest → Oldest (backward)", "Oldest → Newest (forward)"],
                                            command=lambda v: self.refresh(), selected_color=ACCENT,
                                            selected_hover_color=ACCENT_H, fg_color=CARD2, unselected_color=CARD2, unselected_hover_color=BORDER, font=font(12))
        self.order.set("Newest → Oldest (backward)")
        self.order.pack(side="right")
        self.table = DataTable(self, [("id", "Txn", 70, "w"), ("dt", "Date / time", 130, "w"), ("pid", "Product ID", 80, "w"),
                                      ("pn", "Product", 210, "w"), ("ty", "Type", 60, "center"), ("q", "Qty", 60, "center"),
                                      ("b", "Balance", 70, "center"), ("n", "Note", 240, "w")], height=10)
        self.table.pack(fill="both", expand=True, padx=30, pady=(0, 24))

    def refresh(self):
        p = self.app.call("PRODUCT_LIST")
        if p:
            self.prod_map = {f"{r[0]} — {r[1]}": r for r in p.rows}
            vals = list(self.prod_map) or [""]
            cur = self.combo.get()
            self.combo.configure(values=vals)
            self.combo.set(cur if cur in self.prod_map else vals[0])
            self.update_balance()
        cmd = "TX_LIST_REV" if self.order.get().startswith("Newest") else "TX_LIST"
        r = self.app.call(cmd)
        if r:
            self.table.load(r.rows, tag_col=4)

    def update_balance(self):
        r = self.prod_map.get(self.combo.get())
        self.balance.configure(text=f"Current stock: {r[3]} units   •   Reorder level: {r[5]}   •   Status: {r[6]}" if r else "")

    def move(self, cmd):
        r = self.prod_map.get(self.combo.get())
        if not r:
            return messagebox.showinfo("Stock movement", "Add a product first.")
        if self.app.call(cmd, r[0], self.qty.get().strip(), self.note.get().strip(), success=True):
            self.qty.delete(0, "end"); self.note.delete(0, "end")
            self.refresh()


# ------------------------------ reorder ------------------------------
class ReorderPage(Page):
    title, subtitle = "Reorder Management", "Products at or below their reorder level, with suggested purchase quantities"

    def __init__(self, master, app):
        super().__init__(master, app)
        self.summary = ctk.CTkLabel(self, text="", font=font(14), text_color=AMBER, anchor="w")
        self.summary.pack(fill="x", padx=30, pady=(0, 10))
        self.table = DataTable(self, [("id", "ID", 80, "w"), ("n", "Product", 240, "w"), ("c", "Category", 120, "w"),
                                      ("q", "In stock", 80, "center"), ("r", "Reorder lvl", 90, "center"),
                                      ("s", "Suggested qty", 110, "center"), ("e", "Est. cost", 120, "e"),
                                      ("st", "Status", 80, "center")])
        self.table.pack(fill="both", expand=True, padx=30, pady=(0, 24))

    def refresh(self):
        r = self.app.call("REORDER")
        if not r:
            return
        total = sum(float(x[6]) for x in r.rows)
        self.summary.configure(text=f"⚠  {len(r.rows)} product(s) need replenishing   •   estimated cost {money(total)}"
                               if r.rows else "✓  All products are above their reorder levels.")
        self.table.load([[x[0], x[1], x[2], x[3], x[4], x[5], money(x[6]), x[7]] for x in r.rows], tag_col=7)


# ------------------------------ reports ------------------------------
class ReportsPage(Page):
    title, subtitle = "Reports", "Summaries of products, suppliers and transactions  •  export to CSV"

    def __init__(self, master, app):
        super().__init__(master, app)
        self.tabs = ctk.CTkTabview(self, fg_color=CARD, segmented_button_selected_color=ACCENT,
                                   segmented_button_selected_hover_color=ACCENT_H, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=30, pady=(0, 24))
        self.defs = {
            "Products": ("PRODUCT_LIST", ["ID", "Product", "Category", "Qty", "Unit price", "Reorder level", "Status"]),
            "Suppliers": ("SUPPLIER_LIST", ["ID", "Company", "Phone", "Email", "Supplied products"]),
            "Transactions": ("TX_LIST", ["Txn", "Date", "Product ID", "Product", "Type", "Qty", "Balance", "Note"]),
        }
        self.tables, self.labels, self.data = {}, {}, {}
        for name, (_, heads) in self.defs.items():
            tab = self.tabs.add(name)
            top = ctk.CTkFrame(tab, fg_color="transparent"); top.pack(fill="x", pady=(2, 8))
            lab = ctk.CTkLabel(top, text="", font=font(13), text_color=MUTED, anchor="w"); lab.pack(side="left")
            primary_btn(top, "⭳ Export CSV", lambda n=name: self.export(n), CYAN, "#06b6d4", 130).pack(side="right")
            cols = [(f"c{i}", h, 120 if i else 80, "w") for i, h in enumerate(heads)]
            t = DataTable(tab, cols, height=14); t.pack(fill="both", expand=True)
            self.tables[name], self.labels[name] = t, lab

    def refresh(self):
        for name, (cmd, heads) in self.defs.items():
            r = self.app.call(cmd)
            if not r:
                continue
            self.data[name] = r.rows
            tag = len(heads) - 1 if name == "Products" else (4 if name == "Transactions" else None)
            self.tables[name].load(r.rows, tag_col=tag)
            extra = ""
            if name == "Products":
                extra = f"   •   total value {money(sum(int(x[3]) * float(x[4]) for x in r.rows))}"
            elif name == "Transactions":
                ins = sum(int(x[5]) for x in r.rows if x[4] == "IN"); outs = sum(int(x[5]) for x in r.rows if x[4] == "OUT")
                extra = f"   •   {ins:,} units in / {outs:,} units out"
            self.labels[name].configure(text=f"{len(r.rows)} record(s){extra}")

    def export(self, name):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"stocklytics_{name.lower()}.csv",
                                            filetypes=[("CSV file", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(self.defs[name][1]); w.writerows(self.data.get(name, []))
        self.app.status(f"Exported {name} report to {path}")


# ------------------------------ main window ------------------------------
class App(ctk.CTk):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend
        self.title("STOCKLYTICS — Inventory & Supply Chain Analytics")
        self.geometry("1360x820")
        self.minsize(1180, 700)
        self.configure(fg_color=BG)
        self._style_ttk()

        side = ctk.CTkFrame(self, width=232, fg_color=SIDEBAR, corner_radius=0)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        logo = ctk.CTkFrame(side, fg_color="transparent"); logo.pack(fill="x", padx=22, pady=(28, 4))
        ctk.CTkLabel(logo, text="◆ STOCKLYTICS", font=font(21, "bold"), text_color=TEXT, anchor="w").pack(fill="x")
        ctk.CTkLabel(logo, text="Inventory & Supply Chain Analytics", font=font(10), text_color=MUTED, anchor="w").pack(fill="x")
        ctk.CTkFrame(side, height=1, fg_color=BORDER).pack(fill="x", padx=20, pady=18)

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(side="right", fill="both", expand=True)
        self.statusbar = ctk.CTkLabel(self.content, text="Ready", font=font(12), text_color=MUTED, anchor="w", height=30)
        self.statusbar.pack(side="bottom", fill="x", padx=30)

        self.pages = {
            "Dashboard": ("▦", Dashboard(self.content, self)),
            "Products": ("▣", ProductsPage(self.content, self)),
            "Suppliers": ("⛟", SuppliersPage(self.content, self)),
            "Stock Movement": ("⇅", StockPage(self.content, self)),
            "Reorder": ("⚠", ReorderPage(self.content, self)),
            "Reports": ("▤", ReportsPage(self.content, self)),
        }
        self.nav = {}
        for name, (icon, _) in self.pages.items():
            b = ctk.CTkButton(side, text=f"  {icon}   {name}", anchor="w", height=42, corner_radius=10, font=font(14),
                              fg_color="transparent", hover_color=CARD2, text_color=MUTED,
                              command=lambda n=name: self.show(n))
            b.pack(fill="x", padx=14, pady=2)
            self.nav[name] = b
        ctk.CTkLabel(side, text="C++ linked-list engine\nPython • CustomTkinter", font=font(10), text_color=MUTED,
                     justify="left", anchor="w").pack(side="bottom", fill="x", padx=22, pady=20)
        self.current = None
        self.show("Dashboard")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _style_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Stock.Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT, rowheight=34,
                    borderwidth=0, font=(FONT, 11))
        s.configure("Stock.Treeview.Heading", background=SIDEBAR, foreground=MUTED, font=(FONT, 10, "bold"),
                    relief="flat", padding=(8, 8))
        s.map("Stock.Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
        s.map("Stock.Treeview.Heading", background=[("active", CARD2)])
        s.layout("Stock.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    def show(self, name):
        if self.current:
            self.pages[self.current][1].pack_forget()
            self.nav[self.current].configure(fg_color="transparent", text_color=MUTED)
        self.current = name
        self.nav[name].configure(fg_color=ACCENT, text_color="#ffffff", hover_color=ACCENT_H)
        page = self.pages[name][1]
        page.pack(fill="both", expand=True)
        page.refresh()

    def call(self, cmd, *args, success=False):
        res = self.backend.call(cmd, *args)
        if not res.ok:
            messagebox.showerror("STOCKLYTICS", res.msg)
            return None
        if success and res.msg:
            self.status("✓ " + res.msg)
        return res

    def status(self, text):
        self.statusbar.configure(text=text, text_color=GREEN)
        self.after(5000, lambda: self.statusbar.configure(text="Ready", text_color=MUTED))

    def on_close(self):
        self.backend.close()
        self.destroy()


def main():
    ok, msg = ensure_backend()
    if not ok:
        root = tk.Tk(); root.withdraw()
        messagebox.showerror("STOCKLYTICS — backend build failed", msg)
        return
    app = App(Backend())
    app.mainloop()


if __name__ == "__main__":
    main()
