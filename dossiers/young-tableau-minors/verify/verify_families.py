from itertools import product


def require(condition, message):
    if not condition:
        print(f"CHECK FAILED: {message}")
        raise SystemExit(1)


def ballot(word):
    balance = 0
    for letter in word:
        balance += 1 if letter == "1" else -1
        if balance < 0:
            return False
    return True


def ballot_words(length):
    return (
        word for letters in product("12", repeat=length)
        if ballot(word := "".join(letters))
    )


def from_word(word):
    return tuple(tuple(i for i, letter in enumerate(word, 1) if letter == row)
                 for row in "12" if row in word)


def to_word(tableau):
    letters = [""] * sum(map(len, tableau))
    for row, labels in enumerate(tableau, 1):
        for label in labels:
            letters[label - 1] = str(row)
    return "".join(letters)


def grid_delete(tableau, label):
    grid = [list(row) for row in tableau]
    row, column = next((r, c) for r, line in enumerate(grid)
                       for c, value in enumerate(line) if value == label)
    while True:
        neighbors = []
        if column + 1 < len(grid[row]):
            neighbors.append((grid[row][column + 1], row, column + 1))
        if row + 1 < len(grid) and column < len(grid[row + 1]):
            neighbors.append((grid[row + 1][column], row + 1, column))
        if not neighbors:
            grid[row].pop()
            break
        value, new_row, new_column = min(neighbors)
        grid[row][column] = value
        row, column = new_row, new_column
    return tuple(tuple(value - (value > label) for value in line)
                 for line in grid if line)


def word_delete(word, index):
    result = word[:index] + word[index + 1:]
    if word[index] == "2":
        return result
    excess = 0
    for i, letter in enumerate(word):
        excess += 1 if letter == "1" else -1
        if i > index and excess == 0:
            return result[:i - 1] + "1" + result[i:]
    return result


def grid_deck(word, k):
    decks = {from_word(word)}
    for size in range(len(word), len(word) - k, -1):
        decks = {grid_delete(card, label) for card in decks
                 for label in range(1, size + 1)}
    return {to_word(card) for card in decks}


def grow(tableau, label):
    for index in range(len(tableau)):
        if index == 0 or len(tableau[index]) < len(tableau[index - 1]):
            yield tableau[:index] + (tableau[index] + (label,),) + tableau[index + 1:]
    yield tableau + ((label,),)


def verify_local_rules():
    deletions = 0
    for length in range(1, 11):
        for word in ballot_words(length):
            tableau = from_word(word)
            for i in range(length):
                actual = to_word(grid_delete(tableau, i + 1))
                require(actual == word_delete(word, i), f"word rule for {word} at {i}")
                deletions += 1
    print(f"Two-row rule agrees with {deletions} literal grid deletions through n=10")

    tableaux = [()]
    checks = 0
    for size in range(1, 9):
        tableaux = [child for parent in tableaux for child in grow(parent, size)]
        if size < 2:
            continue
        for tableau in tableaux:
            prefix = grid_delete(tableau, size)
            expected = {grid_delete(prefix, a) for a in range(1, size)}
            observed = {grid_delete(grid_delete(tableau, a), size - 1)
                        for a in range(1, size + 1)}
            require(observed == expected, f"truncation identity at {tableau}")
            checks += 1
    print(f"One-step deck truncation agrees on all {checks} tableaux of sizes 2..8")


def subsequence(word, text):
    remaining = iter(text)
    return all(any(candidate == letter for candidate in remaining) for letter in word)


def seed_check():
    for length, text, expected_count in ((3, "1121", 3), (7, "11211212121", 35)):
        words = list(ballot_words(length))
        require(len(words) == expected_count, f"count for length {length}")
        for word in words:
            require(subsequence(word, text), f"{word} is absent from {text}")
        print(f"Seed {text} contains all {len(words)} length-{length} ballot words")


def collision(first, second, k, expected=None):
    require(first != second and len(first) == len(second)
            and ballot(first) and ballot(second), f"inputs {first} and {second}")
    deck = grid_deck(first, k)
    require(deck == grid_deck(second, k), f"distinct decks at k={k}, n={len(first)}")
    if expected is not None:
        require(deck == expected, f"unexpected card in classified deck at k={k}")
    return len(deck)


def verify_families():
    for k in range(3, 9):
        z = "1121" + "12" * (k - 3)
        count = collision("112212" + z, "121212" + z, k)
        print(f"Balanced-prefix family k={k} n={2 * k + 4} exact_cards={count}")

        first = "1" * k + "2" * k + "1" * (k - 1)
        second = "1" * k + "2" * (k - 1) + "1" * k
        listed = {"1" * (2 * k - 1)}
        listed.update("1" * p + "2" * q + "1" * (2 * k - 1 - p - q)
                      for p in range(1, k + 1) for q in range(1, p + 1)
                      if p + q <= 2 * k - 1)
        count = collision(first, second, k, listed)
        print(f"Three-run family k={k} n={3 * k - 1} exact_cards={count}")

        if k >= 6:
            z = "112112" + "12" * (k - 4) + "1"
            first, second = "112212" + z, "121212" + z
            require(all(tuple(map(len, from_word(word))) == (k + 4, k + 1)
                        for word in (first, second)), f"claimed shape at k={k}")
            count = collision(first, second, k)
            print(f"Conjecture counterexample k={k} n={2 * k + 5} "
                  f"shape=({k + 4},{k + 1}) exact_cards={count}")


if __name__ == "__main__":
    verify_local_rules()
    seed_check()
    verify_families()
    print("ALL CHECKS PASSED")
