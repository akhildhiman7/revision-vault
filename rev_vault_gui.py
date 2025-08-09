
#!/usr/bin/env python3
import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime
import random
import csv
import webbrowser

DB_PATH = os.path.join(os.path.dirname(__file__), "rev_vault.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS problems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    link TEXT NOT NULL UNIQUE,
    title TEXT,
    platform TEXT,
    ds TEXT,
    algo TEXT,
    difficulty TEXT,
    tags TEXT,
    notes TEXT,
    times_seen INTEGER DEFAULT 0,
    last_seen TEXT,
    date_added TEXT
);
CREATE INDEX IF NOT EXISTS idx_ds_algo ON problems(ds, algo);
CREATE INDEX IF NOT EXISTS idx_platform ON problems(platform);
"""

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as con:
        con.executescript(SCHEMA)

def infer_platform(link: str) -> str:
    l = (link or "").lower()
    if "leetcode" in l: return "LeetCode"
    if "codeforces" in l: return "Codeforces"
    if "atcoder" in l: return "AtCoder"
    if "geeksforgeeks" in l: return "GeeksForGeeks"
    if "hackerrank" in l: return "HackerRank"
    if "interviewbit" in l: return "InterviewBit"
    return "Other"

class VaultGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Problem Revision Vault")
        self.geometry("1100x700")
        self.minsize(1000, 650)

        # Top frame for inputs
        self.input_frame = ttk.LabelFrame(self, text="Add / Update Problem")
        self.input_frame.pack(fill="x", padx=10, pady=10)

        # Input fields
        self.var_id = tk.StringVar()  # hidden / display only
        self.var_link = tk.StringVar()
        self.var_title = tk.StringVar()
        self.var_platform = tk.StringVar()
        self.var_ds = tk.StringVar()
        self.var_algo = tk.StringVar()
        self.var_difficulty = tk.StringVar()
        self.var_tags = tk.StringVar()
        self.txt_notes = tk.Text(self.input_frame, height=3)

        # Layout inputs
        r = 0
        ttk.Label(self.input_frame, text="Link*").grid(row=r, column=0, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_link, width=60).grid(row=r, column=1, columnspan=5, sticky="we", padx=5, pady=4)
        ttk.Label(self.input_frame, text="Platform").grid(row=r, column=6, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_platform, width=16).grid(row=r, column=7, sticky="w", padx=5, pady=4)

        r += 1
        ttk.Label(self.input_frame, text="Title").grid(row=r, column=0, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_title, width=40).grid(row=r, column=1, columnspan=3, sticky="we", padx=5, pady=4)
        ttk.Label(self.input_frame, text="DS").grid(row=r, column=4, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_ds, width=18).grid(row=r, column=5, sticky="w", padx=5, pady=4)
        ttk.Label(self.input_frame, text="Algo").grid(row=r, column=6, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_algo, width=18).grid(row=r, column=7, sticky="w", padx=5, pady=4)

        r += 1
        ttk.Label(self.input_frame, text="Difficulty").grid(row=r, column=0, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_difficulty, width=18).grid(row=r, column=1, sticky="w", padx=5, pady=4)
        ttk.Label(self.input_frame, text="Tags (comma)").grid(row=r, column=2, sticky="e", padx=5, pady=4)
        ttk.Entry(self.input_frame, textvariable=self.var_tags, width=32).grid(row=r, column=3, columnspan=2, sticky="we", padx=5, pady=4)
        ttk.Label(self.input_frame, text="Notes").grid(row=r, column=5, sticky="e", padx=5, pady=4)
        self.txt_notes.grid(row=r, column=6, columnspan=2, sticky="we", padx=5, pady=4)

        # Buttons row
        r += 1
        ttk.Button(self.input_frame, text="Add", command=self.add_problem).grid(row=r, column=0, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Update Selected", command=self.update_selected).grid(row=r, column=1, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Clear", command=self.clear_inputs).grid(row=r, column=2, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Delete Selected", command=self.delete_selected).grid(row=r, column=3, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Export CSV", command=self.export_csv).grid(row=r, column=4, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Open Link", command=self.open_selected_link).grid(row=r, column=5, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Quiz / Revise", command=self.quiz_dialog).grid(row=r, column=6, padx=5, pady=5, sticky="we")
        ttk.Button(self.input_frame, text="Refresh", command=self.refresh_table).grid(row=r, column=7, padx=5, pady=5, sticky="we")

        for i in range(8):
            self.input_frame.grid_columnconfigure(i, weight=1)

        # Filter frame
        self.filter_frame = ttk.LabelFrame(self, text="Filters")
        self.filter_frame.pack(fill="x", padx=10, pady=5)
        self.f_ds = tk.StringVar()
        self.f_algo = tk.StringVar()
        self.f_platform = tk.StringVar()
        self.f_tag = tk.StringVar()
        self.f_search = tk.StringVar()

        ttk.Label(self.filter_frame, text="DS").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        ttk.Entry(self.filter_frame, textvariable=self.f_ds, width=18).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Label(self.filter_frame, text="Algo").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        ttk.Entry(self.filter_frame, textvariable=self.f_algo, width=18).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        ttk.Label(self.filter_frame, text="Platform").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        ttk.Entry(self.filter_frame, textvariable=self.f_platform, width=18).grid(row=0, column=5, padx=5, pady=5, sticky="w")
        ttk.Label(self.filter_frame, text="Tag").grid(row=0, column=6, padx=5, pady=5, sticky="e")
        ttk.Entry(self.filter_frame, textvariable=self.f_tag, width=18).grid(row=0, column=7, padx=5, pady=5, sticky="w")
        ttk.Label(self.filter_frame, text="Search").grid(row=0, column=8, padx=5, pady=5, sticky="e")
        ttk.Entry(self.filter_frame, textvariable=self.f_search, width=24).grid(row=0, column=9, padx=5, pady=5, sticky="w")
        ttk.Button(self.filter_frame, text="Apply Filters", command=self.refresh_table).grid(row=0, column=10, padx=5, pady=5)
        ttk.Button(self.filter_frame, text="Clear Filters", command=self.clear_filters).grid(row=0, column=11, padx=5, pady=5)

        for i in range(12):
            self.filter_frame.grid_columnconfigure(i, weight=0)
        self.filter_frame.grid_columnconfigure(9, weight=1)

        # Table frame
        self.table = ttk.Treeview(self, columns=("id","platform","difficulty","ds","algo","title","link","tags","times_seen","last_seen"), show="headings")
        headings = [
            ("id","ID"),("platform","Platform"),("difficulty","Diff"),
            ("ds","DS"),("algo","Algo"),("title","Title"),("link","Link"),
            ("tags","Tags"),("times_seen","Seen"),("last_seen","Last Seen")
        ]
        for key, text in headings:
            self.table.heading(key, text=text, command=lambda c=key: self.sort_by(c, False))
            self.table.column(key, width=100 if key!="link" and key!="title" else 240, anchor="w")
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        self.table.bind("<<TreeviewSelect>>", self.on_select_row)
        self.table.bind("<Double-1>", lambda e: self.open_selected_link())

        # Status bar
        self.status = tk.StringVar(value="Ready.")
        status_bar = ttk.Label(self, textvariable=self.status, anchor="w", relief="sunken")
        status_bar.pack(fill="x", side="bottom")

        init_db()
        self.refresh_table()

    def query_rows(self):
        clauses = []
        params = []
        if self.f_ds.get().strip():
            clauses.append("ds = ?"); params.append(self.f_ds.get().strip())
        if self.f_algo.get().strip():
            clauses.append("algo = ?"); params.append(self.f_algo.get().strip())
        if self.f_platform.get().strip():
            clauses.append("platform = ?"); params.append(self.f_platform.get().strip())
        if self.f_tag.get().strip():
            clauses.append("(',' || tags || ',') LIKE ?"); params.append(f"%,{self.f_tag.get().strip()},%")
        if self.f_search.get().strip():
            s = f"%{self.f_search.get().strip()}%"
            clauses.append("(title LIKE ? OR notes LIKE ?)"); params.extend([s, s])
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        query = f"""SELECT id, platform, difficulty, ds, algo, title, link, tags, times_seen, last_seen
                    FROM problems {where} ORDER BY id DESC"""
        with connect() as con:
            rows = con.execute(query, params).fetchall()
        return rows

    def refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)
        rows = self.query_rows()
        for r in rows:
            self.table.insert("", "end", values=r)
        self.status.set(f"{len(rows)} problems loaded.")

    def clear_filters(self):
        self.f_ds.set(""); self.f_algo.set(""); self.f_platform.set(""); self.f_tag.set(""); self.f_search.set("")
        self.refresh_table()

    def add_problem(self):
        link = self.var_link.get().strip()
        if not link:
            messagebox.showerror("Error", "Link is required."); return
        platform = (self.var_platform.get().strip() or infer_platform(link))
        now = datetime.utcnow().isoformat(timespec="seconds")
        with connect() as con:
            try:
                con.execute("""INSERT INTO problems(link, title, platform, ds, algo, difficulty, tags, notes, date_added)
                               VALUES(?,?,?,?,?,?,?,?,?)""",
                            (link, self.var_title.get().strip() or None, platform,
                             self.var_ds.get().strip() or None, self.var_algo.get().strip() or None,
                             self.var_difficulty.get().strip() or None, self.var_tags.get().strip() or None,
                             self.txt_notes.get("1.0","end").strip() or None, now))
                con.commit()
                self.status.set("Problem added.")
                self.refresh_table()
                self.clear_inputs(keep_filters=True)
            except sqlite3.IntegrityError as e:
                messagebox.showerror("Add failed", f"{e}\nThis link may already exist.")

    def on_select_row(self, event=None):
        sel = self.table.selection()
        if not sel: return
        vals = self.table.item(sel[0], "values")
        # Fill inputs for update
        self.var_id.set(vals[0])
        self.var_platform.set(vals[1] or "")
        self.var_difficulty.set(vals[2] or "")
        self.var_ds.set(vals[3] or "")
        self.var_algo.set(vals[4] or "")
        self.var_title.set(vals[5] or "")
        self.var_link.set(vals[6] or "")
        self.var_tags.set(vals[7] or "")
        # For notes, fetch full row
        with connect() as con:
            row = con.execute("SELECT notes FROM problems WHERE id = ?", (vals[0],)).fetchone()
            notes = row[0] if row else ""
        self.txt_notes.delete("1.0","end")
        self.txt_notes.insert("1.0", notes or "")

    def update_selected(self):
        sid = self.var_id.get().strip()
        if not sid:
            messagebox.showinfo("No selection", "Select a row to update from the table.")
            return
        fields = {
            "link": self.var_link.get().strip() or None,
            "title": self.var_title.get().strip() or None,
            "platform": self.var_platform.get().strip() or None,
            "ds": self.var_ds.get().strip() or None,
            "algo": self.var_algo.get().strip() or None,
            "difficulty": self.var_difficulty.get().strip() or None,
            "tags": self.var_tags.get().strip() or None,
            "notes": self.txt_notes.get("1.0","end").strip() or None,
        }
        sets = ", ".join([f"{k} = ?" for k, v in fields.items()])
        params = list(fields.values()) + [sid]
        with connect() as con:
            try:
                cur = con.execute(f"UPDATE problems SET {sets} WHERE id = ?", params)
                con.commit()
                if cur.rowcount == 0:
                    messagebox.showwarning("Update", "No such id.")
                else:
                    self.status.set(f"Updated #{sid}")
                    self.refresh_table()
            except sqlite3.IntegrityError as e:
                messagebox.showerror("Update failed", str(e))

    def delete_selected(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showinfo("No selection", "Select a row to delete.")
            return
        vals = self.table.item(sel[0], "values")
        pid = vals[0]
        if not messagebox.askyesno("Confirm delete", f"Delete problem #{pid}?"):
            return
        with connect() as con:
            con.execute("DELETE FROM problems WHERE id = ?", (pid,))
            con.commit()
        self.refresh_table()
        self.status.set(f"Deleted #{pid}")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV","*.csv")], initialfile="rev_vault_export.csv")
        if not path: return
        with connect() as con, open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["id","link","title","platform","ds","algo","difficulty","tags","notes","times_seen","last_seen","date_added"])
            for row in con.execute("SELECT id, link, title, platform, ds, algo, difficulty, tags, notes, times_seen, last_seen, date_added FROM problems ORDER BY id ASC"):
                writer.writerow(row)
        messagebox.showinfo("Export", f"Exported to {path}")

    def open_selected_link(self):
        sel = self.table.selection()
        if not sel:
            messagebox.showinfo("No selection", "Select a row to open link.")
            return
        link = self.table.item(sel[0], "values")[6]
        if link:
            webbrowser.open(link)

    def quiz_dialog(self):
        # Ask for N and optional filters (use current filter widgets)
        n = simpledialog.askinteger("Quiz", "How many problems?", initialvalue=5, minvalue=1, maxvalue=100)
        if not n: return
        rows = self.query_rows()
        if not rows:
            messagebox.showinfo("Quiz", "No problems match current filters."); return
        n = min(n, len(rows))
        picks = random.sample(rows, n)

        # Show a simple dialog with the picks
        top = tk.Toplevel(self); top.title("Revision Set")
        text = tk.Text(top, wrap="word", height=20, width=100)
        text.pack(fill="both", expand=True)
        for v in picks:
            id_, platform, diff, ds, algo, title, link, tags, times_seen, last_seen = v
            text.insert("end", f"[{id_:4}] {platform} | {diff or '-'} | {ds or '-'} / {algo or '-'} | {title or '(no title)'}\n")
            text.insert("end", f"       {link}\n")
            if tags: text.insert("end", f"       tags: {tags}\n")
            if times_seen or last_seen:
                text.insert("end", f"       seen: {times_seen}x, last: {last_seen}\n")
            text.insert("end", "-"*100 + "\n")

        def mark_seen_and_close():
            now = datetime.utcnow().isoformat(timespec="seconds")
            with connect() as con:
                for v in picks:
                    pid = v[0]
                    con.execute("UPDATE problems SET times_seen = times_seen + 1, last_seen = ? WHERE id = ?", (now, pid))
                con.commit()
            self.refresh_table()
            top.destroy()

        btn_frame = ttk.Frame(top); btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="Mark Seen", command=mark_seen_and_close).pack(side="left", padx=5, pady=5)
        ttk.Button(btn_frame, text="Close", command=top.destroy).pack(side="right", padx=5, pady=5)

    def clear_inputs(self, keep_filters=False):
        self.var_id.set("")
        self.var_link.set("")
        self.var_title.set("")
        self.var_platform.set("")
        self.var_ds.set("")
        self.var_algo.set("")
        self.var_difficulty.set("")
        self.var_tags.set("")
        self.txt_notes.delete("1.0","end")

    def sort_by(self, col, descending):
        # Fetch data to sort
        data = [(self.table.set(k, col), k) for k in self.table.get_children('')]
        # Try numeric sort if possible
        def convert(val):
            try:
                return int(val)
            except:
                return val.lower() if isinstance(val, str) else val
        data.sort(key=lambda t: convert(t[0]), reverse=descending)
        for index, (val, k) in enumerate(data):
            self.table.move(k, '', index)
        # Toggle sort next time
        self.table.heading(col, command=lambda: self.sort_by(col, not descending))

if __name__ == "__main__":
    VaultGUI().mainloop()
