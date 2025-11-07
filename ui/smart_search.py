# ui/smart_search.py
import tkinter as tk
from tkinter import ttk
from core.database import get_conn

DEBOUNCE_MS = 180
SUGGEST_LIMIT = 12

class SmartSearch(ttk.Frame):
    """
    Autocomplete search widget.
    Usage:
      widget = SmartSearch(parent, on_select=callback_fn, company_var=self.company_var, width=36)
      widget.pack(...)
    Callback: on_select(selected_text)
    """
    def __init__(self, parent, on_select, company_var=None, width=36, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.on_select = on_select
        self.company_var = company_var
        self.width = width

        self.entry_var = tk.StringVar()
        self.entry = ttk.Entry(self, textvariable=self.entry_var, width=self.width)
        self.entry.pack(fill="x", expand=True)
        self.entry.bind("<KeyRelease>", self._on_key)
        self.entry.bind("<Down>", self._focus_list)
        self.entry.bind("<Return>", self._on_enter)
        self.entry.bind("<Escape>", lambda e: self._hide_popup())

        self._popup = None
        self._listbox = None
        self._after_id = None

        self._build_pool()

    def rebuild_pool(self):
        """Public: rebuild suggestion pool from DB (call after DB changes)."""
        self._build_pool()

    def _build_pool(self):
        """Load pool of suggestion strings from DB (company, type, color, volume, sku)."""
        pool = set()
        conn = get_conn()
        cur = conn.cursor()
        try:
            for col in ("company", "type", "color", "volume", "sku"):
                try:
                    cur.execute(f"SELECT DISTINCT {col} FROM paints WHERE {col} IS NOT NULL AND {col} != ''")
                    for r in cur.fetchall():
                        # sqlite3.Row or tuple
                        val = None
                        if isinstance(r, dict) or hasattr(r, "keys"):
                            # Row-like
                            try:
                                val = r[col]
                            except Exception:
                                # fallback tuple
                                val = list(r)[0] if r else None
                        else:
                            val = r[0] if r else None
                        if val:
                            pool.add(str(val))
                except Exception:
                    # ignore missing column / errors
                    pass
        finally:
            conn.close()

        # add some helpful tokens (local names/aliases)
        for token in ("quarter", "half", "1l", "4l", "5l", "choti", "bari"):
            pool.add(token)

        self._pool_list = sorted(pool, key=lambda s: s.lower())

    # -------- UI/logic --------
    def _on_key(self, event):
        if self._after_id:
            self.after_cancel(self._after_id)
        self._after_id = self.after(DEBOUNCE_MS, self._update_suggestions)

    def _update_suggestions(self):
        text = (self.entry_var.get() or "").strip().lower()
        if not text:
            self._hide_popup()
            return

        matches = [p for p in self._pool_list if text in p.lower()]
        # prefer company matches if company_var given
        company = None
        if self.company_var:
            try:
                company = (self.company_var.get() or "").strip().lower()
            except Exception:
                company = None
            if company:
                matches = sorted(matches, key=lambda s: (0 if company in s.lower() else 1, s.lower()))

        if not matches:
            self._hide_popup()
            return

        self._show_popup(matches[:SUGGEST_LIMIT])

    def _show_popup(self, items):
        self._hide_popup()
        x = self.entry.winfo_rootx()
        y = self.entry.winfo_rooty() + self.entry.winfo_height()
        w = self.entry.winfo_width()
        height = min(200, 22 * len(items))
        self._popup = tk.Toplevel(self)
        self._popup.wm_overrideredirect(True)
        self._popup.wm_geometry(f"{w}x{height}+{x}+{y}")
        lb = tk.Listbox(self._popup, activestyle="dotbox", exportselection=False)
        lb.pack(fill="both", expand=True)
        for it in items:
            lb.insert("end", it)
        lb.bind("<<ListboxSelect>>", lambda e: self._on_list_select(lb))
        lb.bind("<Return>", lambda e: self._on_list_select(lb))
        lb.bind("<Escape>", lambda e: self._hide_popup())
        self._listbox = lb
        lb.focus_set()

    def _hide_popup(self):
        if self._popup:
            try:
                self._popup.destroy()
            except Exception:
                pass
        self._popup = None
        self._listbox = None

    def _on_list_select(self, lb):
        sel = lb.curselection()
        if not sel:
            return
        value = lb.get(sel[0])
        self.entry_var.set(value)
        self._hide_popup()
        try:
            self.on_select(value)
        except Exception:
            pass

    def _focus_list(self, event):
        if self._listbox:
            self._listbox.focus_set()
            self._listbox.selection_set(0)
            return "break"

    def _on_enter(self, event):
        text = (self.entry_var.get() or "").strip()
        self._hide_popup()
        try:
            self.on_select(text)
        except Exception:
            pass

    # helpers
    def get(self):
        return self.entry_var.get()

    def set(self, text):
        self.entry_var.set(text)
        try:
            self.on_select(text)
        except Exception:
            pass
