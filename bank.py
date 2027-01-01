"""A bank with one drive-in teller and one teller inside.

A car waits for the drive-in teller only if there is room in its queue.
Otherwise the customer parks and goes inside. Run with: python bank.py
"""
import random

import pandas as pd

from common import RESULTS, average, draw, new_chart, save

TIME_BETWEEN_ARRIVALS = {0: 0.09, 1: 0.19, 2: 0.30, 3: 0.21, 4: 0.12, 5: 0.09}
SERVICE_TIME = {1: 0.20, 2: 0.40, 3: 0.28, 4: 0.12}


def simulate_day(rng, room=1, customers=500):
    """Follow each customer and return one row for each."""
    now = drive_in_free = inside_free = inside_idle = 0
    car_start_times = []
    rows = []
    for number in range(customers):
        gap = draw(rng, TIME_BETWEEN_ARRIVALS) if number else 0
        service = draw(rng, SERVICE_TIME)
        now += gap

        # Cars that have arrived but not started yet are waiting in the queue
        cars_waiting = sum(start > now for start in car_start_times[-room - 1:])
        if drive_in_free <= now or cars_waiting < room:
            place = "drive-in"
            start = max(now, drive_in_free)
            drive_in_free = start + service
            car_start_times.append(start)
        else:
            place = "inside"
            start = max(now, inside_free)
            inside_idle += start - inside_free
            inside_free = start + service
        rows.append({"place": place, "gap": gap, "arrival": now, "start": start,
                     "wait": start - now, "service": service})

    day = pd.DataFrame(rows)
    day.attrs["inside_idle_share"] = inside_idle / max(inside_free, 1)
    return day


def longest_queue(people):
    """Most people waiting at the same moment."""
    return max((((people["arrival"] <= moment) & (people["start"] > moment)).sum()
                for moment in people["arrival"]), default=0)


def summarise(day):
    """Answer the project's questions for one simulated day."""
    cars = day[day["place"] == "drive-in"]
    inside = day[day["place"] == "inside"]
    return {"served_inside_pct": len(inside) / len(day) * 100,
            "drive_in_service": cars["service"].mean(), "inside_service": inside["service"].mean(),
            "drive_in_wait": cars["wait"].mean(), "inside_wait": inside["wait"].mean(),
            "longest_inside_queue": longest_queue(inside),
            "inside_chance_of_waiting_pct": (inside["wait"] > 0).mean() * 100,
            "inside_idle_pct": day.attrs["inside_idle_share"] * 100,
            "average_gap": day["gap"].iloc[1:].mean(), "average_service": day["service"].mean()}


def compare_rooms(rooms=(1, 2, 3, 4), days=200):
    """Average the answers over many days, for different drive-in queue sizes."""
    table = {}
    for room in rooms:
        rng = random.Random(0)
        table[room] = pd.DataFrame([summarise(simulate_day(rng, room)) for _ in range(days)]).mean()
    return pd.DataFrame(table).rename_axis("measure", axis=0).rename_axis("cars_allowed_to_wait", axis=1)


def chart(table):
    fig, ax = new_chart("More room for cars means fewer people go inside, but longer waits in the car",
                        "Cars allowed to wait at the drive-in", "Average wait (minutes)")
    for row, label, color in [("drive_in_wait", "Drive-in", "#2a78d6"), ("inside_wait", "Inside", "#eb6834")]:
        ax.plot(table.columns, table.loc[row], marker="o", lw=2, color=color)
        ax.annotate(label, (table.columns[-1], table.loc[row].iloc[-1]), xytext=(8, 0),
                    textcoords="offset points", va="center")
    ax.set_xticks(table.columns)
    ax.set_xlim(0.8, 4.6)
    ax.set_ylim(0)
    save(fig, "bank_waiting.png")


if __name__ == "__main__":
    print(f"Theoretical average gap {average(TIME_BETWEEN_ARRIVALS):.2f}, "
          f"service {average(SERVICE_TIME):.2f} minutes\n")
    results = compare_rooms()
    print(results.round(2).to_string())
    results.round(3).to_csv(RESULTS / "bank.csv")
    chart(results)
