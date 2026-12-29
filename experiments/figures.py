"""Generate vector figures from CSV tables in the working directory."""

import csv
import numpy as np

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt

mpl.rcParams.update(
    {
        "font.size": 9,
        "font.family": "DejaVu Sans",
        "axes.labelcolor": "#294461",
        "text.color": "#132C46",
        "xtick.color": "#364963",
        "ytick.color": "#364963",
        "pdf.fonttype": 42,
    }
)
ink = "#173248"
teal = "#00786c"
orange = "#bd522c"
blue = "#547594"


def read(f):
    with open(f + ".csv") as fd:
        return list(csv.DictReader(fd))


def clean(a):
    a.spines[["top", "left", "right"]].set_visible(False)
    a.spines["bottom"].set_color("#adbdc9")
    a.tick_params(length=0, pad=4, labelsize=8)
    a.grid(axis="y", ls="-", color="#DCE4EA", lw=0.6)
    a.set_axisbelow(True)


def title(a, t):
    a.set_title(t, loc="left", fontsize=9.4, fontweight="bold", pad=9)


f, ax = plt.subplots(
    1,
    2,
    figsize=(7.15, 2.45),
    layout="constrained",
    gridspec_kw={"width_ratios": [1.26, 1]},
)
a, b = ax
clean(a)
best = [
    (int(r["n"]), int(r["loss_exponent"]))
    for r in read("poles_checks")
    if r["case"] == "orbit"
]
greedy = [(int(r["n"]), int(r["greedy_exponent"])) for r in read("greedy_checks")]
title(a, "Extremal loss exponents")
for vals, label, col, marker in (
    (greedy, "Reverse greedy", orange, "s"),
    (best, "Best ordering", teal, "o"),
):
    n, L = zip(*vals)
    a.step(n, L, where="post", lw=1.3, label=label, color=col)
    a.scatter(n, L, color=col, s=16, marker=marker, zorder=10)
a.set(
    xticks=[2, 4, 7, 10, 13],
    yticks=[0, 2, 4, 6],
    ylim=(-0.28, 6.6),
    xlabel="Number of quadratic factors",
)
a.legend(frameon=False, fontsize=8, loc="upper left")
title(b, "Incompatible choices at seven sites")
b.set(
    yticks=[0, 1, 2],
    yticklabels=["Budget 4", "Budget 2", "Full pool"],
    xticks=range(1, 8),
    ylim=(-0.45, 2.48),
    xlim=(0.55, 7.45),
    xlabel="Site index",
)
b.tick_params(length=0, labelsize=8, pad=4)
b.spines[:].set_visible(False)
for y, chosen, col in [
    (2, range(1, 8), ink),
    (1, [2, 4], teal),
    (0, [1, 3, 5, 7], orange),
]:
    b.plot([1, 7], [y, y], lw=1, color="#d4dfe3", zorder=1)
    for i in range(1, 8):
        b.scatter(
            i,
            y,
            s=53,
            color=col if i in chosen else "white",
            edgecolors=col if i in chosen else "#b9cdd3",
            zorder=2,
        )
f.savefig("ordering.pdf", metadata={"CreationDate": None})
