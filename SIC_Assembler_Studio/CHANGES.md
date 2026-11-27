# Corrections made after independent review (use for the defect / fix log)

| # | Defect found | Evidence | Fix |
|---|---|---|---|
| 1 | `END 2000` (numeric END) reported "Undefined END operand symbol"; tests 2-4 and all diagnostics got a false extra error and the GUI refused to show their listing | ran original code on the documented tests | `pass2.py`: END accepts a label **or** a hex address |
| 2 | Program names > 6 chars silently truncated (`FWDTEST` → `FWDTES`) while the document expected `FWDTEST` | H record differed from document | tests use 6-char names; a warning is now printed on truncation |
| 3 | Diagnostics had no `[ERROR]` prefix; documentation showed one | message format mismatch | `driver.format_errors` |
| 4 | `C'A.B'` crashed (period treated as comment) and `C'HI THERE'` rejected | edge-case run | quote-aware tokenizer in `parser.py` |
| 5 | `WORD ABC`, `RESW ABC`, `START XYZ`, lowercase `x'..'` raised uncaught exceptions | edge-case run | operands validated in `constants.py`; errors reported with line numbers |
| 6 | A `BYTE` constant > 30 bytes produced one oversized Text record | 40-byte constant gave `T^..^28^..` | `hte_generator.py` splits into 30-byte chunks (test 5) |
| 7 | Missing `END` not detected | edge-case run | "Missing END directive" error (diag 4) |
| 8 | `LDA TBL, X` (space before X) mis-parsed as label `LDA` | edge-case run | tokenizer glues `, X` back to the operand (test 5) |
| 9 | Documented CLI batch mode, file export, preset loader, error banner and visualizer reset were not in the code | code review vs. documents | `main.py`, `driver.write_outputs`, `gui/dashboard.py`, `visualizers.clear()` |
| 10 | HTE produced even when errors existed | diag runs | object program/HTE only for error-free sources; listing marks failing lines |
| 11 | Addresses above 7FFF would corrupt the X bit | review | 15-bit range check in pass 1 / pass 2 |

Test programs `FWDTEST`→`FWDTST`, `GAPTEST`→`GAPTST` were renamed (6-char program names). Diagnostic line numbers
changed because every test now starts with a comment line. Tests 1-4 object code, SYMTABs and Text-record splits
were unchanged by the fixes (they matched the hand calculations before and after).
