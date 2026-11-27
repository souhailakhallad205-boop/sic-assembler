#!/usr/bin/env python3
"""Run every test case and compare ACTUAL output with the hand-calculated EXPECTED file.

For each tests/cases/<name>.asm :
  1. runs   python main.py cases/<name>.asm -o actual/      (real CLI, real files)
  2. compares the written .hte / .err files and the SYMTAB / object code with
     expected/<name>.expected.txt  (calculated by hand, never copied from the assembler)
  3. writes results/TEST_REPORT.txt  (per-line expected-vs-actual tables, PASS/FAIL)

Usage:  python tests/run_tests.py          (from the project root or from tests/)
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from assembler.driver import assemble  # noqa: E402

CASES, EXPECTED = os.path.join(HERE, "cases"), os.path.join(HERE, "expected")
ACTUAL, RESULTS = os.path.join(HERE, "actual"), os.path.join(HERE, "results")


def load_expected(path):
    sections, cur = {}, None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("#") or not line.strip():
                continue
            if line.startswith("[") and line.endswith("]"):
                cur = line[1:-1]
                sections[cur] = []
            elif cur:
                sections[cur].append(line.strip())
    return sections


def read_lines(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return [ln.rstrip("\n") for ln in fh if ln.strip()]


def main():
    os.makedirs(ACTUAL, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    report, summary, all_pass = [], [], True
    names = sorted(f[:-4] for f in os.listdir(CASES) if f.endswith(".asm"))

    for name in names:
        src = os.path.join(CASES, name + ".asm")
        exp = load_expected(os.path.join(EXPECTED, name + ".expected.txt"))
        proc = subprocess.run([sys.executable, os.path.join(ROOT, "main.py"), src, "-o", ACTUAL],
                              capture_output=True, text=True, cwd=ROOT)
        with open(src, encoding="utf-8") as fh:
            res = assemble(fh.read())

        checks, rows = [], []
        report += ["=" * 78, f"TEST: {name}", "=" * 78, "SOURCE:"]
        report += ["    " + ln for ln in open(src, encoding="utf-8").read().splitlines()]

        if "ERRORS" in exp:                                  # ---- diagnostic test
            act = read_lines(os.path.join(ACTUAL, name + ".err")) or []
            checks.append(("Diagnostics match", act == exp["ERRORS"]))
            checks.append(("No HTE file produced", not os.path.exists(os.path.join(ACTUAL, name + ".hte"))))
            checks.append(("CLI exit status is 1 (errors)", proc.returncode == 1))
            report += ["", "EXPECTED diagnostics:"] + ["    " + e for e in exp["ERRORS"]]
            report += ["ACTUAL diagnostics:"] + ["    " + e for e in act]
        else:                                                # ---- valid test
            p1 = res["p1"]
            exp_sym = {a: int(b, 16) for a, b in (ln.split() for ln in exp["SYMTAB"])}
            checks.append(("SYMTAB matches", p1["symtab"] == exp_sym))
            checks.append(("Program length matches", f"{p1['prog_length']:06X}" == exp["PROGRAM_LENGTH"][0]))
            exp_obj = dict(ln.split() for ln in exp["OBJECT"])
            act_obj = {f"{r['loc']:04X}": r["obj_code"] for r in res["p2"]["listing"] if r["obj_code"]}
            checks.append(("Object code matches", act_obj == exp_obj))
            act_hte = read_lines(os.path.join(ACTUAL, name + ".hte"))
            checks.append(("HTE file matches", act_hte == exp["HTE"]))
            checks.append(("No errors reported", res["ok"] and proc.returncode == 0))

            report += ["", "SYMTAB (expected -> actual):"]
            for sym, addr in exp_sym.items():
                a = p1["symtab"].get(sym)
                report.append(f"    {sym:<6} {addr:04X} -> {('%04X' % a) if a is not None else 'MISSING'}"
                              f"   {'PASS' if a == addr else 'FAIL'}")
            report += ["", f"PROGRAM LENGTH: expected {exp['PROGRAM_LENGTH'][0]}, actual {p1['prog_length']:06X}",
                       "", "OBJECT CODE, statement by statement:",
                       f"    {'LOC':<5} {'STATEMENT':<28} {'EXPECTED':<24} {'ACTUAL':<24} STATUS"]
            for r in res["p2"]["listing"]:
                loc = f"{r['loc']:04X}"
                e = exp_obj.get(loc, "--")
                a = r["obj_code"] or "--"
                st = f"{r['label'] or '':<6} {r['opcode']} {r['operand'] or ''}".strip()
                report.append(f"    {loc:<5} {st[:28]:<28} {e[:22]:<24} {a[:22]:<24} {'PASS' if e == a else 'FAIL'}")
            report += ["", "HTE (expected | actual):"]
            for i in range(max(len(exp["HTE"]), len(act_hte or []))):
                e = exp["HTE"][i] if i < len(exp["HTE"]) else "(none)"
                a = act_hte[i] if act_hte and i < len(act_hte) else "(none)"
                report += [f"    EXP: {e}", f"    ACT: {a}", f"         {'PASS' if e == a else 'FAIL'}"]

        ok = all(v for _, v in checks)
        all_pass &= ok
        report += ["", "CHECKS:"] + [f"    [{'PASS' if v else 'FAIL'}] {k}" for k, v in checks]
        report += [f"RESULT: {'PASS' if ok else 'FAIL'}", ""]
        summary.append(f"{name:<30} {'PASS' if ok else 'FAIL'}")

    head = ["SIC ASSEMBLER - TEST REPORT (expected = hand-calculated, actual = real program output)",
            "-" * 78] + summary + ["-" * 78, f"OVERALL: {'ALL TESTS PASS' if all_pass else 'FAILURES PRESENT'}", ""]
    with open(os.path.join(RESULTS, "TEST_REPORT.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(head + report) + "\n")
    print("\n".join(head))
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())
