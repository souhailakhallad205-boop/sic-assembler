"""Glue: run both passes + HTE, format the four required outputs, write files.

Both the command line (main.py) and the GUI use these functions, so they always
show identical results.
"""
import os

from assembler.pass1 import run_pass1
from assembler.pass2 import run_pass2
from assembler.hte_generator import generate_hte


def assemble(source_text):
    """Assemble source text. Returns a result dict (never raises on bad input)."""
    lines = source_text.splitlines()
    p1 = run_pass1(lines)
    p2 = run_pass2(p1)
    errors = p2["errors"]
    hte = structured = None
    if not errors:                       # object program only for a clean assembly
        hte, structured = generate_hte(p1["prog_name"], p1["start_addr"], p1["prog_length"],
                                       p2["exec_addr"], p2["listing"])
    return {"p1": p1, "p2": p2, "errors": errors, "warnings": p1["warnings"],
            "hte": hte, "hte_structured": structured, "ok": not errors}


# ------------------------------------------------------------------ formatting
def format_errors(errors):
    return [f"[ERROR] Line {ln}: {msg}" if ln is not None else f"[ERROR] {msg}"
            for ln, msg in errors]


def format_warnings(warnings):
    return [f"[WARNING] Line {ln}: {msg}" if ln is not None else f"[WARNING] {msg}"
            for ln, msg in warnings]


def format_symtab(result):
    p1 = result["p1"]
    out = ["SYMBOL TABLE (SYMTAB)",
           f"Program: {p1['prog_name']}   Start: {p1['start_addr']:04X}   "
           f"End: {p1['end_addr']:04X}   Length: {p1['prog_length']:06X} ({p1['prog_length']} bytes)",
           "", f"{'LABEL':<8}ADDRESS", f"{'-----':<8}-------"]
    for sym, addr in p1["symtab"].items():
        out.append(f"{sym:<8}{addr:04X}")
    if not p1["symtab"]:
        out.append("(no labels defined)")
    return "\n".join(out)


def _obj_text(row):
    if row["obj_code"]:
        return row["obj_code"]
    reason = row.get("no_obj_reason") or ""
    if reason == "error":
        return "** ERROR - no object code **"
    return f"-- no object code ({reason})" if reason else "-- no object code"


def format_listing(result):
    out = ["ASSEMBLY LISTING",
           f"{'LINE':>4}  {'LOC':<5} {'LABEL':<7} {'OPCODE':<7} {'OPERAND':<22} OBJECT CODE",
           f"{'----':>4}  {'---':<5} {'-----':<7} {'------':<7} {'-------':<22} -----------"]
    for row in result["p2"]["listing"]:
        out.append(f"{row['line_num']:>4}  {row['loc']:04X}  {(row['label'] or ''):<7} "
                   f"{row['opcode']:<7} {(row['operand'] or ''):<22} {_obj_text(row)}")
    if result["errors"]:
        out += ["", "DIAGNOSTICS"] + format_errors(result["errors"])
    if result["warnings"]:
        out += [""] + format_warnings(result["warnings"])
    return "\n".join(out)


def format_object(result):
    out = ["OBJECT CODE", f"{'LOC':<5} {'OBJECT CODE':<24} STATEMENT",
           f"{'---':<5} {'-----------':<24} ---------"]
    for row in result["p2"]["listing"]:
        stmt = f"{row['opcode']} {row['operand'] or ''}".strip()
        out.append(f"{row['loc']:04X}  {_obj_text(row) if not row['obj_code'] else row['obj_code']:<24} {stmt}")
    return "\n".join(out)


def format_hte(result):
    if result["hte"] is None:
        return "HTE RECORDS\n(not generated: the program contains errors - see DIAGNOSTICS)"
    return "\n".join(result["hte"])


def write_outputs(result, outdir, stem):
    """Write <stem>.sym/.lst/.obj/.hte (clean) or .sym/.lst/.err (errors)."""
    os.makedirs(outdir, exist_ok=True)
    written = []

    def put(ext, text):
        path = os.path.join(outdir, stem + ext)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text.rstrip("\n") + "\n")
        written.append(path)

    for ext in (".sym", ".lst", ".obj", ".hte", ".err"):       # remove stale files
        p = os.path.join(outdir, stem + ext)
        if os.path.exists(p):
            os.remove(p)

    put(".sym", format_symtab(result))
    put(".lst", format_listing(result))
    if result["ok"]:
        put(".obj", format_object(result))
        put(".hte", format_hte(result))
    else:
        put(".err", "\n".join(format_errors(result["errors"])))
    return written
