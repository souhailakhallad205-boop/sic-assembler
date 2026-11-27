"""Main window: editor, preset loader, 6 output tabs, error banner, file export."""
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from assembler.driver import (assemble, format_symtab, format_listing, format_object,
                              format_hte, format_errors, format_warnings, write_outputs)
from gui.visualizers import LocctrVisualizer, HteVisualizer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES_DIR = os.path.join(ROOT, "tests", "cases")
NAVY = "#1B365D"


class SicAssemblerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SIC Assembler Studio - ECE3502 Systems Programming")
        self.geometry("1240x780")
        self.result = None
        self.source_name = "program"
        self._build_ui()

    # ------------------------------------------------------------------ layout
    def _build_ui(self):
        top = tk.Frame(self, bg=NAVY, padx=14, pady=10)
        top.pack(fill="x")
        tk.Label(top, text="SIC Assembler Studio (two-pass standard SIC)", fg="white", bg=NAVY,
                 font=("Segoe UI", 13, "bold")).pack(side="left")
        tk.Button(top, text="Export files...", command=self.export, padx=10).pack(side="right", padx=4)
        tk.Button(top, text="Assemble (Pass 1 + Pass 2)", command=self.assemble, bg="#16A34A",
                  fg="white", font=("Segoe UI", 9, "bold"), padx=12).pack(side="right", padx=4)
        tk.Button(top, text="Load file...", command=self.load_file, padx=10).pack(side="right", padx=4)

        self.presets = self._list_presets()
        self.preset_var = tk.StringVar(value="Test presets...")
        box = ttk.Combobox(top, textvariable=self.preset_var, values=self.presets,
                           state="readonly", width=32)
        box.pack(side="right", padx=8)
        box.bind("<<ComboboxSelected>>", self.load_preset)

        self.banner = tk.Label(self, text="", bg="#FEE2E2", fg="#991B1B", anchor="w", justify="left",
                               font=("Consolas", 10, "bold"), padx=12, pady=6)   # shown only on errors

        paned = tk.PanedWindow(self, orient="horizontal", sashwidth=6)
        paned.pack(fill="both", expand=True, padx=10, pady=10)

        left = tk.Frame(paned)
        tk.Label(left, text="SIC assembly source", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.editor = tk.Text(left, font=("Consolas", 11), width=46, undo=True, wrap="none")
        self.editor.pack(fill="both", expand=True, pady=(4, 0))
        paned.add(left)

        self.tabs = ttk.Notebook(paned)
        self.sym_txt, self.lst_txt, self.obj_txt, self.hte_txt = (
            self._text_tab("1. SYMTAB"), self._text_tab("2. Assembly listing"),
            self._text_tab("3. Object code"), self._text_tab("4. HTE program"))
        self.loc_vis = LocctrVisualizer(self.tabs)
        self.hte_vis = HteVisualizer(self.tabs)
        self.tabs.add(self.loc_vis, text="5. LOCCTR map")
        self.tabs.add(self.hte_vis, text="6. HTE records")
        paned.add(self.tabs)

    def _text_tab(self, title):
        frame = tk.Frame(self.tabs)
        txt = tk.Text(frame, font=("Consolas", 10), wrap="none", state="disabled")
        sb = ttk.Scrollbar(frame, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        txt.pack(fill="both", expand=True)
        self.tabs.add(frame, text=title)
        return txt

    @staticmethod
    def _set(widget, text):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", text)
        widget.configure(state="disabled")

    # ------------------------------------------------------------------ actions
    def _list_presets(self):
        if not os.path.isdir(CASES_DIR):
            return []
        return sorted(f for f in os.listdir(CASES_DIR) if f.endswith(".asm"))

    def _load_path(self, path):
        with open(path, "r", encoding="utf-8") as fh:
            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", fh.read())
        self.source_name = os.path.splitext(os.path.basename(path))[0]

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("SIC assembly", "*.asm *.txt"), ("All files", "*.*")])
        if path:
            self._load_path(path)

    def load_preset(self, _event=None):
        self._load_path(os.path.join(CASES_DIR, self.preset_var.get()))
        self.assemble()

    def assemble(self):
        res = self.result = assemble(self.editor.get("1.0", "end"))
        self._set(self.sym_txt, format_symtab(res))
        self._set(self.lst_txt, format_listing(res))
        if res["ok"]:
            self.banner.pack_forget()
            self._set(self.obj_txt, format_object(res))
            self._set(self.hte_txt, format_hte(res))
            self.update_idletasks()
            self.loc_vis.render(res["p2"]["listing"], res["p1"]["start_addr"], res["p1"]["end_addr"])
            self.hte_vis.render(res["hte_structured"])
        else:
            msgs = format_errors(res["errors"])
            self.banner.configure(text=f"{len(msgs)} error(s) - object program not generated\n" + "\n".join(msgs))
            self.banner.pack(fill="x", padx=10, before=self.tabs.master)
            self._set(self.obj_txt, "Not generated: the program contains errors.")
            self._set(self.hte_txt, format_hte(res))
            self.loc_vis.clear()          # reset the visuals so stale data is never shown
            self.hte_vis.clear()
            self.tabs.select(1)           # jump to the listing, which marks the failing lines

    def export(self):
        if self.result is None:
            messagebox.showinfo("Export", "Assemble a program first.")
            return
        outdir = filedialog.askdirectory(title="Choose output folder")
        if outdir:
            files = write_outputs(self.result, outdir, self.source_name)
            messagebox.showinfo("Export", "Written:\n" + "\n".join(files))


def launch():
    SicAssemblerApp().mainloop()


if __name__ == "__main__":
    launch()
