from bisect import bisect_left
from fractions import Fraction
from itertools import accumulate
from math import factorial
from pathlib import Path
import re
import subprocess
import sys

from check_math import main as check_math

HERE = Path(__file__).resolve().parent
APPENDICES = HERE.parent / "prove_work"
CORE = HERE / "exact_core.exe"
UNIT = 10**15
BLOCK_LOW = [(-12, -12), (-11, -13), (-13, -10), (-12, -13)]
BLOCK_HIGH = [(-32, -20), (-31, -22), (-30, -23), (-29, -24), (-34, -19), (-34, -18)]
DENSE_MULTIPLIERS = [
    (0, 0), (-10, -10), (-20, -20), (-25, -30), (-30, -25), (-30, -30),
    (10, 10), (20, 20), (-15, -20), (-20, -15), (-35, -35), (-40, -40), (-45, -45),
]


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def prose(name):
    return (APPENDICES / (name.removesuffix(".md") + ".md")).read_text(encoding="utf-8")


def marked_table(document, label):
    return document.split(f"<!-- {label} START -->", 1)[1].split(f"<!-- {label} END -->", 1)[0]


def integer_rows(document):
    return [tuple(map(int, row.split())) for row in document.splitlines()
            if re.fullmatch(r"    \d+(?: \d+)*", row)]


def midpoint_table(name):
    document = prose(name)
    result = []
    for inventory in ("One slot", "Two slots"):
        rows = integer_rows(document.split(f"**{inventory}**", 1)[1].split("\n\n", 2)[1])
        numbers = [number for row in rows for number in row]
        require(len(numbers) == 48, f"{name} {inventory} must have 48 coefficients")
        result.append(numbers)
    return list(zip(*result, strict=True))


def invoke(mode, header, rows, capture=False):
    payload = " ".join(map(str, header)) + "\n"
    payload += "\n".join(" ".join(map(str, row)) for row in rows) + "\n"
    result = subprocess.run([str(CORE), mode], input=payload, text=True,
                            stdout=subprocess.PIPE if capture else None, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)
    return result.stdout


def run_finite(n0, n1, grid, goal, goal_scale, table, cutoff_scale,
               anchor=0, multipliers=((0, 0),)):
    mode = "block" if anchor else "midpoint"
    invoke("finite", [n0, n1, grid, goal, goal_scale, mode, anchor,
                      cutoff_scale, len(table), len(multipliers)], table + list(multipliers))


def finite(task):
    if task == "bridge":
        rows = re.findall(r"^\| (\d+) \| (\d+) \| (\d+) \|$", prose("PROOF_DETAILS.md"), re.M)
        require([int(row[0]) for row in rows] == list(range(24)), "Appendix A knot indices")
        run_finite(2, 97, 100, 8391, 10000, [tuple(map(int, row[1:])) for row in rows], 1000)
    elif task in {"extended", "refined", "floor"}:
        table = midpoint_table("EXTENDED_CERTIFICATE")
        if task == "extended":
            run_finite(98, 2800, 200, 83718, 100000, table, 100000)
        elif task == "refined":
            run_finite(2801, 3300, 400, 837172, 10**6, table, 100000)
            run_finite(3301, 3330, 800, 837172, 10**6, table, 100000)
        else:
            run_finite(2801, 7971, 200, 837, 1000, table, 100000)
    elif task == "additional":
        table = midpoint_table("ADDITIONAL_PREFIX")
        run_finite(3331, 4213, 1600, 837172, 10**6, table, 100000)
        run_finite(4214, 4216, 16000, 837172, 10**6, table, 100000)
    elif task in {"block", "dense-prefix"}:
        document = marked_table(prose("BLOCK_PREFIX"), "BLOCK COEFFICIENTS")
        groups = re.split(r"\n\s*\n", document.strip("\n"))
        require(len(groups) == 2, "Appendix L coefficient groups")
        arrays = [[number for row in integer_rows(group) for number in row] for group in groups]
        require(all(len(row) == 150 for row in arrays), "Appendix L row length")
        ends = [5198 * (450 * index - index**2) // (2 * 150**2) for index in range(1, 151)]
        table = list(zip(ends, *arrays, strict=True))
        if task == "block":
            run_finite(4217, 5200, 16000, 837172, 10**6, table, 10**6, 5200, BLOCK_LOW)
            run_finite(5201, 5373, 16000, 837172, 10**6, table, 10**6, 5200, BLOCK_HIGH)
        else:
            run_finite(5374, 6200, 16000, 837149, 10**6, table, 10**6, 5200, BLOCK_HIGH)
    elif task in {"dense-9000", "dense-16000"}:
        anchor = int(task.split("-")[1])
        table = integer_rows(marked_table(prose("DENSE_POLICY"), f"POLICY {anchor}"))
        require(table[-1][0] == anchor - 2 and
                all(len(row) == 3 and 0 < min(row[1:]) <= max(row[1:]) <= 20 * 10**6 for row in table),
                f"Appendix P table at anchor {anchor}")
        n0, n1, goal, goal_scale = ((6201, 10000, 837149, 10**6) if anchor == 9000 else
                                  (10001, 17500, 8371482, 10**7))
        run_finite(n0, n1, 16000, goal, goal_scale, table, 10**6, anchor, DENSE_MULTIPLIERS)
    else:
        raise ValueError(task)


def taylor(argument, order):
    return sum((argument**k / factorial(k) for k in range(order + 1)), Fraction(0))


def floor(value):
    return value.numerator // value.denominator


def witness(task):
    if task == "dense":
        rows = integer_rows(marked_table(prose("DENSE_WITNESS"), "DENSE WITNESS"))
        drift = rows[0][0]
        pairs = rows[1:]
        require(len(pairs) == 115, "Appendix O witness count")
        rate_scale, value_scale = 10**6, 10**8
        steps, order, expected, goal = 2_000_000, 64, 1253972036488489, Fraction(8371482, 10**7)
    elif task == "bridge":
        pairs = [(int(s), int(u)) for _, u, s in
                 re.findall(r"^\| (\d+) \| (\d+) \| (\d+) \|$", prose("BRIDGE_DETAILS.md"), re.M)]
        require(len(pairs) == 8, "Appendix B witness count")
        drift, rate_scale, value_scale = 0, 10**5, 100
        steps, order, expected, goal = 10_000, 40, 8500600859900 * 1000, Fraction(8391, 10000)
    else:
        document = prose("EXTENDED_CERTIFICATE").split("## 3. Poisson upper witness")[1]
        pairs = [(int(s), int(u)) for s, u in re.findall(r"\((\d+),(\d+)\)", document)]
        require(len(pairs) == 57, "Appendix C/F witness count")
        drift, rate_scale, value_scale, order = 0, 10**6, 10**4, 48
        if task == "extended":
            steps, expected, goal = 60_000, 125830975416522228, Fraction(41859, 50000)
        else:
            steps, expected, goal = 2_000_000, 125830008380086265, Fraction(837172, 10**6)

    online = int(invoke("witness", [steps, rate_scale, value_scale, drift, len(pairs)], pairs, capture=True))
    if task != "bridge":
        require(online == expected, f"{task} online numerator {online} differs from {expected}")
    else:
        # Appendix B rounds on the coarser 10^12 scale.
        require(online <= expected, f"Appendix B finer-scale online numerator {online}")
    offline = Fraction(drift, value_scale)
    remaining = sum(rate for rate, _ in pairs)
    previous = 0
    for rate, value in pairs:
        intensity = Fraction(remaining, rate_scale)
        offline += Fraction(value - previous, value_scale) * (
            2 - (2 + intensity) * taylor(-intensity, order))
        previous = value
        remaining -= rate
    margin = goal * offline - Fraction(online, UNIT)
    require(0 < online and margin > 0, f"{task} Poisson witness upper ratio")
    print(f"PASS {task} Poisson witness online_upper={online}/{UNIT} "
          f"target={goal} certified_gap_floor_on_scale_10^15={floor(margin * UNIT)}")


def poisson_coverage():
    knots = midpoint_table("EXTENDED_CERTIFICATE")
    length, opportunity_rate, grid = 480, 12, 200
    block_mean = Fraction(opportunity_rate, length)
    probabilities = [taylor(-block_mean, 15) * block_mean**count / factorial(count)
                     for count in range(13)]
    tail = [sum(probabilities[m+1:], Fraction(0)) for m in range(13)]
    state = (0, UNIT)
    entries = []
    for block in range(length):
        knot_coordinate = Fraction((2 * block + 1) * 48, 2 * length) - Fraction(1, 2)
        knot_coordinate = min(max(knot_coordinate, 0), 47)
        index = floor(Fraction(knot_coordinate))
        right = min(index + 1, 47)
        fraction = knot_coordinate - index
        cutoffs = [(floor(Fraction(UNIT, 100000) * ((1 - fraction) * low + fraction * high)))
                   for low, high in zip(knots[index], knots[right], strict=True)]
        if block == length - 1:
            cutoffs = [12 * UNIT, 12 * UNIT]
        opportunity = [Fraction(q, opportunity_rate * UNIT) for q in cutoffs]
        state_after = [Fraction(0), Fraction(0)]
        visits = [Fraction(0), Fraction(0)]
        for probability, survival in zip(probabilities, tail, strict=True):
            for j in range(2):
                state_after[j] += probability * state[j]
                visits[j] += survival * state[j]
            state = (state[0] * (1 - opportunity[0]) + state[1] * opportunity[1],
                     state[1] * (1 - opportunity[1]))
        state = tuple(map(floor, state_after))
        entries.extend(zip(cutoffs, map(floor, visits), strict=True))

    entries.sort()
    cutoffs = [q for q, _ in entries]
    products = list(accumulate((q * count for q, count in entries), initial=0))
    masses = list(accumulate((count for _, count in entries), initial=0))

    def count_lower(index):
        x = index * (UNIT // grid)
        right = bisect_left(cutoffs, x)
        return Fraction(products[right] + (masses[-1] - masses[right]) * x,
                        opportunity_rate * UNIT**2)

    goal = Fraction(83707, 100000)
    require(count_lower(1) >= goal / grid, "Poisson origin coverage")
    require(count_lower(20 * grid) >= 2 * goal, "Poisson tail coverage")
    exp_step = floor(UNIT * taylor(Fraction(-1, grid), 15))
    exp_lower = UNIT
    for index in range(1, 20 * grid + 1):
        exp_lower = exp_lower * exp_step // UNIT
        benchmark_upper = 2 - Fraction(exp_lower, UNIT) * (2 + Fraction(index, grid))
        gap = count_lower(index) - goal * benchmark_upper
        require(gap >= Fraction(min(index + 1, grid), 8 * grid**3),
                f"Poisson chord margin at x={index}/{grid}")
    require(goal / (1 + Fraction(2, 3 * 7972)) >= Fraction(837, 1000),
            "Poisson transfer at n=7972")
    print("PASS Poisson coverage 83707/100000 on the full quantile axis and 0.837 transfer for n>=7972")


FINITE = ("bridge", "extended", "refined", "additional", "block", "dense-prefix",
          "dense-9000", "dense-16000", "floor")


def main(arguments):
    require(len(arguments) == 1, "expected one check name or all")
    test = arguments[0]
    if test in FINITE:
        finite(test)
    elif test == "poisson":
        poisson_coverage()
    elif test in ("witness-bridge", "witness-extended", "witness-refined", "witness-dense"):
        witness(test.split("-")[1])
    elif test == "all":
        check_math()
        for name in ("bridge", "extended", "refined", "dense"):
            witness(name)
        poisson_coverage()
        for name in FINITE:
            finite(name)
        print("ALL CHECKS PASSED")
    else:
        require(False, f"unknown test {test}")


if __name__ == "__main__":
    main(sys.argv[1:])

