"""Run the Python block in PROOF_NOTE.md and compare both finite-lemma tables."""
from pathlib import Path
import subprocess
import sys


def main():
    note = Path(__file__).resolve().parents[1] / "PROOF_NOTE.md"
    text = note.read_text(encoding="utf-8")
    _, code, _ = text.split("```")
    language, source = code.split("\n", 1)
    if language != "python":
        raise ValueError("Expected a Python listing in the appendix")
    # Isolated mode ignores PYTHONOPTIMIZE, keeping the listing's assertions active.
    result = subprocess.run([sys.executable, "-I", "-"], input=source, text=True,
                            stdout=subprocess.PIPE, check=True)
    printed = [line.split() for line in result.stdout.splitlines()]
    # Skip the initial table defining the three cases.
    tables = text.split("| records | min ", 1)[1].split("## 4. ", 1)[0]
    rows = [[field.strip() for field in line.strip("|").split("|")]
            for line in tables.splitlines() if line.startswith(("| A |", "| B |", "| C |"))]
    groups = [row for row in rows if len(row) == 7]
    totals = [row for row in rows if len(row) == 4]
    if [row[0] for row in totals] != list("ABC") or not groups:
        raise ValueError("Missing summary or detail rows")
    expected = []
    for total in totals:
        case = total[0]
        details = [row for row in groups if row[0] == case]
        if sum(int(row[3]) for row in details) != int(total[3]):
            raise ValueError(f"Inconsistent record count in case {case}")
        expected.extend([total, *details])
    if printed != expected:
        raise ValueError(f"Appendix produced {printed!r}, expected {expected!r}")
    records = sum(int(row[3]) for row in totals)
    print(f"Both tables match the appendix ({len(groups)} groups, {records} records).")


if __name__ == "__main__":
    main()
