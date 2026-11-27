"""Encoding / validation of operands for BYTE, WORD, RESB and RESW.

Every function raises ValueError(message) on bad input; the passes turn the
message into a diagnostic with the source line number.
"""
import re

_DEC = re.compile(r"^[+-]?\d+$")
_UINT = re.compile(r"^\d+$")


def encode_byte(operand):
    """Return the object code (hex string) for a BYTE operand.

    C'text'  -> ASCII code of every character
    X'hhhh'  -> the hex digits themselves (must be an even number of digits)
    """
    if operand is None or len(operand) < 3 or operand[1] != "'" or not operand.endswith("'"):
        raise ValueError(f"Invalid BYTE operand '{operand}'")
    kind, body = operand[0], operand[2:-1]
    if kind == "C":
        if body == "":
            raise ValueError(f"Empty character constant {operand}")
        if any(ord(ch) > 127 for ch in body):
            raise ValueError(f"Non-ASCII character in constant {operand}")
        return "".join(f"{ord(ch):02X}" for ch in body)
    if kind == "X":
        if body == "":
            raise ValueError(f"Empty hexadecimal constant {operand}")
        if not re.fullmatch(r"[0-9A-Fa-f]+", body):
            raise ValueError(f"Invalid hexadecimal digits in {operand}")
        if len(body) % 2:
            raise ValueError(f"Odd-length hexadecimal constant {operand}")
        return body.upper()
    raise ValueError(f"Invalid BYTE operand '{operand}'")


def encode_word(operand):
    """Return the 6-hex-digit (24-bit two's complement) object code for WORD."""
    if operand is None or not _DEC.match(operand):
        raise ValueError(f"Invalid WORD operand '{operand}'")
    value = int(operand)
    if not -(1 << 23) <= value < (1 << 24):
        raise ValueError(f"WORD value {operand} does not fit in 24 bits")
    return f"{value & 0xFFFFFF:06X}"


def parse_count(operand, directive):
    """Positive decimal count for RESB / RESW."""
    if operand is None or not _UINT.match(operand) or int(operand) == 0:
        raise ValueError(f"Invalid {directive} operand '{operand}'")
    return int(operand)
