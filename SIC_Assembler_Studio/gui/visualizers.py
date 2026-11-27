"""Canvas visualizers: LOCCTR memory map and HTE record capacity bars."""
import tkinter as tk

NAVY, LIGHT, AMBER = "#1B365D", "#BFDBFE", "#FDE68A"


class _BaseCanvas(tk.Canvas):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg="#FFFFFF", highlightthickness=1,
                         highlightbackground="#CBD5E1", **kwargs)
        self.bind("<MouseWheel>", lambda e: self.yview_scroll(int(-e.delta / 120), "units"))

    def clear(self, message="Assemble a program without errors to see this view."):
        self.delete("all")
        self.create_text(30, 30, anchor="w", font=("Segoe UI", 10), fill="#64748B", text=message)
        self.configure(scrollregion=(0, 0, 10, 10))


class LocctrVisualizer(_BaseCanvas):
    def render(self, listing, start_addr, end_addr):
        self.delete("all")
        total = max(end_addr - start_addr, 1)
        w = max(self.winfo_width(), 680)
        pad_x, y_top, bar_h = 30, 50, 46
        usable_w = w - 2 * pad_x
        self.create_text(pad_x, 20, anchor="w", font=("Segoe UI", 11, "bold"), fill=NAVY,
                         text=f"LOCCTR Memory Map ({start_addr:04X} - {end_addr:04X} | {total} bytes)")
        for stmt in listing:
            size = stmt.get("size", 0)
            if size <= 0 or stmt.get("error"):
                continue
            loc, op = stmt["loc"], stmt["opcode"]
            x1 = pad_x + ((loc - start_addr) / total) * usable_w
            x2 = pad_x + (((loc + size) - start_addr) / total) * usable_w
            is_gap = op in ("RESW", "RESB")
            is_data = op in ("WORD", "BYTE")
            fill = AMBER if is_gap else (LIGHT if is_data else NAVY)
            txt = "#1F2937" if (is_gap or is_data) else "#FFFFFF"
            self.create_rectangle(x1, y_top, x2, y_top + bar_h, fill=fill, outline="#FFFFFF", width=1)
            if (x2 - x1) > 36:
                self.create_text((x1 + x2) / 2, y_top + bar_h / 2, text=f"{loc:04X}\n{op}",
                                 font=("Consolas", 8), fill=txt)
        legend_y = y_top + bar_h + 24
        for i, (lbl, col) in enumerate([("Instruction (3B)", NAVY), ("Data (WORD/BYTE)", LIGHT),
                                        ("Reserved gap (RESW/RESB)", AMBER)]):
            lx = pad_x + i * 190
            self.create_rectangle(lx, legend_y, lx + 14, legend_y + 14, fill=col, outline="#64748B")
            self.create_text(lx + 20, legend_y + 7, anchor="w", text=lbl,
                             font=("Segoe UI", 9), fill="#334155")
        self.configure(scrollregion=self.bbox("all"))


class HteVisualizer(_BaseCanvas):
    def render(self, structured_records):
        self.delete("all")
        y = 20
        self.create_text(25, y, anchor="w", font=("Segoe UI", 11, "bold"), fill=NAVY,
                         text="HTE Records & 30-Byte (0x1E) Text-Record Capacity")
        y += 30
        for rec in structured_records:
            if rec["type"] == "H":
                self.create_rectangle(25, y, 660, y + 32, fill="#E0E7FF", outline="#4338CA")
                self.create_text(35, y + 16, anchor="w", font=("Consolas", 9, "bold"), fill="#1E1B4B",
                                 text=f"HEADER | Name: {rec['prog_name']} | Start: {rec['start']} | Length: {rec['length']}")
                y += 42
            elif rec["type"] == "T":
                blen = rec["byte_len"]
                self.create_rectangle(25, y, 660, y + 44, fill="#F8FAFC", outline="#94A3B8")
                payload = rec["payload"] if len(rec["payload"]) <= 40 else rec["payload"][:37] + "..."
                self.create_text(35, y + 13, anchor="w", font=("Consolas", 9, "bold"), fill="#0F172A",
                                 text=f"TEXT @ {rec['start']} | {blen}/30 bytes (0x{rec['hex_len']}) | {payload}")
                self.create_rectangle(35, y + 25, 35 + int(615 * blen / 30.0), y + 36,
                                      fill="#16A34A" if blen == 30 else "#2563EB", outline="")
                y += 54
            else:
                self.create_rectangle(25, y, 660, y + 32, fill="#DCFCE7", outline="#15803D")
                self.create_text(35, y + 16, anchor="w", font=("Consolas", 9, "bold"), fill="#14532D",
                                 text=f"END | First executable instruction address: {rec['exec_addr']}")
                y += 42
        self.configure(scrollregion=self.bbox("all"))
