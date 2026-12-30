"""Enumerate all labelled count allocations for the (3,5,5) obstruction."""
from itertools import product


def splits(n):
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                yield a, b, c, n-a-b-c


def efx(bundles, costs):
    for x, v in zip(bundles, costs):
        values = [sum(k*w for k, w in zip(y, v)) for y in bundles]
        own = sum(k*w for k, w in zip(x, v))
        for t in range(3):
            if x[t] and own-v[t] > min(values):
                return False
    return True


def main():
    for high, low, middle in [(20, 1, 7), (35, 2, 12)]:
        costs = [(high, low, middle)]*2 + [(high, middle, low)]*2
        count = 0
        for cols in product(splits(3), splits(5), splits(5)):
            bundles = list(zip(*cols))
            count += 1
            if efx(bundles, costs):
                raise ValueError((costs, bundles))
        if count != 20*56**2:
            raise ValueError(count)
        print(costs, count, "allocations, zero EFX")


if __name__ == "__main__":
    main()
