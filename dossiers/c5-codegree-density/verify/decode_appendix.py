"""Extract and authenticate only the two coefficient data blocks in the note."""

import base64
import hashlib
import lzma
from pathlib import Path
import re


def main():
    directory = Path(__file__).resolve().parent
    note = (directory.parent / "prove_work" / "PROOF_DETAILS.md").read_text(encoding="utf-8")
    appendix = note.split("## Appendix E.", maxsplit=1)[1]
    fields = re.compile(
        r"^### (?P<name>bound-[\w-]+)\n\nDecoded bytes (\d+)\. "
        r"SHA-256 `([0-9a-f]{64})`\.\n\n```(?P=name)\n(.*?)\n```$",
        re.MULTILINE | re.DOTALL,
    )
    tables = fields.findall(appendix)
    if [table[0] for table in tables] != ["bound-39045", "bound-discrepancy"]:
        print("FAIL: coefficient block headings or fences")
        raise SystemExit(1)
    for name, length, digest, content in tables:
        compressed = base64.b85decode(re.sub(r"\s", "", content).encode("ascii"))
        decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
        raw = decoder.decompress(compressed, max_length=int(length) + 1)
        if (not decoder.eof or decoder.unused_data or len(raw) != int(length)
                or hashlib.sha256(raw).hexdigest() != digest):
            print(f"FAIL: integrity check for {name}")
            raise SystemExit(1)
        (directory / f"{name}.decoded").write_bytes(raw)
        print(f"{name} bytes={len(raw)} sha256={digest}")


if __name__ == "__main__":
    main()
