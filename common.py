"""Small helpers shared by all the simulations."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS = Path(__file__).parent / "results"
RESULTS.mkdir(exist_ok=True)


def draw(rng, table):
    """Pick one value from a {value: probability} table."""
    return rng.choices(list(table), weights=table.values())[0]


def average(table):
    """The theoretical average of a {value: probability} table."""
    return sum(value * chance for value, chance in table.items())


def new_chart(title, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


def save(fig, name):
    fig.tight_layout()
    fig.savefig(RESULTS / name, dpi=180)
    plt.close(fig)
