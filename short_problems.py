"""Three short decision problems solved by simulation.

Run with: python short_problems.py
"""
import random

import numpy as np

from common import average, draw, new_chart, save

# --- 1. Should PortaCom launch a new printer? --------------------------------
PRICE, FIXED_COSTS = 249, 1_000_000
LABOUR_COST = {43: 0.1, 44: 0.2, 45: 0.4, 46: 0.2, 47: 0.1}


def printer_profit(runs, seed=0):
    """First-year profit for many possible combinations of costs and demand."""
    rng = np.random.default_rng(seed)
    labour = rng.choice(list(LABOUR_COST), size=runs, p=list(LABOUR_COST.values()))
    parts = rng.uniform(80, 100, runs)
    demand = rng.normal(15_000, 4_500, runs).clip(min=0)
    return (PRICE - labour - parts) * demand - FIXED_COSTS


# --- 2. Should a shop order 1 or 2 PCs a week? --------------------------------
PC_DEMAND = {0: 0.2, 1: 0.4, 2: 0.2, 3: 0.1, 4: 0.1}
PROFIT_PER_PC, UNSOLD_COST, MISSED_COST = 450, 50, 100


def pc_shop(order, weeks=500, seed=0):
    """Average weekly profit, and how many PCs are left at the end."""
    rng = random.Random(seed)
    stock = profit = 0
    for _ in range(weeks):
        stock += order
        demand = draw(rng, PC_DEMAND)
        sold = min(stock, demand)
        stock -= sold
        profit += sold * PROFIT_PER_PC - stock * UNSOLD_COST - (demand - sold) * MISSED_COST
    return profit / weeks, stock


# --- 3. When should you leave home to arrive by 8:00? -------------------------
def trip_minutes(rng, lights_linked):
    """A 10 minute trip with three traffic lights that may add time.

    When the lights are linked, stopping at one lowers the chance at the next.
    """
    first = rng.random() < 0.4
    second = rng.random() < (0.05 if lights_linked and first else 0.1)
    third = rng.random() < (0.4 if lights_linked and second else 0.7)
    return 10 + 2 * first + 1 * second + 3 * third


def chart_profit(profit):
    fig, ax = new_chart("The printer usually makes money, but a loss is possible",
                        "First-year profit (million dollars)", "Share of runs (%)")
    weights = np.full(len(profit), 100 / len(profit))
    edges = np.arange(-1, 3.51, 0.1)
    _, _, bars = ax.hist(profit / 1e6, bins=edges, weights=weights, color="#2a78d6", rwidth=0.9)
    for bar, left in zip(bars, edges):
        if left < -0.05:
            bar.set_color("#eb6834")
    ax.text(-0.95, 1.6, f"Loss in {np.mean(profit < 0):.1%}\nof runs")
    save(fig, "printer_profit.png")


if __name__ == "__main__":
    print("1. PortaCom printer")
    for runs in [10, 1_000_000]:
        profit = printer_profit(runs)
        print(f"   {runs:>9,} runs: average {profit.mean():>9,.0f}, best {profit.max():>9,.0f}, "
              f"worst {profit.min():>10,.0f}, chance of a loss {np.mean(profit < 0):.1%}")
    chart_profit(profit)

    print(f"\n2. PC shop (average demand {average(PC_DEMAND):.1f} a week)")
    for order in [1, 2]:
        runs = [pc_shop(order, seed=seed) for seed in range(200)]
        print(f"   order {order}: average weekly profit {np.mean([r[0] for r in runs]):>9,.0f}, "
              f"PCs left after 500 weeks {np.mean([r[1] for r in runs]):.0f}")

    print("\n3. Traffic lights")
    for linked in [False, True]:
        rng = random.Random(0)
        trips = [trip_minutes(rng, linked) for _ in range(200_000)]
        print(f"   {'linked' if linked else 'independent':11}: average {np.mean(trips):.2f}, "
              f"shortest {min(trips)}, longest {max(trips)}, 95% of trips take {np.percentile(trips, 95):.0f} or less")
