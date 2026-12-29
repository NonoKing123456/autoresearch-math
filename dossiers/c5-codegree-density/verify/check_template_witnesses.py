def triple(a, b, c):
    return tuple(sorted((a, b, c)))


def check_cycle(name, word, permitted):
    windows = {
        triple(word[i], word[(i + 1) % 5], word[(i + 2) % 5]) for i in range(5)
    }
    missing = windows.difference(permitted)
    if missing:
        print(f"FAIL: {name}: missing windows {sorted(missing)}")
        raise SystemExit(1)
    print(f"{name}: {word}")


def main():
    check_cycle("No constant multiset", "aaaaa", {triple(*"aaa")})
    check_cycle("No opposing arcs", "aabab", {triple(*"aab"), triple(*"bba")})
    check_cycle("Completion avoids tail out-neighbours", "aabac", {triple(*"aab"), triple(*"aac"), triple(*"abc")})
    check_cycle("Completion avoids tail in-neighbours", "abacc", {triple(*"aab"), triple(*"cca"), triple(*"abc")})
    check_cycle("Completion avoids head out-neighbours", "aabcb", {triple(*"aab"), triple(*"bbc"), triple(*"abc")})
    check_cycle(
        "An arc has no common neutral label at equality",
        "abxyx",
        {triple(*"abx"), triple(*"bxy"), triple(*"xxy"), triple(*"axy")},
    )
    check_cycle(
        "No permitted triple inside one equality block",
        "abcas",
        {triple(*"abc"), triple(*"acs"), triple(*"aas"), triple(*"abs")},
    )
    print("Weighted template: 7 forbidden-word witnesses checked")


if __name__ == "__main__":
    main()
