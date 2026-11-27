#!/usr/bin/env python3
"""SIC Assembler Studio - entry point.

    python main.py program.asm            assemble, print the four outputs
    python main.py program.asm -o out/    ...and also write out/program.sym/.lst/.obj/.hte
    python main.py --gui                  open the desktop GUI (also: no arguments)

Exit status: 0 = assembled cleanly, 1 = assembly errors, 2 = file problem.
"""
import argparse
import os
import sys

from assembler.driver import (assemble, format_symtab, format_listing, format_object,
                              format_hte, format_errors, write_outputs)


def run_cli(path, outdir):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            source = fh.read()
    except OSError as exc:
        print(f"Cannot read '{path}': {exc}", file=sys.stderr)
        return 2

    result = assemble(source)
    bar = "=" * 72
    print(f"{bar}\nSOURCE FILE: {path}\n{bar}")
    print("\n[1] " + format_symtab(result))
    print("\n[2] " + format_listing(result))
    if result["ok"]:
        print("\n[3] " + format_object(result))
        print("\n[4] HTE PROGRAM\n" + format_hte(result))
    else:
        print("\n[3] OBJECT CODE / [4] HTE PROGRAM\n"
              f"Not generated: {len(result['errors'])} error(s) found.")
        print("\n".join(format_errors(result["errors"])), file=sys.stderr)
    if outdir:
        stem = os.path.splitext(os.path.basename(path))[0]
        for p in write_outputs(result, outdir, stem):
            print(f"written: {p}")
    return 0 if result["ok"] else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Two-pass standard SIC assembler")
    ap.add_argument("source", nargs="?", help="SIC assembly source file (.asm / .txt)")
    ap.add_argument("-o", "--outdir", help="directory for .sym/.lst/.obj/.hte/.err files")
    ap.add_argument("--gui", action="store_true", help="launch the desktop GUI")
    args = ap.parse_args(argv)

    if args.gui or not args.source:
        from gui.dashboard import launch
        launch()
        return 0
    return run_cli(args.source, args.outdir)


if __name__ == "__main__":
    sys.exit(main())
