"""Gates on neighbouring sites of a line: which words can optional exchanges reach?

Exact reachable sets by enumeration, against three descriptions:
  two letters   the particles of y lie between those of the two greedy runs (always left, always right)
  sorted input  y is reachable iff every thresholding of the word is (each a two-letter question)
  any input     the same thresholding test (checked separately, it need not hold)
"""
import itertools
import random
import unittest


def reachable(x, bonds):
    words = {x}
    for s in bonds:
        words |= {w[:s] + (w[s + 1], w[s]) + w[s + 2:] for w in words}
    return words


def greedy(bits, bonds, right):
    bits = list(bits)
    for s in bonds:
        pair = (bits[s], bits[s + 1])
        if pair == ((1, 0) if right else (0, 1)):
            bits[s], bits[s + 1] = pair[1], pair[0]
    return tuple(bits)


def positions(bits):
    return [i for i, b in enumerate(bits) if b]


def in_box(x, y, bonds):
    low, high = positions(greedy(x, bonds, False)), positions(greedy(x, bonds, True))
    here = positions(y)
    return len(here) == len(low) and all(a <= b <= c for a, b, c in zip(low, here, high))


def thresholds_reachable(x, y, bonds):
    return sorted(x) == sorted(y) and all(
        in_box(tuple(int(v >= c) for v in x), tuple(int(v >= c) for v in y), bonds) for c in set(x))


def circuit(rng, n):
    return [rng.randrange(n - 1) for _ in range(rng.randint(0, 3 * n))]


class Line(unittest.TestCase):
    def test_two_letters_box(self):
        rng = random.Random(1)
        for _ in range(3000):
            n = rng.randint(2, 9)
            x = tuple(rng.randrange(2) for _ in range(n))
            bonds = circuit(rng, n)
            got = reachable(x, bonds)
            box = {y for y in set(itertools.permutations(x)) if in_box(x, y, bonds)}
            self.assertEqual(got, box, (x, bonds))

    def test_sorted_input_many_letters(self):
        rng = random.Random(2)
        for _ in range(1500):
            n = rng.randint(2, 6)
            x = tuple(sorted(rng.randrange(n) for _ in range(n)))
            bonds = circuit(rng, n)
            want = {y for y in set(itertools.permutations(x)) if thresholds_reachable(x, y, bonds)}
            self.assertEqual(reachable(x, bonds), want, (x, bonds))


    def test_fewest_exchanges(self):
        rng = random.Random(4)
        for _ in range(1500):
            n = rng.randint(2, 9)
            x = tuple(rng.randrange(2) for _ in range(n))
            least = {x: 0}
            for s in circuit(rng, n):
                for w, d in list(least.items()):
                    v = w[:s] + (w[s + 1], w[s]) + w[s + 2:]
                    if v != w and d + 1 < least.get(v, d + 2):
                        least[v] = d + 1
            for y, d in least.items():
                self.assertEqual(d, sum(abs(a - b) for a, b in zip(positions(x), positions(y))))


def unsorted_counterexample(seed=3, tries=20000):
    rng = random.Random(seed)
    for _ in range(tries):
        n = rng.randint(3, 5)
        x = tuple(rng.randrange(3) for _ in range(n))
        bonds = circuit(rng, n)
        want = {y for y in set(itertools.permutations(x)) if thresholds_reachable(x, y, bonds)}
        got = reachable(x, bonds)
        if got != want:
            return x, bonds, sorted(want - got)[0]
    return None


if __name__ == "__main__":
    print("unsorted input, three letters:", unsorted_counterexample())
    unittest.main()
