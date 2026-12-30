"""Compare round 2 statement strings. This checks text, not the proof."""
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]


def read(name):
    return (root / name).read_text(encoding="utf-8-sig")


report = json.loads(read("prove_report.json"))
registration = read("G0_DIRECTOR_NOTE.md").split("Required claims\n", 1)[1]
registered = re.findall(r"^- (.+)$", registration, re.M)
note = read("PROOF_NOTE.md")
inventory = note.split("## 2. ", 1)[1].split("## 3. ", 1)[0]
statements = re.findall(r"^\*\*(.+?)\.\*\* (.+)$", inventory, re.M)
if [label for label, _ in statements] != ["Theorem 1", "Strengthening (S)"]:
    raise ValueError(statements)
claims = [sentence for _, sentence in statements]
if registered != claims[:1] or registered != report["registered_claims"]:
    raise ValueError("Registration mismatch")
if claims != report["main_claims"] or report["round"] != 2:
    raise ValueError("Round 2 claim mismatch")
if report["proof_note"] != "PROOF_NOTE.md":
    raise ValueError("Unexpected proof file")
print("PASS: 1 registered statement, 2 round 2 statements in order")
