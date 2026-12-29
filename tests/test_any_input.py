"""One run of the circuit decides reachability on a line, for any letters and any input.

A gate on bond s may exchange positions s and s+1 or leave them. The claim: y is reachable from x exactly when
the order-preserving matching of equal letters lies below the run that always exchanges towards disorder, in
Bruhat order. On a ring the same holds with one integer offset per letter.
"""
import itertools
import random
import unittest
from bisect import bisect_left, insort


def disordering_run(n, gates):
    d = list(range(n))
    for s in gates:
        if d[s] < d[s + 1]:
            d[s], d[s + 1] = d[s + 1], d[s]
    return d


def matching(x, y):
    """u[target] = source, equal letters kept in order."""
    u = [None] * len(x)
    sources = {}
    for a, c in enumerate(x):
        sources.setdefault(c, []).append(a)
    for p, c in enumerate(y):
        u[p] = sources[c].pop(0)
    return u


def below(u, w):
    seen_u, seen_w = [], []
    for a, b in zip(u, w):
        insort(seen_u, a)
        insort(seen_w, b)
        if any(s > t for s, t in zip(seen_u, seen_w)):
            return False
    return True


def inversions(u):
    return sum(u[i] > u[j] for i in range(len(u)) for j in range(i + 1, len(u)))


def fewest_exchanges(x, gates, ring=False):
    n = len(x)
    least = {tuple(x): 0}
    for s in gates:
        t = (s + 1) % n if ring else s + 1
        for w, d in list(least.items()):
            v = list(w)
            v[s], v[t] = v[t], v[s]
            v = tuple(v)
            if v != w and d + 1 < least.get(v, d + 2):
                least[v] = d + 1
    return least


# ---- ring: affine permutations, window d[0..n-1] with d(p + n) = d(p) + n ----

def ring_run(n, gates):
    d = list(range(n))
    for s in gates:
        if s < n - 1:
            if d[s] < d[s + 1]:
                d[s], d[s + 1] = d[s + 1], d[s]
        else:
            last, first = d[n - 1], d[0] + n
            if last < first:
                d[n - 1], d[0] = first, last - n
    return d


def ring_below(u, w):
    n = len(u)

    def at(window, p):
        return window[p % n] + n * (p // n)

    reach = max(max(abs(window[p] - p) for p in range(n)) for window in (u, w))
    for i in range(n):
        for j in range(i - reach, i + reach + 2):
            span = range(j - reach, i + 1)
            if sum(at(u, p) >= j for p in span) > sum(at(w, p) >= j for p in span):
                return False
    return True


def ring_candidates(x, y, limit):
    """Affine permutations that match equal letters in order: one offset per letter, total displacement zero."""
    n = len(x)
    letters = sorted(set(x))
    source = {c: [a for a in range(n) if x[a] == c] for c in letters}
    target = {c: [p for p in range(n) if y[p] == c] for c in letters}
    for offsets in itertools.product(range(-limit, limit + 1), repeat=len(letters)):
        u = [None] * n
        for c, k in zip(letters, offsets):
            size = len(source[c])
            for j, p in enumerate(target[c]):
                turns, index = divmod(j + k, size)
                u[p] = source[c][index] + n * turns
        if sum(u) == n * (n - 1) // 2:
            yield u


class AnyInput(unittest.TestCase):
    def test_line(self):
        rng = random.Random(7)
        for _ in range(4000):
            n = rng.randint(2, 6)
            x = tuple(rng.randrange(rng.randint(1, n)) for _ in range(n))
            gates = [rng.randrange(n - 1) for _ in range(rng.randint(0, 3 * n))]
            least = fewest_exchanges(x, gates)
            top = disordering_run(n, gates)
            for y in set(itertools.permutations(x)):
                u = matching(x, y)
                self.assertEqual(y in least, below(u, top), (x, gates, y))
                if y in least:
                    self.assertEqual(least[y], inversions(u), (x, gates, y))

    def test_ring(self):
        rng = random.Random(8)
        for _ in range(500):
            n = rng.randint(3, 5)
            x = tuple(rng.randrange(rng.randint(1, 3)) for _ in range(n))
            gates = [rng.randrange(n) for _ in range(rng.randint(0, 2 * n))]
            least = fewest_exchanges(x, gates, ring=True)
            top = ring_run(n, gates)
            limit = len(gates) // 2 + 2
            for y in set(itertools.permutations(x)):
                got = any(ring_below(u, top) for u in ring_candidates(x, y, limit))
                self.assertEqual(y in least, got, (x, gates, y))

    def test_ring_offsets_are_not_m_convex(self):
        x, y = (1, 2, 3, 4, 0), (0, 1, 3, 2, 4)
        gates = [4, 4, 1, 1, 0, 1, 3, 1, 0, 3, 2, 0, 1, 0, 0, 4, 3, 3, 1, 1, 4, 3]
        top = ring_run(5, gates)
        found = set()
        for offsets in itertools.product(range(-3, 4), repeat=5):
            if sum(offsets):
                continue
            u = [None] * 5
            for c, k in enumerate(offsets):
                u[y.index(c)] = x.index(c) + 5 * k
            if ring_below(u, top):
                found.add(offsets)
        self.assertEqual(found, {(-2, 1, 1, 0, 0), (-1, 0, 0, 0, 1), (-1, 0, 1, 0, 0), (-1, 1, 0, 0, 0), (0, 0, 0, 0, 0)})
        k, h = (-1, 0, 0, 0, 1), (-2, 1, 1, 0, 0)
        for d in (1, 2):                      # exchange axiom: k - e0 + ed and h + e0 - ed
            a, b = list(k), list(h)
            a[0] -= 1
            a[d] += 1
            b[0] += 1
            b[d] -= 1
            self.assertFalse(tuple(a) in found and tuple(b) in found)

    def test_labels_and_letters_on_any_pairs(self):
        rng = random.Random(9)

        def reach(word, gates):
            seen = {tuple(word)}
            for i, j in gates:
                for w in list(seen):
                    v = list(w)
                    v[i], v[j] = v[j], v[i]
                    seen.add(tuple(v))
            return seen

        for _ in range(600):
            n = rng.randint(2, 5)
            x = tuple(rng.randrange(3) for _ in range(n))
            gates = [tuple(rng.sample(range(n), 2)) for _ in range(rng.randint(0, 2 * n))]
            words = reach(x, gates)
            labelled = [(c, a) for a, c in enumerate(x)]
            for y in set(itertools.permutations(x)):
                sorting = []
                for c in set(y):
                    sites = [p for p in range(n) if y[p] == c]
                    for last in range(len(sites) - 1, 0, -1):
                        sorting += [(sites[k], sites[k + 1]) for k in range(last)]
                sources = {c: [a for a in range(n) if x[a] == c] for c in set(x)}
                target = tuple((c, sources[c].pop(0)) for c in y)
                self.assertEqual(y in words, target in reach(labelled, gates + sorting), (x, gates, y))

if __name__ == "__main__":
    unittest.main()
