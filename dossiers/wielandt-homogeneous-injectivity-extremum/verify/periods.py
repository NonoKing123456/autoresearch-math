"""Direct finite-set evaluation of the ordered-image process on coordinate maps."""
from itertools import product


def fail(*info):
    print("FAILED", *info)
    raise SystemExit(1)


def action(cols):
    # The bits of a state specify exactly which basis vectors span it.
    table = [0]
    for col in cols:
        table += [mask | col for mask in table]
    return table


def check(n, full, a, b):
    state = full
    first = {}
    letters = []
    states = []
    maps = (a, b)
    while state not in first:
        first[state] = len(letters)
        states.append(state)
        choice = 0 if a[state] else 1
        letters.append(choice)
        state = maps[choice][state]
        if state == 0:
            fail("dead state", n, a, b)
    t = first[state]
    cycle = letters[t:]
    q = next(k for k in range(1, len(cycle) + 1)
             if cycle == cycle[k:] + cycle[:k])
    while t and letters[t - 1] == letters[t - 1 + q]:
        t -= 1
    block = [maps[c] for c in letters[t:t+q]]

    def period(z):
        for f in block:
            z = f[z]
        return z

    # Directly form all phase-zero images until a repeated state.
    orbit = set()
    w = 0
    z = states[t]
    while z not in orbit:
        orbit.add(z)
        w |= z
        z = period(z)
    stable = w
    for _ in range(n):
        stable = period(stable)
    if not stable or period(stable) != stable:
        fail("stable image", n, a, b, t, q)
    h = stable.bit_count()
    e = n - q*h
    if e < t:
        fail("dimension", n, a, b, t, q, h)
    phases = 0
    phase = stable
    for f in block:
        if phases & phase or phase.bit_count() != h:
            fail("phase overlap", n, a, b, t, q, h)
        phases |= phase
        phase = f[phase]

    for length in range(e+q):
        if (w & ~stable) == 0:
            return int(length > 0 and length == e+q-1), int(length > e)
        f = block[length % q]
        w, stable = f[w], f[stable]
    fail("entry bound", n, a, b, t, q, h)


def main():
    for n in range(1, 5):
        full = (1 << n) - 1
        columns = [0] + [1 << i for i in range(n)]
        choices = [(i, j) for i in columns for j in columns if i or j]
        maps = {cols: action(cols) for cols in product(columns, repeat=n)}
        count = tight = beyond_e = 0
        for pairs in product(choices, repeat=n):
            left, right = zip(*pairs)
            hits, extra = check(n, full, maps[left], maps[right])
            count += 1
            tight += hits
            beyond_e += extra
        if count != ((n+1)**2 - 1)**n:
            fail("enumeration", n, count)
        print(f"n={n} ordered pairs={count} positive tight entries={tight} entries beyond e={beyond_e}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
