"""Verify that the manuscript contains the full certificate and its actual output."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path


def main():
    folder = Path(__file__).resolve().parent
    note = (folder.parent / "PROOF_NOTE.md").read_text(encoding="utf-8")
    source = (folder / "check_main.py").read_text(encoding="utf-8")
    body, start, appendix = note.partition("\n```python\n")
    code, end, tail = appendix.partition("\n```\n")
    if not start or not end or tail.strip() or code + "\n" != source:
        raise SystemExit("Missing, truncated or inconsistent Python appendix")
    print("Complete appendix matches verify/check_main.py", flush=True)
    output = StringIO()
    with redirect_stdout(output):
        exec(compile(code, "PROOF_NOTE.md (appendix)", "exec"), {"__name__": "__main__"})
    actual = output.getvalue()
    print(actual, end="")
    if not actual or "\n```\n" + actual + "```\n" not in body:
        raise SystemExit("Certificate output differs from Section 7")
    print("Both searches reproduced the manuscript counts")


if __name__ == "__main__":
    main()
