"""Checks for: E_seq[ n! * sum_x q(x)^2 ] = n! * nu^{*m}(id),  nu = lazy transposition step.

q is the law, for a FIXED sequence t_1..t_m, of t_1^e1 ... t_m^em with fair bits e.
Part 1: the identity, exact rational arithmetic over every sequence (small n, m).
Part 2: the character sum  S(n,M) = sum_{lam != (n)} d_lam^2 ((1+r_lam)/2)^M.
Part 3: how long a random sequence must be to contain every permutation (small n).
"""
import itertools
import math
import random
from fractions import Fraction


def compose(a, b):  # first a, then b
    return tuple(b[i] for i in a)


def transpositions(n):
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            p = list(range(n))
            p[i], p[j] = p[j], p[i]
            out.append(tuple(p))
    return out


def part1():
    for n, m in [(3, 1), (3, 4), (3, 6), (4, 3), (4, 4), (5, 3)]:
        T = transpositions(n)
        e = tuple(range(n))
        total = Fraction(0)
        for seq in itertools.product(T, repeat=m):
            q = {e: 1}
            for t in seq:
                new = dict(q)
                for x, w in q.items():
                    y = compose(x, t)
                    new[y] = new.get(y, 0) + w
                q = new
            total += Fraction(sum(w * w for w in q.values()), 4 ** m)
        lhs = total / len(T) ** m
        nu = {e: Fraction(1)}
        for _ in range(m):
            new = {}
            for x, w in nu.items():
                new[x] = new.get(x, 0) + w / 2
                for t in T:
                    y = compose(x, t)
                    new[y] = new.get(y, 0) + w / (2 * len(T))
            nu = new
        print(f"n={n} m={m}  E sum q^2 = {lhs}   nu^m(id) = {nu.get(e, 0)}   equal: {lhs == nu.get(e, 0)}")


def partitions(n, largest=None):
    largest = n if largest is None else largest
    if n == 0:
        yield ()
        return
    for k in range(min(n, largest), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def log_dim(lam, n):
    conj = [sum(1 for p in lam if p > j) for j in range(lam[0])]
    s = math.lgamma(n + 1)
    for i, row in enumerate(lam):
        for j in range(row):
            s -= math.log(row - j + conj[j] - i - 1)
    return s


def ratio(lam, n):  # chi_lam(transposition) / d_lam
    return sum(l * l - (2 * i + 1) * l for i, l in enumerate(lam)) / (n * (n - 1))


def part2():
    for n in [10, 20, 30, 40, 50]:
        data = [(2 * log_dim(l, n), ratio(l, n)) for l in partitions(n) if l != (n,)]
        row = []
        for c in [0, 1, 2, 4]:
            M = math.ceil(2 * n * math.log(n) + c * n)
            S = sum(math.exp(ld + M * math.log((1 + r) / 2)) for ld, r in data if r > -1 + 1e-12)
            B = sum(math.exp(ld - M * (1 - r) / 2) for ld, r in data)
            row.append(f"c={c}: S={S:.4g} (exp bound {B:.4g})")
        check = sum(math.exp(ld - math.lgamma(n + 1)) for ld, _ in data)
        print(f"n={n}  sum d^2/n! = {check + math.exp(-math.lgamma(n + 1)):.12f}  " + "  ".join(row))


def part3(trials=40, seed=1):
    rng = random.Random(seed)
    for n in [4, 5, 6, 7]:
        perms = list(itertools.permutations(range(n)))
        idx = {p: k for k, p in enumerate(perms)}
        T = transpositions(n)
        table = [[idx[compose(p, t)] for p in perms] for t in T]
        lengths = []
        for _ in range(trials):
            seen = bytearray(len(perms))
            seen[0] = 1
            members = [0]
            m = 0
            while len(members) < len(perms):
                tab = table[rng.randrange(len(T))]
                m += 1
                add = []
                for x in members:
                    y = tab[x]
                    if not seen[y]:
                        seen[y] = 1
                        add.append(y)
                members += add
            lengths.append(m)
        lengths.sort()
        print(f"n={n}  length to contain all of S_n: median {lengths[trials // 2]}, max {lengths[-1]}; "
              f"1.5 n ln n = {1.5 * n * math.log(n):.1f}, 4 n ln n = {4 * n * math.log(n):.1f}, "
              f"log2 n! = {math.log2(math.factorial(n)):.1f}")


if __name__ == "__main__":
    part1()
    part2()
    part3()
