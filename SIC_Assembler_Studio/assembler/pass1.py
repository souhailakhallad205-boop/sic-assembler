"""Pass 1: assign addresses (LOCCTR), build SYMTAB, find structural errors."""
import re

from assembler.opcode_table import OPTAB, DIRECTIVES, MAX_ADDRESS
from assembler.parser import parse_line, ParseError
from assembler.constants import encode_byte, parse_count, encode_word

_LABEL = re.compile(r"^[A-Z][A-Z0-9_]*$")
_HEX = re.compile(r"^[0-9A-F]+$")


def run_pass1(lines):
    """Return a dict with symtab, intermediate statements, errors, warnings.

    errors / warnings are lists of (line_number_or_None, message).
    """
    symtab, intermediate = {}, []
    errors, warnings = [], []
    start_addr = locctr = 0
    prog_name = "PROG"
    started = False
    found_end = False
    ignored_after_end = False
    overflow_reported = False

    for idx, raw in enumerate(lines, start=1):
        try:
            stmt = parse_line(idx, raw)
        except ParseError as exc:
            errors.append((idx, str(exc)))
            intermediate.append({"line_num": idx, "raw": raw.rstrip("\r\n"), "label": None,
                                 "opcode": "", "operand": None, "loc": locctr,
                                 "size": 0, "error": True})
            continue
        if stmt is None:
            continue
        if found_end:
            if not ignored_after_end:
                warnings.append((idx, "Statements after END are ignored"))
                ignored_after_end = True
            continue

        label, opcode, operand = stmt["label"], stmt["opcode"], stmt["operand"]
        stmt["size"] = 0

        # ---------------- START ----------------
        if opcode == "START":
            if started:
                errors.append((idx, "START must be the first statement (duplicate START)"))
                stmt.update(loc=locctr, error=True)
                intermediate.append(stmt)
                continue
            started = True
            if operand is None:
                start_addr = 0
            elif _HEX.match(operand) and int(operand, 16) <= MAX_ADDRESS:
                start_addr = int(operand, 16)
            else:
                errors.append((idx, f"Invalid START address '{operand}' (hex, 0000-7FFF)"))
                stmt["error"] = True
                start_addr = 0
            locctr = start_addr
            if label:
                prog_name = label[:6]
                if len(label) > 6:
                    warnings.append((idx, f"Program name '{label}' truncated to 6 characters in the H record"))
            stmt["loc"] = locctr
            intermediate.append(stmt)
            continue

        if not started:
            warnings.append((idx, "No START directive: assuming START 0"))
            started = True

        stmt["loc"] = locctr

        # ---------------- END ----------------
        if opcode == "END":
            intermediate.append(stmt)
            found_end = True
            continue

        # ---------------- label -> SYMTAB ----------------
        if label:
            if not _LABEL.match(label):
                errors.append((idx, f"Invalid label '{label}'"))
                stmt["error"] = True
            elif label in OPTAB or label in DIRECTIVES:
                errors.append((idx, f"Label '{label}' cannot be a reserved keyword"))
                stmt["error"] = True
            elif label in symtab:
                errors.append((idx, f"Duplicate label '{label}'"))
                stmt["error"] = True
            else:
                symtab[label] = locctr

        # ---------------- size of the statement ----------------
        size = 0
        try:
            if opcode in OPTAB:
                size = 3
            elif opcode == "WORD":
                encode_word(operand)          # validates only
                size = 3
            elif opcode == "RESW":
                size = 3 * parse_count(operand, "RESW")
            elif opcode == "RESB":
                size = parse_count(operand, "RESB")
            elif opcode == "BYTE":
                size = len(encode_byte(operand)) // 2
            else:
                raise ValueError(f"Unsupported opcode '{opcode}'")
        except ValueError as exc:
            errors.append((idx, str(exc)))
            stmt["error"] = True
            size = 0

        stmt["size"] = size
        locctr += size
        if locctr > MAX_ADDRESS + 1 and not overflow_reported:
            errors.append((idx, "Program exceeds the 32K SIC address space (address > 7FFF)"))
            overflow_reported = True
        intermediate.append(stmt)

    if not found_end:
        errors.append((None, "Missing END directive"))

    return {
        "prog_name": prog_name,
        "start_addr": start_addr,
        "end_addr": locctr,
        "prog_length": locctr - start_addr,
        "symtab": symtab,
        "intermediate": intermediate,
        "errors": errors,
        "warnings": warnings,
    }
