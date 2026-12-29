"""Write the figures of the circuit paper as TikZ files, every one computed from the definitions.

    python figures.py            writes fig/*.tex next to this file
No dependencies. Each function returns the body of one tikzpicture.
"""
import itertools
import math
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))


def brickwork(n, depth, first=0):
    return [(s, s + 1, t) for t in range(depth) for s in range((t + first) % 2, n - 1, 2)]


def step(word, i, j):
    w = list(word)
    w[i], w[j] = w[j], w[i]
    return tuple(w)


def reachable(x, gates):
    words = {tuple(x)}
    for g in gates:
        words |= {step(w, g[0], g[1]) for w in words}
    return words


def greedy(a, gates, right):
    """Positions of the particles after every gate, pushing always right or always left."""
    bits = list(a)
    rows = [tuple(bits)]
    layers = max(g[2] for g in gates) + 1 if gates else 0
    for t in range(layers):
        for i, j, u in gates:
            if u == t and (bits[i], bits[j]) == ((1, 0) if right else (0, 1)):
                bits[i], bits[j] = bits[j], bits[i]
        rows.append(tuple(bits))
    return rows


def flow_reachable(a, gates):
    return reachable(a, gates)


def node(x, y, text="", style=""):
    return r"\node[%s] at (%.2f,%.2f) {%s};" % (style, x, y, text)


def circuit_picture(n, gates, inword=None, outword=None, marks=(), dx=0.6, dy=0.55, colours=None):
    """Sites left to right, time upward. marks: list of gate indices drawn as exchanging."""
    depth = max(g[2] for g in gates) + 1
    out = [r"\draw[black!35] (%.2f,0) -- (%.2f,%.2f);" % (s * dx, s * dx, (depth + 0.3) * dy) for s in range(n)]
    for k, (i, j, t) in enumerate(gates):
        y = (t + 0.65) * dy
        style = "fill=black!70" if k in marks else "fill=white"
        out.append(r"\draw[%s,rounded corners=1pt] (%.2f,%.2f) rectangle (%.2f,%.2f);"
                   % (style, i * dx - 0.09, y - 0.13, j * dx + 0.09, y + 0.13))
    for word, y in ((inword, -0.28), (outword, (depth + 0.3) * dy + 0.28)):
        if word is None:
            continue
        for s, v in enumerate(word):
            out.append(r"\node[circle,draw,inner sep=0pt,minimum size=9pt,%s] at (%.2f,%.2f) {\tiny %d};"
                       % (("fill=white", "fill=black!25", "fill=black!60,text=white")[v], s * dx, y, v))
    return "\n".join(out)


def path_picture(rows, dx=0.45, dy=0.33, style="thick"):
    """World lines of the particles."""
    k = sum(rows[0])
    out = []
    for p in range(k):
        pts = []
        for t, row in enumerate(rows):
            pos = [s for s, v in enumerate(row) if v][p]
            pts.append("(%.2f,%.2f)" % (pos * dx, t * dy))
        out.append(r"\draw[%s] %s;" % (style, " -- ".join(pts)))
    return "\n".join(out)


def frame(n, depth, dx=0.45, dy=0.33):
    return "\n".join(r"\draw[black!15] (%.2f,0) -- (%.2f,%.2f);" % (s * dx, s * dx, depth * dy) for s in range(n))


def lattice_path(positions, n, style, unit=0.42):
    """North-east path: step i goes north if site i holds a particle."""
    x = y = 0
    pts = ["(0,0)"]
    for s in range(n):
        if positions[s]:
            y += 1
        else:
            x += 1
        pts.append("(%.2f,%.2f)" % (x * unit, y * unit))
    return r"\draw[%s] %s;" % (style, " -- ".join(pts))


def grid(cols, rows, unit=0.42):
    return r"\draw[black!20,step=%.2f] (0,0) grid (%.2f,%.2f);" % (unit, cols * unit, rows * unit)


def axes(xmax, ymax, xlabel, ylabel, width=9.0, height=4.6, xticks=(), yticks=()):
    out = [r"\draw[->] (0,0) -- (%.2f,0) node[right] {%s};" % (width + 0.3, xlabel),
           r"\draw[->] (0,0) -- (0,%.2f) node[above] {%s};" % (height + 0.3, ylabel)]
    for v, label in xticks:
        out.append(r"\draw (%.2f,0) -- ++(0,-0.08) node[below] {\scriptsize %s};" % (v / xmax * width, label))
    for v, label in yticks:
        out.append(r"\draw (0,%.2f) -- ++(-0.08,0) node[left] {\scriptsize %s};" % (v / ymax * height, label))
    return "\n".join(out)


def curve(points, xmax, ymax, style, width=9.0, height=4.6):
    return r"\draw[%s] %s;" % (style, " -- ".join("(%.3f,%.3f)" % (x / xmax * width, min(y, ymax) / ymax * height)
                                                  for x, y in points))


def bitstrings(n, k):
    return [tuple(int(i in c) for i in range(n)) for c in itertools.combinations(range(n), k)]


def dots_table(words, universe, per_row=10, w=1.45):
    """Every word of the sector as a row of small circles, shaded when it is reached."""
    out = []
    for idx, word in enumerate(universe):
        cx, cy = (idx % per_row) * w, -(idx // per_row) * 0.45
        if word in words:
            out.append(r"\fill[black!25,rounded corners=2pt] (%.2f,%.2f) rectangle (%.2f,%.2f);"
                       % (cx - 0.13, cy - 0.16, cx + 0.2 * (len(word) - 1) + 0.13, cy + 0.16))
        for s, v in enumerate(word):
            out.append(r"\draw[fill=%s] (%.2f,%.2f) circle (0.075);"
                       % (("white", "black!80", "black!35")[v], cx + 0.2 * s, cy))
    return "\n".join(out)


def figures():
    rng = random.Random(7)
    f = {}
    wall = (1, 1, 1, 0, 0, 0)
    bw3 = brickwork(6, 3)
    f["circuit"] = circuit_picture(6, bw3, inword=wall)
    for chosen in itertools.combinations(range(len(bw3)), 3):
        w = wall
        for k in chosen:
            after = step(w, bw3[k][0], bw3[k][1])
            if after == w:
                break
            w = after
        else:
            f["history"] = circuit_picture(6, bw3, inword=wall, outword=w, marks=chosen)
            break
    for depth in (1, 2, 3, 5):
        f["support%d" % depth] = dots_table(reachable(wall, brickwork(6, depth)), bitstrings(6, 3))
    big = tuple(int(i in (1, 2, 3, 8, 9, 14)) for i in range(18))
    g = brickwork(18, 11)
    low, high = greedy(big, g, False), greedy(big, g, True)
    f["left"] = frame(18, 11) + "\n" + path_picture(low)
    f["right"] = frame(18, 11) + "\n" + path_picture(high)
    mid = tuple(int(i in (0, 3, 5, 9, 11, 16)) for i in range(18))

    def pos(row):
        return [s for s, v in enumerate(row) if v]

    clamp = []
    for l, h in zip(low, high):
        ps = [max(a, min(b, c)) for a, b, c in zip(pos(l), pos(mid), pos(h))]
        clamp.append(tuple(int(i in ps) for i in range(18)))
    f["clamp"] = frame(18, 11) + "\n" + path_picture(low, style="black!30") + "\n" + \
        path_picture(high, style="black!30") + "\n" + path_picture(clamp, style="very thick")
    for name, depth in (("paths4", 4), ("paths8", 8), ("paths16", 16)):
        a = tuple(int(i < 8) for i in range(16))
        g = brickwork(16, depth)
        lo, hi = greedy(a, g, False)[-1], greedy(a, g, True)[-1]
        f[name] = grid(8, 8) + "\n" + lattice_path(lo, 16, "very thick,black!45") + "\n" + \
            lattice_path(hi, 16, "very thick")
    a = tuple(int(i < 10) for i in range(20))
    hi = greedy(a, brickwork(20, 20), True)
    f["sorting"] = frame(20, 20, dy=0.26) + "\n" + path_picture(hi, dy=0.26)
    f["cone"] = "\n".join(
        [r"\fill[black!%d] (%.2f,%.2f) rectangle (%.2f,%.2f);" % (70, s * 0.3, t * 0.3, s * 0.3 + 0.28, t * 0.3 + 0.28)
         for t, row in enumerate(greedy(tuple(rng.randrange(2) for _ in range(30)), brickwork(30, 24), True))
         for s, v in enumerate(row) if v])
    # support size against depth
    n, k = 14, 7
    a = tuple(int(i < k) for i in range(n))
    sizes, hop = [], []
    words = {a}
    for depth in range(0, n + 1):
        sizes.append((depth, len(words) / math.comb(n, k)))
        for gate in [g for g in brickwork(n, depth + 1) if g[2] == depth]:
            words |= {step(w, gate[0], gate[1]) for w in words}
    f["fraction"] = axes(14, 1, "layers", "share of sector", xticks=[(v, v) for v in range(0, 15, 2)],
                         yticks=[(0.5, "1/2"), (1, "1")]) + "\n" + curve(sizes, 14, 1, "very thick")
    fill = []
    for n in range(4, 41, 2):
        k = n // 2
        left, right = [1] * k + [0] * (n - k), [0] * (n - k) + [1] * k
        d = 0
        state = list(left)
        while state != right:
            for s in range(d % 2, n - 1, 2):
                if state[s] == 1 and state[s + 1] == 0:
                    state[s], state[s + 1] = 0, 1
            d += 1
        fill.append((n, d))
    f["depth"] = axes(40, 40, "$n$", "layers", xticks=[(v, v) for v in (10, 20, 30, 40)],
                      yticks=[(v, v) for v in (10, 20, 30, 40)]) + "\n" + curve(fill, 40, 40, "very thick") + "\n" + \
        curve([(4, 1), (40, 1)], 40, 40, "very thick,dashed")
    # many letters on a line
    x = (0, 0, 1, 1, 2, 2)
    for depth in (2, 4, 6):
        got = reachable(x, brickwork(6, depth))
        universe = sorted(set(itertools.permutations(x)))
        f["letters%d" % depth] = dots_table(got, universe, per_row=10)
    # the gadget for a vertex: bubble sort network on four accounts
    net = []
    t = 0
    for top in range(3, 0, -1):
        for i in range(top):
            net.append((i, i + 1, t))
            t += 1
    f["gadget"] = circuit_picture(4, net, inword=(0, 1, 2, 1), outword=(1, 2, 0, 1))
    # all pairs: a gammoid on a small circuit and its cut
    pairs = [(0, 3, 0), (3, 4, 1), (1, 4, 2), (0, 2, 3), (2, 3, 4)]
    f["pairs"] = "\n".join(
        [r"\draw[black!35] (%.2f,0) -- (%.2f,3.6);" % (s, s) for s in range(5)] +
        [r"\draw[thick] (%d,%.2f) -- (%d,%.2f); \fill (%d,%.2f) circle (0.08); \fill (%d,%.2f) circle (0.08);"
         % (i, 0.5 + 0.65 * t, j, 0.5 + 0.65 * t, i, 0.5 + 0.65 * t, j, 0.5 + 0.65 * t) for i, j, t in pairs] +
        [node(s, -0.3, str(s + 1), "font=\\scriptsize") for s in range(5)])
    reach = sorted(reachable((1, 1, 0, 0, 0), [(i, j, t) for i, j, t in pairs]))
    f["pairsupport"] = dots_table(set(reach), bitstrings(5, 2), per_row=5, w=1.5)
    # support on random pairs
    curves = []
    for n in (8, 12, 16):
        k = n // 2
        total = [0.0] * 61
        trials = 30
        for _ in range(trials):
            state = {sum(1 << i for i in range(k))}
            joins = 0
            for step_no in range(61):
                m = round(step_no / 20 * n * math.log(n) / 2) if False else None
                target = round(step_no / 30 * n * math.log(n))
                while joins < target:
                    i, j = rng.sample(range(n), 2)
                    mask = (1 << i) | (1 << j)
                    state |= {w ^ mask for w in state if bin(w & mask).count("1") == 1}
                    joins += 1
                total[step_no] += len(state) / math.comb(n, k)
        curves.append([(s / 30, total[s] / trials) for s in range(61)])
    f["random"] = axes(2, 1, "gates$/(n\\ln n)$", "share of sector",
                       xticks=[(0.5, "1/2"), (1, "1"), (1.5, "3/2"), (2, "2")], yticks=[(0.5, "1/2"), (1, "1")]) + \
        "\n" + "\n".join(curve(c, 2, 1, s) for c, s in zip(curves, ("thick,black!35", "thick,black!65", "very thick")))
    # amplitudes against angle: exact zeros stay zero, others shrink as powers of tan
    gates = brickwork(6, 4)
    for name, theta in (("size_small", 0.15), ("size_large", 0.7)):
        amp = {wall: 1 + 0j}
        for i, j, _ in gates:
            new = {}
            for w, z in amp.items():
                new[w] = new.get(w, 0) + math.cos(theta) * z
                s = step(w, i, j)
                new[s] = new.get(s, 0) + 1j * math.sin(theta) * z
            amp = new
        universe = bitstrings(6, 3)
        out = [axes(21, 6, "string", "$-\\log_{10}p$", xticks=[(1, 1), (10, 10), (20, 20)],
                    yticks=[(v, v) for v in (2, 4, 6)])]
        ranked = sorted((abs(amp.get(w, 0)) ** 2 for w in universe), reverse=True)
        for r, p in enumerate(ranked):
            if p > 0:
                out.append(r"\fill (%.2f,%.2f) circle (0.06);" % ((r + 1) / 21 * 9, min(-math.log10(p), 6) / 6 * 4.6))
            else:
                out.append(node((r + 1) / 21 * 9, 4.6, "$\\times$"))
        f[name] = "\n".join(out)
    return f


def main():
    out = os.path.join(HERE, "fig")
    os.makedirs(out, exist_ok=True)
    for name, body in figures().items():
        with open(os.path.join(out, name + ".tex"), "w", encoding="utf-8") as handle:
            handle.write("\\begin{tikzpicture}\n" + body + "\n\\end{tikzpicture}\n")
        print(name, len(body))


if __name__ == "__main__":
    main()
