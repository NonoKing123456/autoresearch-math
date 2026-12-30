"""Run with Python 3, no dependencies. All counts are for vertex sets."""
from itertools import combinations, product


ALPHABET = "0EPT"
X = dict(zip(ALPHABET, (0, 1, 0, 1)))
Y = dict(zip(ALPHABET, (0, 0, 1, 1)))
W = {a: X[a] + Y[a] for a in ALPHABET}
PENALTY = ((0, 0, 1, 1), (0, 0, 1, 1), (1, 1, 0, 1), (1, 2, 1, 3))
SLACK = (
    "1111", "1112", "1111", "1112",
    "1111", "1000", "1111", "1000",
    "2222", "2111", "0000", "1000",
    "2222", "3110", "1111", "3110",
)


def penalty(a, b):
    return PENALTY[ALPHABET.index(a)][ALPHABET.index(b)]


def pair(a, b):
    return ((a == 'P') * W[b] + (b == 'P') * W[a]
            - Y[a] * X[b] - Y[b] * X[a])


def slack(a, b, c):
    return (penalty(a, b) - penalty(b, c) + 1 + Y[c]
            - pair(b, c) - X[b] * W[a] * W[c])


def check_tables():
    for i, (a, b) in enumerate(product(ALPHABET, repeat=2)):
        initial = Y[a] + Y[b] - pair(a, b) - penalty(a, b)
        assert initial == int(a+b in ('ET', 'TT'))
        assert ''.join(str(slack(a, b, c)) for c in ALPHABET) == SLACK[i]
    print('All 16 initial values and 64 transition values agree.')


def graph(word):
    m = len(word) + 1
    edges = [(0, i) for i in range(1, m + 1)]
    n = m + 1
    for i, c in enumerate(word, 1):
        if X[c]:
            edges.append((i, i+1))
        if Y[c]:
            edges.extend(((i, n), (i+1, n)))
            n += 1
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def brute(adj):
    # A simple graph on four vertices with degrees 1,1,2,2 is a path.
    count = 0
    for i, j, k, l in combinations(range(len(adj)), 4):
        mask = (1 << i) | (1 << j) | (1 << k) | (1 << l)
        a = (adj[i] & mask).bit_count()
        if a not in (1, 2):
            continue
        b = (adj[j] & mask).bit_count()
        c = (adj[k] & mask).bit_count()
        d = (adj[l] & mask).bit_count()
        if b in (1, 2) and c in (1, 2) and d in (1, 2) and a+b+c+d == 6:
            count += 1
    return count


def extremal_words(length):
    if length == 2:
        # The equality classification in the proof starts at length three.
        return {'PP', '0P', 'P0', 'EP', 'PE', 'EE', '0T', 'T0', '0E', 'E0', '00'}
    return ({'P' * length} |
            {z + 'P' * (length-1) for z in '0E'} |
            {'P' * (length-1) + z for z in '0E'} |
            {'P' * i + 'TET' + 'P' * (length-3-i) for i in range(length-2)})


def check_words():
    for length in range(2, 8):
        hits = set()
        for letters in product(ALPHABET, repeat=length):
            word = ''.join(letters)
            adj = graph(word)
            n = len(adj)
            actual = brute(adj)
            k = sum(Y[a] for a in word)
            t = length - k
            f = sum(pair(a, b) for a, b in zip(word, word[1:]))
            f += sum(X[b] * W[a] * W[c] for a, b, c in zip(word, word[1:], word[2:]))
            assert actual == 2*(length-1)*k + f, word
            defect = (int(word[:2] in ('ET', 'TT')) + penalty(*word[-2:])
                      + sum(slack(*word[i:i+3]) for i in range(length-2)))
            bound = n*n//2 - 2*n
            assert bound-actual == t*t//2 - t + defect >= 0, word
            if actual == bound:
                hits.add(word)
        assert hits == extremal_words(length), hits ^ extremal_words(length)
        print(f'Length {length}: {4**length} words checked, {len(hits)} equality words.')


if __name__ == '__main__':
    check_tables()
    check_words()
