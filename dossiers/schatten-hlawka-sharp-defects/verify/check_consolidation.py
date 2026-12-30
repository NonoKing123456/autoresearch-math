"""Reproduce the review sections and test the new comparisons.

Run with Python 3.10+ and NumPy. With -S, run just the standard library tests.
Use --split after editing the master to regenerate the round-six review copies.
All mathematical conclusions in the manuscript are independent of these checks.
"""

from cmath import exp as cexp
from hashlib import sha256
from math import isclose, pi, prod
from pathlib import Path
from random import Random
import re
import sys

BASE = Path(__file__).resolve().parents[1]


def sections():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    archive = BASE / "round_1" / "merged_sections"
    old = sorted(archive.glob("[0-9][0-9]_*.md"))
    assert len(old) == 12
    archived = b"".join(f.read_bytes() for f in old)
    assert sha256(archived).hexdigest() == "c934d261a3ef10f62cb28c7678c98e7f7b02bb8b93b27dbfe405acb731ada6b3"
    previous = sorted((BASE / "round_2" / "merged_sections").glob("[0-9][0-9]_*.md"))
    assert len(previous) == 14
    assert sha256(b"".join(f.read_bytes() for f in previous)).hexdigest() == (
        "8ec8da172169ce0457e120870f45171acef77f5a57f5803fdec54fdd1ff81365"
    )
    previous = sorted((BASE / "round_3" / "merged_sections").glob("[0-9][0-9]_*.md"))
    assert len(previous) == 23
    assert sha256(b"".join(f.read_bytes() for f in previous)).hexdigest() == (
        "bfffeb599111ed0ec47b6c0a1d5358593299c3c6a944781976f617385f728e66"
    )
    previous = sorted((BASE / "round_4" / "merged_sections").glob("[0-9][0-9]_*.md"))
    assert len(previous) == 29
    assert sha256(b"".join(f.read_bytes() for f in previous)).hexdigest() == (
        "144cab66515519e6fad1390e4febbd2350c32347f70537f2a7a4d6d4f5433c37"
    )
    previous = sorted((BASE / "round_5" / "merged_sections").glob("[0-9][0-9]_*.md"))
    assert len(previous) == 37
    assert sha256(b"".join(f.read_bytes() for f in previous)).hexdigest() == (
        "17965d2a7beb5063eca4482475510e5b37908d5b9ca396929ea09b8f4b4deec3"
    )
    expected = ["A", "B", "B'", "C", "D", "E", "F", "G", "H", "M", "R", "U", "1.2a", "1.2b"]
    main_counts = (10, 6, 13, 3, 7, 7, 5, 6, 7, 10, 6, 7, 6, 29, 5, 5, 8, 6, 8, 7)
    for prefix, counts in [("", main_counts), ("U", (3, 8, 5, 2, 9, 10, 5, 3))]:
        for chapter, last in enumerate(counts, 1):
            expected.extend(f"{prefix}{chapter}.{n}" for n in range(1, last+1))
    for chapter, last in [("S", 7), ("T", 22), ("N", 6)]:
        expected.extend(f"{chapter}.{n}" for n in range(1, last+1))
    cuts = [
        ("statements", "# Sharp two-column"),
        ("first_order", "### Stability with two columns"),
        ("profiles", "### Prescribed norms and the global stability problem"),
        ("duality", "## 2. Duality"),
        ("collapse", "## 3. First-order geometry"),
        ("variance", "### The limiting affine"),
        ("orientation", "## 4. First-order equality"),
        ("slice", "## 5. Singular frames"),
        ("coefficients", "## 6. The smooth quotient"),
        ("convexity", "## 7. Uniform convexity"),
        ("boundaries", "## 8. Identification"),
        ("stationarity", "### 8.2. The two-parameter"),
        ("expansion", "### 8.4. Higher orders"),
        ("stability", "## 9. Rigidity"),
        ("hessian", "### Rank in the full ambient"),
        ("metric", "### The sharp constants in the original metric"),
        ("fractions", "## 10. All positive fractions"),
        ("distance", "### Distance to the two limiting orbits"),
        ("correction", "## 11. The first correction"),
        ("weights", "## 12. Prescribed norms at finite exponents"),
        ("weight_minimum", "### Uniform minimization and dependence"),
        ("thresholds", "## 13. Two thresholds"),
        ("measured_shapes", "## 14. A variational bound"),
        ("entropy", "### Entropy and the measured lower bound"),
        ("first_order_threshold", "## 15. First-order equality"),
        ("optimal_threshold", "## 16. The threshold"),
        ("moving_weights", "## 17. Exact orbits"),
        ("inverse", "## 18. Inverse formulas"),
        ("curvature", "## 19. Curvature"),
        ("orbit_dependence", "### Dependence on weights and a common power range"),
        ("collapse_of_side", "## 20. Collapse of one side"),
        ("four_tests", "# Part II. Four dual tests"),
        ("missing_contact", "## U2. Tail estimates"),
        ("relative_estimates", "## U3. First-order"),
        ("overlap", "## U4. Overlap"),
        ("signed_tests", "## U5. Signed"),
        ("recovery", "## U6. Recovery"),
        ("orthogonalization", "## U7. From dual"),
        ("common_bases", "### From the four tests to a common"),
        ("size_threshold", "## U8. Which sizes"),
        ("scalar", "# Appendix S."),
        ("second_term", "# Appendix T."),
        ("geometry", "### Recovering the variance"),
        ("phases", "### The three phases"),
        ("polar", "### Entering the neighborhood"),
        ("auxiliary", "# Appendix N."),
        ("transport", "### A trace bound for compressed tails"),
    ]
    review_document("MASTER_PROOF.md", "merged_sections", expected, cuts)
    review_document("SUPPLEMENT.md", "supplement_sections", [str(i) for i in range(1, 14)], [
        ("endpoint", "# Supplement."),
        ("bands", "### Approximating the spectral bands"),
        ("localization", "### Summing the two-sided errors"),
        ("transfer", "#### Bounds for (7)"),
    ])


def review_document(name, folder, expected, cuts):
    raw = (BASE / name).read_bytes()
    text = raw.decode("utf-8")
    assert "\ufffd" not in text
    assert all(row.count("$") % 2 == 0 for row in text.splitlines())
    assert text.count(r"\[") == text.count(r"\]")
    for eq in re.findall(r"\\\[.*?\\\]|\$[^\n$]*\$", text, flags=re.S):
        assert eq.count("{") == eq.count("}"), eq
        assert eq.count(r"\begin{") == eq.count(r"\end{"), eq
    tags = re.findall(r"\\tag\{(.*?)\}", text)
    assert sorted(tags) == sorted(expected), (set(tags) ^ set(expected), tags)
    if name == "MASTER_PROOF.md":
        assert "SUPPLEMENT.md" in text
        refs = set(re.findall(r"\(((?:U?\d+|[A-Z])\.\d+[a-z]?|[A-HMRU]'?)\)", text))
        assert refs == set(expected), refs ^ set(expected)
        assert [int(x) for x in re.findall(r"(?m)^## (\d+)\.", text)] == list(range(1, 21))
        assert [int(x) for x in re.findall(r"(?m)^## U(\d+)\.", text)] == list(range(1, 9))
        assert re.findall(r"(?m)^# Appendix (\w)\.", text) == ["S", "T", "N"]
        assert all(text.index(marker) < text.index("# Part II.") for marker in
                   ("**Theorem A (", "**Theorem B (", "**Theorem C (", "**Theorem D (",
                    "**Theorem E (", "**Theorem F (", "**Theorem G (", "**Theorem H (",
                    "**Theorem I (", "**Theorem J ("))
        sentence = text.split("**Theorem E (")[1].split(r"\tag{1.7}")[0].split("\n\n")[-1]
        assert "fixed compact subset of the open simplex" in sentence
        assert r"J_p/l-\Gamma(w)\to0" in sentence
        for start, end in [("## U2.", "## U3."), (r"\tag{U3.2}", "### Quantitative rigidity"),
                           ("# Appendix S.", "### The cyclic triple")]:
            section = text.split(start, 1)[1].split(end, 1)[0]
            assert "trace-endpoint-and-rate-agent18.md" in section
        assert text.index("# Part II.") < text.index("**Theorem V (") < text.index("# Appendix S.")
        abstract = text.split("# Part I.")[0]
        assert "determined by (A)" in abstract and "$L>0$" in abstract
        edge = text.split("### 8.1.")[1].split("### 8.2.")[0]
        assert all(anchor in edge for anchor in (
            "Eriksson, Theorem 5.1(3)", r"k\equiv-(i-1)\pmod 3",
            r",0\right)E", r"\sqrt3\,E\,T_i", "ordinary transpose"))
        assert "not independently verified" in text and "marked **Open**" in text
        for eq in re.findall(r"\\\[(.*?)\\\]", text, flags=re.S):
            assert "$" not in eq
            if r"\tag" in eq:
                assert eq.rfind(r"\end") < eq.index(r"\tag")
        envs = []
        for action, env in re.findall(r"\\(begin|end)\{([a-zA-Z*]+)\}", text):
            if action == "begin":
                envs.append(env)
            else:
                assert envs.pop() == env
        assert not envs
        prose = re.sub(r"\\\[.*?\\\]|\$[^\n$]*\$", "", text, flags=re.S)
        assert all(row.count("(") == row.count(")") for row in prose.splitlines())
        for token in ("quartic-stability", "haagerup-sharp-disjointization", "2609.28440",
                      "f64978a", "Eriksson's Theorem 2.1", "23444667", "23999268",
                      "SKETCH_ACCEPTED", "dual-center dependency"):
            assert token in text, token
    root = BASE / ("round_6" if name == "MASTER_PROOF.md" else "round_2") / folder
    assert all(raw.count(marker.encode()) == 1 for _, marker in cuts)
    start = [raw.index(marker.encode()) for _, marker in cuts] + [len(raw)]
    assert start[0] == 0 and start == sorted(set(start))
    regenerate = "--split" in sys.argv and name == "MASTER_PROOF.md"
    if regenerate:
        root.mkdir(exist_ok=True)
    index = [f"# Review copies of [{name}](../../{name})", "",
             "Concatenating the numbered files in order reproduces the source byte for byte.", "",
             f"Source SHA-256 `{sha256(raw).hexdigest()}`", "",
             "| Section | Lines | Bytes |", "|---|---:|---:|"]
    for i, (name, _) in enumerate(cuts):
        part = raw[start[i]:start[i+1]]
        file = root / f"{i+1:02d}_{name}.md"
        if regenerate or root.parent.name == "round_6":
            assert len(part) <= 16_384, (name, len(part))
        line = 1+raw[:start[i]].count(b"\n")
        last = line+len(part.splitlines())-1
        index.append(f"| [{name}]({file.name}) | {line}–{last} | {len(part)} |")
        if regenerate:
            file.write_bytes(part)
        assert file.read_bytes() == part
    index = ("\n".join(index)+"\n").encode()
    if regenerate:
        (root / "README.md").write_bytes(index)
    assert (root / "README.md").read_bytes() == index
    copies = sorted(root.glob("[0-9][0-9]_*.md"))
    assert len(copies) == len(cuts) and b"".join(f.read_bytes() for f in copies) == raw
    print(len(raw), "bytes,", len(tags), "tags,", len(cuts), "lossless sections verified")


def geometry():
    # Unit slopes on a circle with prescribed common intersection coordinates.
    rng = Random(8783)
    for k in range(2001):
        phi = [2*pi*i/3 for i in range(3)] if k == 0 else [2*pi*rng.random() for _ in range(3)]
        h = [cexp(1j*t) for t in phi]
        radius = 2**0.5 if k == 0 else 10**rng.uniform(-1, 1)
        z = [radius*(x-h[0]) for x in h]
        # f_i(z) = b_i + z h_i.
        b = [0j, z[2]*(h[0]-h[1]), z[1]*(h[0]-h[2])]
        w = [1]*3 if k == 0 else [10**rng.uniform(-3, 0) for _ in range(3)]
        w = [u/sum(w) for u in w]
        a = [abs(z[i-2]-z[i-1])**2 for i in range(3)]
        W = [a[i]/w[i] for i in range(3)]
        x = sum(u*y for u,y in zip(W,z))/sum(W)
        v = 0.
        for i in range(3):
            j, m = i-2, i-1
            assert abs(b[j]-b[m]+z[i]*(h[j]-h[m])) < 2e-13
            v += w[j]*w[m]*abs(b[j]-b[m]+x*(h[j]-h[m]))**2
        formula = prod(a)/(radius**2*sum(W))
        assert isclose(v, formula, abs_tol=1e-13, rel_tol=5e-10)
        assert v <= sum(u*y for u,y in zip(w,a))/3 + 1e-12
        if k == 0:
            assert isclose(v, 2) and all(isclose(y, 6) for y in a)
    print("2001 three-point minima and inequalities passed, including equilateral equality")


def matrices(np):
    rng = np.random.default_rng(12825)

    def spectrum(A):
        x, P = np.linalg.eigh(A)
        return x.clip(min=0), P

    def create(n):
        U, _ = np.linalg.qr(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))
        x = 10.**rng.uniform(-9, 0, n)
        x[rng.random(n) < .25] = 0.
        return (U*x) @ U.conj().T

    def overlap(A, B, th):
        x, P = A
        y, Q = B
        mu = abs(P.conj().T @ Q)**2
        lo = np.minimum(x[:,None],y)
        hi = np.maximum(x[:,None],y)
        rat = np.divide(lo,hi,out=np.zeros_like(lo),where=hi>0)
        # h/θ via positive terms to avoid cancellation for tiny eigenvalues.
        h = (1+rat)*np.expm1(th*np.log1p(rat)) - rat*np.expm1(th*np.log(np.where(rat>0,rat,1)))
        return (lo**(1+th)*mu).sum(), (hi**(1+th)*h*mu).sum()/th

    for k in range(1200):
        n = 2+k%7
        P, U, V = [create(n) for _ in range(3)]
        if k % 3 == 0:
            # Close high lines, with P in the weak direction of U+V.
            u, v = np.eye(n)[:2]
            w = u+10.**rng.uniform(-6,-.1)*1j*v
            U = np.outer(u,u)
            V = np.outer(w,w.conj())
            P = 10.**rng.uniform(-8,3)*np.outer(v,v)
        P, U, V, W = map(spectrum,(P,U,V,U+V))
        th = rng.choice([.5,.1,.001,1.e-7])
        R = rng.choice([2,4,8,32,128])
        mp, jp = overlap(P,W,th)
        mu, ju = overlap(P,U,th)
        mv, jv = overlap(P,V,th)
        uv, _ = overlap(U,V,th)
        penalty = R**(-1-th)*uv
        assert mp <= 128*(R*(mu+mv)+penalty)+1e-10
        assert jp <= 64*R*(ju+jv)+8*penalty+1e-10
    print("1200 complex positive-sum trials passed for m and J/θ")

    for p in (2048, 32768, 524288):
        x, d = p**-.5, 1-np.log(p)/p
        A, B, C = 1-(1+d)*x*x, (1+d)*x*(1-x*x)**.5, d-(1+d)*x*x
        X = [np.array([[A,-B*z.conjugate()],[B*z.conjugate(),C*z]])
             for z in [cexp(2j*pi*i/3) for i in range(3)]]
        single = (1+d**p)**(1/p)
        L = 1-A/single
        u, v = [], []
        for i in range(3):
            left, sv, right = np.linalg.svd(X[i-1]+X[i-2])
            u.append(left[:,0])
            v.append(right[0,:].conj())
            assert sv[1]/sv[0] < .75
        for lines in (u,v):
            for i in range(3):
                angle = (1-abs(np.vdot(lines[i-1], lines[i-2]))**2)/L
                assert abs(angle-6) < 60*np.log(p)/p
        print(f"p={p}, witness, squared sine / L = {angle:.9f}")


if __name__ == "__main__":
    sections()
    geometry()
    if not sys.flags.no_site:
        import numpy
        matrices(numpy)
