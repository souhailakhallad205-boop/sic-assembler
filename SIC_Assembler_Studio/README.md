# SIC Assembler Studio — two-pass standard SIC assembler
ECE3502 Systems Programming · Souhaila Khallad (241015262) & Loujaina Mohamed (241016317)

## Requirements
Python 3.8+ (standard library only). Tkinter is needed **only** for the GUI (included with the
python.org installers for Windows/macOS; on Debian/Ubuntu: `sudo apt install python3-tk`).

## How to run
```
python main.py tests/cases/test1_forward_ref.asm            # prints SYMTAB, listing, object code, HTE
python main.py tests/cases/test1_forward_ref.asm -o out/    # ...and writes out/test1_forward_ref.sym/.lst/.obj/.hte
python main.py                                              # opens the GUI  (same as: python main.py --gui)
python tests/run_tests.py                                   # runs all 9 tests, writes tests/results/TEST_REPORT.txt
```
Exit status: `0` clean assembly, `1` assembly errors, `2` file could not be read.
On errors the program writes `.sym`, `.lst` and `.err` (no `.obj` / `.hte`: an object program is
produced only for an error-free source).

## Input conventions
* One statement per line: `[LABEL] OPCODE [OPERAND]`, fields separated by any spaces/tabs (free format).
* **Comments:** a period `.` outside a quoted constant starts a comment (`. whole line` or trailing).
  Blank lines are ignored. Periods and spaces inside `C'...'` are part of the constant.
* Labels / mnemonics / symbols are case-insensitive; text inside `C'...'` keeps its case.
* **Numbers:** `START` and `END` addresses are **hexadecimal**; `WORD`, `RESW`, `RESB` operands are **decimal**
  (`WORD` accepts negative values, stored as 24-bit two's complement).
* `BYTE`: `C'text'` (ASCII, 1 byte per character) or `X'hhhh'` (even number of hex digits).
* Indexed addressing: `SYMBOL,X` (a space before `X` is also accepted). Direct: `SYMBOL`.
* `END` operand: a label (execution address = its address) or a hex address; none = start address.
* Program name (label on `START`) is truncated to 6 characters in the H record (a warning is printed).

| Mnemonic | Opcode | Size | | Directive | Effect |
|---|---|---|---|---|---|
| LDA | 00 | 3 | | START | sets initial LOCCTR (hex) |
| LDX | 04 | 3 | | END | ends the program, gives execution address |
| STA | 0C | 3 | | WORD | 3 bytes, 6 hex digits |
| ADD | 18 | 3 | | BYTE | length of the constant |
| COMP | 28 | 3 | | RESW | 3 × n bytes, no object code |
| TIX | 2C | 3 | | RESB | n bytes, no object code |
| JLT | 38 | 3 | | | |

Object code = `opcode (8 bits) | X bit | 15-bit address`; indexed ⇒ address `OR 0x8000`.

## Design (data flow)
```
source text ─► parser.py ─► pass1.py ──(SYMTAB, LOCCTR, size per statement)──► pass2.py ─► hte_generator.py
 (lines)       tokens        addresses, labels, duplicate / size errors   object code, forward refs   H / T(≤30 B) / E
                                         └─────────────── driver.py: formats the 4 outputs, writes files ───────────────┘
                                                          main.py (CLI)  ·  gui/dashboard.py (GUI)
```
* **Forward references:** Pass 1 completes SYMTAB for the whole program before Pass 2 starts, so Pass 2 simply
  looks every operand up — a symbol defined later is already known.
* **Data sizes:** Pass 1 decides every statement's size (instruction 3, WORD 3, BYTE by constant length,
  RESW 3n, RESB n) so LOCCTR is final before any object code exists.
* **Record boundaries:** a Text record holds ≤ 30 bytes; an item that does not fit starts a new record;
  `RESB`/`RESW` close the current record (nothing is emitted for the gap); a constant longer than 30 bytes is
  split into 30-byte chunks.

| Module | Responsibility |
|---|---|
| `assembler/opcode_table.py` | OPTAB, directives, limits |
| `assembler/parser.py` | comment stripping, quote-aware tokenizer, label/opcode/operand |
| `assembler/constants.py` | validate/encode BYTE, WORD, RESB/RESW operands |
| `assembler/pass1.py` | LOCCTR, SYMTAB, duplicate labels, unsupported opcodes, sizes, final length |
| `assembler/pass2.py` | object code, direct/indexed, undefined symbols, END execution address |
| `assembler/hte_generator.py` | Header / Text / End records |
| `assembler/driver.py` | runs the passes, formats outputs, writes files |
| `main.py` | command line · `gui/` Tkinter front-end and visualizers |

## Diagnostics
`[ERROR] Line N: ...` — duplicate label, undefined operand symbol, unsupported opcode, invalid/odd-length constant,
invalid WORD/RESW/RESB/START operand, bad index register, missing operand, missing END, address > 7FFF.
Errors are collected (assembly continues) and sorted by line.

## Known limitations
Standard SIC only (no SIC/XE formats, `#`/`@`, literals, `RSUB`, M records, linking/loading/simulation).
Addresses are limited to 15 bits (0000–7FFF). One `.` always starts a comment outside quotes, so a quote
character cannot appear inside a `C'...'` constant. Label names: letters, digits, `_`, starting with a letter.
The GUI was written to use exactly the same `assembler/driver.py` functions as the CLI.
