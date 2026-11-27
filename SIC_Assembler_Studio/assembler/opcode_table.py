"""Static tables: supported mnemonics and assembler directives."""

OPTAB = {
    "LDA": 0x00,
    "LDX": 0x04,
    "STA": 0x0C,
    "ADD": 0x18,
    "COMP": 0x28,
    "TIX": 0x2C,
    "JLT": 0x38,
}

DIRECTIVES = {"START", "END", "BYTE", "WORD", "RESB", "RESW"}

# Standard SIC: 15-bit address field (bit 15 of the 16-bit field is the X bit)
MAX_ADDRESS = 0x7FFF
TEXT_RECORD_MAX = 30  # bytes of object code per Text record (0x1E)
