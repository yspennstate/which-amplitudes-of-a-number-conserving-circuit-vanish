# Which amplitudes of a number-conserving circuit vanish

Yitzchak Shmalo

For generic two-site gates that conserve the number of excitations, the output strings with amplitude exactly zero are
determined by combinatorics: a maximum flow on arbitrary pairs with two levels, two greedy runs on a line, a Bruhat
comparison with more levels, and an NP-complete test on arbitrary pairs from three levels on. On random pairs nothing
vanishes after (4+o(1)) n ln n gates (Mironov) and something does after (3/2-o(1)) n ln n.

- `main.pdf`: the paper
- `circuits/main.tex`, `circuits/fig/`: source; `circuits/figures.py` draws the figures
- `tests/`, `allperm/check.py`: finite checks

[Download the paper](https://raw.githubusercontent.com/yspennstate/which-amplitudes-of-a-number-conserving-circuit-vanish/main/main.pdf)
