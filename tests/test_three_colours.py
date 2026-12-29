"""Three colours: disjoint paths, the exchange circuit built from them, and its amplitude.

Instances are small acyclic digraphs with three demand classes and G+H Eulerian. For each one the three
answers must agree: arc-disjoint paths exist; the letter word y is reachable from x by optional swaps;
the amplitude <y|C|x> of the circuit of gates (2^m + i SWAP), computed in exact integer arithmetic, is
not zero.
"""
import itertools
import random
import unittest


def instance(rng, vertices=6, arcs_max=10):
    """A random DAG with three demands; degrees are balanced by construction, feasibility is not."""
    while True:
        paths = []
        for colour in range(3):
            for _ in range(rng.choice((1, 1, 2))):
                route = sorted(rng.sample(range(vertices), rng.randint(2, 4)))
                paths.append((colour, route))
        ends = {}
        for colour, route in paths:
            ends.setdefault(colour, (route[0], route[-1]))
        paths = [(c, [ends[c][0]] + [v for v in r if ends[c][0] < v < ends[c][1]] + [ends[c][1]])
                 for c, r in paths]
        arcs = [(u, v) for _, r in paths for u, v in zip(r, r[1:])]
        if len(arcs) > arcs_max:
            continue
        for _ in range(rng.randint(0, 16)):         # rewire heads: keeps degrees, may kill the paths
            i, j = rng.sample(range(len(arcs)), 2)
            (a, b), (c, d) = arcs[i], arcs[j]
            if a < d and c < b:
                arcs[i], arcs[j] = (a, d), (c, b)
        demands = [(c, ends[c][0], ends[c][1]) for c, _ in paths]
        return vertices, arcs, demands


def disjoint_paths_exist(vertices, arcs, demands):
    """Colour every arc; each colour must be a flow from its source to its sink."""
    need = [[0] * 3 for _ in range(vertices)]
    for c, s, t in demands:
        need[s][c] += 1
        need[t][c] -= 1
    for colouring in itertools.product(range(3), repeat=len(arcs)):
        excess = [[0] * 3 for _ in range(vertices)]
        for (u, v), c in zip(arcs, colouring):
            excess[u][c] += 1
            excess[v][c] -= 1
        if excess == need:
            return True
    return False


def circuit(vertices, arcs, demands):
    """Qutrit wires, gates as pairs of wires, input word x and output word y."""
    on_arc, gates, x, y = {}, [], [], {}
    for v in range(vertices):
        wires = [on_arc[k] for k, (_, head) in enumerate(arcs) if head == v]
        for c, s, _ in demands:
            if s == v:
                wires.append(len(x))
                x.append(c)
        for top in range(len(wires) - 1, 0, -1):     # a network that realises every permutation
            for i in range(top):
                gates.append((wires[i], wires[i + 1]))
        out = [k for k, (tail, _) in enumerate(arcs) if tail == v]
        for k, w in zip(out, wires):
            on_arc[k] = w
        retired = wires[len(out):]
        ending = [c for c, _, t in demands if t == v]
        assert len(retired) == len(ending)
        y.update(zip(retired, ending))
    return len(x), gates, tuple(x), tuple(y[w] for w in range(len(x)))


def amplitude(gates, x, y):
    """Exact Gaussian integer <y| prod (2^m + i SWAP) |x>."""
    big = 2 ** len(gates)
    state = {x: (1, 0)}
    for i, j in gates:
        new = {}
        for word, (re, im) in state.items():
            swapped = list(word)
            swapped[i], swapped[j] = swapped[j], swapped[i]
            for w, a, b in ((word, big * re, big * im), (tuple(swapped), -im, re)):
                old = new.get(w, (0, 0))
                new[w] = (old[0] + a, old[1] + b)
        state = new
    return state.get(y, (0, 0)), y in state


class ThreeColours(unittest.TestCase):
    def test_three_answers_agree(self):
        rng = random.Random(20261224)
        seen = {True: 0, False: 0}
        for _ in range(3000):
            vertices, arcs, demands = instance(rng)
            paths = disjoint_paths_exist(vertices, arcs, demands)
            _, gates, x, y = circuit(vertices, arcs, demands)
            value, reachable = amplitude(gates, x, y)
            self.assertEqual(paths, reachable)
            self.assertEqual(paths, value != (0, 0))
            seen[paths] += 1
        self.assertGreater(seen[True], 1000)
        self.assertGreater(seen[False], 100)
        print("feasible %d, infeasible %d" % (seen[True], seen[False]))


if __name__ == "__main__":
    unittest.main()
