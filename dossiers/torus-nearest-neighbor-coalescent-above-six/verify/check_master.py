"""Read sections of MASTER_PROOF.md and check structure and finite coupling algebra.

python verify/check_master.py --section lattice
python verify/check_master.py --section 21
python verify/check_master.py --section 20.6

Without arguments, run the consistency checks. These do not verify limit theorems.
"""
import argparse
from itertools import combinations
from pathlib import Path
import re
import sys


MANUSCRIPT = Path(__file__).resolve().parents[1] / "MASTER_PROOF.md"


def section(text, name):
    if name == "lattice":
        start = text.index("## Standalone lattice theorem")
        end = text.index("## 8. Lattice amplitudes", start)
        return text[start:end]
    headings = list(re.finditer(
        r"^(#{2,3}) (?:Appendix )?(\d+(?:\.\d+)?|[AB])\. ", text, re.M
    ))
    for i, current in enumerate(headings):
        if current[2] == name:
            end = next((h.start() for h in headings[i+1:]
                        if len(h[1]) <= len(current[1])), len(text))
            return text[current.start():end]
    raise ValueError(f"No numbered section {name!r} in {MANUSCRIPT.name}")


def structure(text):
    headings = re.findall(r"^## (?:Appendix )?(\d+|[AB])\. ", text, re.M)
    assert headings == [str(i) for i in range(1, 22)] + ["A", "B"]
    tags = re.findall(r"\\tag\{([^}]+)\}", text)
    assert len(set(tags)) == len(tags), "duplicate equation tag"
    required = set("T A I M P C E L W W1 W2 W3 W4 W5 W6 26a 26b 80a 80c 88a".split())
    required.update(str(i) for i in range(1, 125))
    assert required <= set(tags), required.difference(tags)
    assert r"\tag{44a}" in section(text, "lattice")
    assert r"\tag{113}" in section(text, "20.6")
    assert r"\tag{124}" in section(text, "21.4")
    opened = None
    for token in re.finditer(r"\\[\[\]()]", text):
        if opened is None:
            assert token[0] in (r"\[", r"\("), token.start()
            opened = token
        else:
            assert token[0] == {r"\[": r"\]", r"\(": r"\)"}[opened[0]], token.start()
            formula = text[opened.end():token.start()]
            assert formula.count("{") == formula.count("}"), formula
            assert formula.count(r"\begin{") == formula.count(r"\end{"), formula
            opened = None
    assert opened is None
    print(f"{MANUSCRIPT.name}: 21 sections, 2 appendices, {len(tags)} unique tags")


def partitions(n):
    """Canonical block labels in order of first appearance."""
    if n == 0:
        yield ()
        return
    for prefix in partitions(n - 1):
        for label in range(max(prefix, default=-1) + 2):
            yield prefix + (label,)


def check_refinement(weights):
    """Test (88a) with one unit of forcing, using integer multiples of 1/15."""
    n = len(weights)
    pairs = list(combinations(range(n), 2))
    parts = list(partitions(n))
    mass, norm, drift, jump = {}, {}, {}, {}
    for p in parts:
        m = [sum(w for w, b in zip(weights, p) if b == k) for k in range(n)]
        mass[p] = m
        norm[p] = sum(x*x for x in m)
        drift[p] = norm[p]**2 - sum(x**4 for x in m)
        jump[p] = [2*m[p[i]]*m[p[j]] if p[i] != p[j] else 0 for i, j in pairs]
    count = 0
    for fine in parts:
        coarse = [p for p in parts if all(fine[i] != fine[j] or p[i] == p[j]
                                         for i, j in pairs)]
        for true in coarse:
            for other in coarse:
                u, w, l = norm[true], norm[other], norm[fine]
                dist = sum((x-y)**2 for x, y in zip(sorted(mass[true]), sorted(mass[other])))
                assert dist <= u+w-2*l
                for policy in range(5):
                    du = dw = dl = forcing = 0
                    for k, (i, j) in enumerate(pairs):
                        a, b = true[i], true[j]
                        factor = (0, 5, 15, 30, 3*(a+1)*(b+1))[policy] if a != b else 15
                        base = weights[i]*weights[j]
                        # The true rate includes excess mergers. Only accepted base
                        # rings join blocks in the common refinement.
                        du += base*factor*jump[true][k]
                        dw += base*15*jump[other][k]
                        dl += base*min(15, factor)*jump[fine][k]
                        forcing += base*abs(factor-15)*jump[true][k]
                    assert dw == 15*drift[other]
                    assert du+dw-2*dl <= 15*(u*u+w*w-2*l*l)+forcing
                    count += 1
    print(f"(88a) on {n} weighted atoms, all refining triples and 5 policies: {count} cases")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--section", help="1 through 21, numbered subsection, A, B, or lattice")
    args = parser.parse_args()
    manuscript = MANUSCRIPT.read_text(encoding="utf-8")
    if args.section:
        sys.stdout.reconfigure(encoding="utf-8")
        try:
            print(section(manuscript, args.section).rstrip())
        except ValueError as exc:
            parser.error(str(exc))
    else:
        if not __debug__:
            parser.error("Run checks without Python optimization so that assertions are enabled.")
        structure(manuscript)
        check_refinement((1, 3, 5, 8))
        check_refinement((1, 2, 3, 5, 11))
