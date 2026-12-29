from base64 import b85decode
from hashlib import sha256
from lzma import decompress
from pathlib import Path
import re
import sys


def require(condition, message):
    if not condition:
        print(message, file=sys.stderr)
        raise SystemExit(1)


def main():
    require(len(sys.argv) == 2, "usage: gate2_tables.py OUTPUT_DIRECTORY")
    here = Path(__file__).resolve().parent
    markdown = (here.parent / "prove_work" / "PROOF_DETAILS.md").read_text(
        encoding="utf-8"
    )
    output = Path(sys.argv[1]).resolve()
    require(output == here, "write only in the verification directory")
    for name in ("bound-39045", "bound-discrepancy"):
        region = re.search(
            rf"^### {name}\n\nDecoded bytes (\d+)\. SHA-256 \x60([0-9a-f]+)"
            rf"\x60\.\n\n\x60\x60\x60{name}\n(.+?)^\x60\x60\x60$",
            markdown,
            re.MULTILINE | re.DOTALL,
        )
        require(region is not None, f"Missing Markdown table {name}")
        size, digest, payload = region.groups()
        packed = b85decode("".join(payload.split()))
        table = decompress(packed, memlimit=64 << 20)
        require(len(table) == int(size), f"Unexpected size for {name}")
        require(sha256(table).hexdigest() == digest, f"Unexpected digest for {name}")
        (output / f"gate2-{name}.coeff").write_bytes(table)
        print(f"{name}: {size} decoded bytes, SHA-256 {digest} verified")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
