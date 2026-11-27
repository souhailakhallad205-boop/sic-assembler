"""Source-line parser: comments, quoted constants, field classification.

Source format (free format, any amount of spaces/tabs between fields):

    [LABEL]  OPCODE  [OPERAND]   [. comment]

* A period outside a quoted constant starts a comment (rest of line ignored).
* Quoted constants C'...' and X'...' may contain spaces and periods.
* "LDA TBL, X" and "LDA TBL,X" are equivalent.
* Labels, mnemonics and symbols are case-insensitive (stored upper-case);
  the text inside C'...' keeps its case.
"""
from assembler.opcode_table import OPTAB, DIRECTIVES


class ParseError(ValueError):
    pass


_KNOWN = set(OPTAB) | DIRECTIVES


def tokenize(line):
    """Split a line into tokens, honouring quotes and removing the comment."""
    tokens, cur, in_quote = [], [], False
    for ch in line:
        if ch == "'":
            in_quote = not in_quote
            cur.append(ch)
        elif not in_quote and ch == ".":
            break
        elif not in_quote and ch.isspace():
            if cur:
                tokens.append("".join(cur))
                cur = []
        else:
            cur.append(ch)
    if in_quote:
        raise ParseError("Unterminated quoted constant")
    if cur:
        tokens.append("".join(cur))

    # glue "TBL , X" / "TBL, X" / "TBL ,X" back into one operand
    merged = []
    for tok in tokens:
        if merged and (tok.startswith(",") or merged[-1].endswith(",")):
            merged[-1] += tok
        else:
            merged.append(tok)
    return merged


def _normalise_operand(opcode, operand):
    if operand is None:
        return None
    if opcode == "BYTE":
        if len(operand) >= 2 and operand[1] == "'" and operand[0] in "CcXx":
            return operand[0].upper() + operand[1:]
        return operand
    return operand.upper()


def parse_line(line_num, raw_line):
    """Return a statement dict, or None for blank / comment-only lines."""
    tokens = tokenize(raw_line)
    n = len(tokens)
    if n == 0:
        return None

    label = opcode = operand = None
    if n == 1:
        opcode = tokens[0]
    elif n == 2:
        if tokens[0].upper() in _KNOWN:          # OPCODE OPERAND
            opcode, operand = tokens
        elif tokens[1].upper() in _KNOWN:        # LABEL OPCODE (no operand)
            label, opcode = tokens
        else:                                    # unknown mnemonic + operand
            opcode, operand = tokens
    elif n == 3:
        label, opcode, operand = tokens
    else:
        raise ParseError("Too many fields (expected [LABEL] OPCODE [OPERAND])")

    opcode = opcode.upper()
    return {
        "line_num": line_num,
        "raw": raw_line.rstrip("\r\n"),
        "label": label.upper() if label else None,
        "opcode": opcode,
        "operand": _normalise_operand(opcode, operand),
    }
