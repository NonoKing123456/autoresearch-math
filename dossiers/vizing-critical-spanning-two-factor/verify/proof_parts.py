"""Verify the short extracts against PROOF_NOTE.md. Use --write to regenerate."""
import argparse
from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "PROOF_NOTE.md"
OUT = ROOT / "proof_parts"
SECTIONS = [
    ("01_statement", "# Spanning", "Statement, definitions and literature comparison"),
    ("02_barrier", "# Part A.", "A §1. Factor barriers and elementary matching tools"),
    ("03_direct", "## 2. Accounting", "A §2. Accounting and direct proof of item 1"),
    ("04_projection", "### Deletion and projection", "A §§2–3.B. Deletions and small boundaries"),
    ("05_four_ports", "### C. Three ports", "A §3.C. Both Hall tests, two-by-two check and common deletion"),
    ("06_small_degrees", "### D. Five ports", "A §§3.D–4. Five contacts and deficiency bounds"),
    ("07_reductions", "## 5. Even order", "A §5. Extra pair, separation and reversed sides"),
    ("08_lists", "**Budget check.", "A §5. Budgets, degree-four table and forced pairs"),
    ("09_double", "# Part B.", "B §§1–2. Cut inequality and two exceptional components"),
    ("10_rainbow", "## 3. A six-port", "B §§3–4. Six positions and forced balanced blocks"),
    ("11_positions", "## 5. When all six", "B §§5–6. Real positions, deficiencies and the free position"),
    ("12_separation", "## 7. A size bound", "B §§7–8. Separation and the first order threshold"),
    ("13_walks", "# Part C.", "C. Walks, common neighbors, girth, checks and end marker"),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh copies and index")
    args = parser.parse_args()
    data = NOTE.read_bytes()
    lines = data.splitlines(keepends=True)
    assert data.decode("utf-8").rstrip().endswith("**End of proof note.**")
    starts = []
    for _, start, _ in SECTIONS:
        i, = (i for i, line in enumerate(lines) if line.startswith(start.encode()))
        starts.append(i)
    assert starts == sorted(set(starts)) and starts[0] == 0
    starts.append(len(lines))
    if args.write:
        OUT.mkdir(exist_ok=True)
    index = ["# Reading the complete proof", "",
             "The [full note](../PROOF_NOTE.md) is reproduced below in consecutive sections. "
             "Follow the links in order, or resume at section 05 for the full Part A §3.C. "
             "Sections 01–03 suffice for item 1. Line numbers refer to the full note.", "",
             "| Section | Lines | Bytes |", "|---|---:|---:|"]
    copies = []
    for (name, _, title), first, stop in zip(SECTIONS, starts, starts[1:]):
        path = OUT / (name + ".md")
        part = b"".join(lines[first:stop])
        assert 0 < len(part) < 16000
        if args.write:
            path.write_bytes(part)
        copies.append(path.read_bytes())
        assert copies[-1] == part, path
        index.append(f"| [{name[:2]} · {title}]({path.name}) | {first+1}–{stop} | {len(part)} |")
    assert b"".join(copies) == data
    digest = sha256(data).hexdigest()
    index.extend(["", f"Full note size is {len(data):,} bytes across {len(lines)} lines.",
                  "", f"SHA-256 `{digest}`", "",
                  "Run `python -I -S verify/proof_parts.py` from the project directory "
                  "to verify the copies, the index and the exact concatenation.", ""])
    expected = "\n".join(index).encode("utf-8")
    readme = OUT / "README.md"
    if args.write:
        readme.write_bytes(expected)
    assert readme.read_bytes() == expected
    print(f"{len(copies)} parts match {len(data)} bytes, {len(lines)} lines, SHA-256 {digest}")


if __name__ == "__main__":
    main()
