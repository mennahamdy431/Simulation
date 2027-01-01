"""A car dealer who checks the stock every N days and orders more.

Cars are sold from the inventory first, then from the showroom.
Run with: python car_dealer.py
"""
import random

import pandas as pd

from common import RESULTS, average, draw, new_chart, save

DEMAND = {0: 0.04, 1: 0.30, 2: 0.36, 3: 0.16, 4: 0.14}
LEAD_TIME = {1: 0.50, 2: 0.35, 3: 0.15}
SHOWROOM_SIZE, INVENTORY_SIZE = 5, 10


def simulate(rng, review_every=3, days=365):
    """Follow the stock day by day and return one row for each day."""
    inventory, showroom = 3, 4
    orders = [(3, 5)]  # (day it arrives, cars): 5 cars are already on the way
    rows = []
    for day in range(1, days + 1):
        # Morning: cars that arrive fill the showroom first, then the inventory
        arriving = sum(cars for arrival_day, cars in orders if arrival_day == day)
        orders = [order for order in orders if order[0] > day]
        to_showroom = min(arriving, SHOWROOM_SIZE - showroom)
        showroom += to_showroom
        inventory += arriving - to_showroom

        # Day: sell from the inventory first, then from the showroom
        demand = draw(rng, DEMAND)
        from_inventory = min(demand, inventory)
        from_showroom = min(demand - from_inventory, showroom)
        inventory -= from_inventory
        showroom -= from_showroom
        lost = demand - from_inventory - from_showroom

        # Evening: every N days, order enough to be full again
        lead_time = None
        if day % review_every == 0:
            on_the_way = sum(cars for _, cars in orders)
            cars = SHOWROOM_SIZE + INVENTORY_SIZE - showroom - inventory - on_the_way
            lead_time = draw(rng, LEAD_TIME)
            if cars:
                orders.append((day + lead_time + 1, cars))
        rows.append({"showroom": showroom, "inventory": inventory, "demand": demand,
                     "lost": lost, "lead_time": lead_time})
    return pd.DataFrame(rows)


def compare_reviews(periods=range(1, 11), runs=100):
    """Average 100 simulated years for each review period."""
    rows = []
    for period in periods:
        rng = random.Random(0)
        years = [simulate(rng, period) for _ in range(runs)]
        rows.append({"review_every": period,
                     "showroom": sum(y["showroom"].mean() for y in years) / runs,
                     "inventory": sum(y["inventory"].mean() for y in years) / runs,
                     "shortage_days_a_year": sum((y["lost"] > 0).sum() for y in years) / runs,
                     "cars_lost_a_year": sum(y["lost"].sum() for y in years) / runs,
                     "average_demand": sum(y["demand"].mean() for y in years) / runs,
                     "average_lead_time": sum(y["lead_time"].mean() for y in years) / runs})
    return pd.DataFrame(rows)


def chart(table):
    fig, ax = new_chart("Checking the stock less often quickly leads to lost sales",
                        "Days between stock checks", "Days a year with a shortage")
    bars = ax.bar(table["review_every"], table["shortage_days_a_year"], color="#2a78d6", width=0.65)
    ax.bar_label(bars, fmt="%.1f", padding=3, fontsize=9)
    ax.set_xticks(table["review_every"])
    save(fig, "car_dealer_shortages.png")


if __name__ == "__main__":
    print(f"Theoretical average demand {average(DEMAND):.2f} cars, "
          f"lead time {average(LEAD_TIME):.2f} days\n")
    results = compare_reviews()
    print(results.round(2).to_string(index=False))
    results.round(3).to_csv(RESULTS / "car_dealer.csv", index=False)
    chart(results)
