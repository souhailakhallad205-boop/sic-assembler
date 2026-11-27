"""Pass 2: generate object code using SYMTAB (forward references resolved)."""
import re

from assembler.opcode_table import OPTAB, MAX_ADDRESS
from assembler.constants import encode_byte, encode_word

_OPERAND = re.compile(r"^([A-Z][A-Z0-9_]*)(,X)?$")
_HEX = re.compile(r"^[0-9A-F]+$")

NO_OBJECT_REASON = {
    "START": "assembler directive",
    "END": "assembler directive",
    "RESW": "reserved storage",
    "RESB": "reserved storage",
}


def run_pass2(p1):
    symtab = p1["symtab"]
    errors = list(p1["errors"])
    listing = []
    exec_addr = p1["start_addr"]

    for stmt in p1["intermediate"]:
        idx, opcode, operand = stmt["line_num"], stmt["opcode"], stmt["operand"]
        entry = dict(stmt)
        entry["obj_code"] = ""
        entry["no_obj_reason"] = NO_OBJECT_REASON.get(opcode, "")

        if stmt.get("error"):
            entry["no_obj_reason"] = "error"
        elif opcode == "END":
            if operand:
                if operand in symtab:
                    exec_addr = symtab[operand]
                elif _HEX.match(operand) and int(operand, 16) <= MAX_ADDRESS:
                    exec_addr = int(operand, 16)       # numeric (hex) address
                else:
                    errors.append((idx, f"Undefined END operand symbol '{operand}'"))
                    entry["error"] = True
                    entry["no_obj_reason"] = "error"
        elif opcode == "WORD":
            entry["obj_code"] = encode_word(operand)
        elif opcode == "BYTE":
            entry["obj_code"] = encode_byte(operand)
        elif opcode in OPTAB:
            m = _OPERAND.match(operand) if operand else None
            if not operand:
                errors.append((idx, f"Missing operand for instruction '{opcode}'"))
                entry["error"] = True
            elif not m:
                errors.append((idx, f"Invalid operand '{operand}' (use SYMBOL or SYMBOL,X)"))
                entry["error"] = True
            else:
                sym, indexed = m.group(1), m.group(2) is not None
                if sym not in symtab:
                    errors.append((idx, f"Undefined operand symbol '{sym}'"))
                    entry["error"] = True
                elif symtab[sym] > MAX_ADDRESS:
                    errors.append((idx, f"Address of '{sym}' does not fit in 15 bits"))
                    entry["error"] = True
                else:
                    target = symtab[sym] | (0x8000 if indexed else 0)
                    entry["obj_code"] = f"{OPTAB[opcode]:02X}{target:04X}"
            if entry.get("error"):
                entry["no_obj_reason"] = "error"
        listing.append(entry)

    errors.sort(key=lambda e: (e[0] is None, e[0] or 0))
    return {"listing": listing, "exec_addr": exec_addr, "errors": errors}
