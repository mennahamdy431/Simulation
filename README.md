# Simulation Projects

Simulations that help a business decide, written in Python. Each one plays out random days many times, then compares the options.

These began as coursework for Systems Modeling and Simulation in 2022. The bank and car dealer problems were a team project of three. **This version is a 2027 rewrite** that corrects mistakes in the originals.

| Problem | Decision | Answer |
| --- | --- | --- |
| [Bank](bank.py) | Should the drive-in allow two cars to wait instead of one? | Fewer people go inside (9% instead of 15%), but drivers wait twice as long |
| [Car dealer](car_dealer.py) | How often should the dealer check the stock? | Every 2 days instead of 3 cuts shortages from 3.5 to 0.9 days a year |
| [New printer](short_problems.py) | Should a company launch it? | It earns about 710,000 dollars on average, with an 8.5% chance of a loss |
| [PC shop](short_problems.py) | Order 1 or 2 PCs a week? | Order 1. Ordering 2 leaves about 250 unsold PCs after 500 weeks |
| [Traffic lights](short_problems.py) | When to leave to arrive by 8:00? | 7:44 at the latest. The longest trip takes 16 minutes |

## Bank

A drive-in teller has room for one waiting car. When that space is taken, customers park and go to the teller inside. I simulated 200 days of 500 customers for each queue size.

![Average wait by queue size](results/bank_waiting.png)

| Cars allowed to wait | 1 | 2 |
| --- | --- | --- |
| Customers who go inside | 14.9% | 9.0% |
| Average drive-in wait | 0.95 min | 2.00 min |
| Average wait inside | 0.52 min | 0.51 min |
| Inside teller is idle | 85% | 91% |

The inside teller is already free most of the time, so a longer drive-in queue does not solve a real problem.

## Car dealer

The showroom holds 5 cars and the inventory holds 10. Every N days the dealer orders enough to fill both, and the order takes 1 to 3 days. I simulated 100 years for each value of N.

![Shortage days by review period](results/car_dealer_shortages.png)

Checking more often always means fewer shortages. Every 2 or 3 days looks like a sensible balance, but the problem gives no cost for placing an order, so the best choice depends on that cost.

## What I corrected

- **Bank:** the service times did not match the given table. A 2-minute service was recorded as 1 minute, and the average service time inside was calculated from waiting times.
- **Car dealer:** the original said 4 days was the best review period, and the report left the simulated results blank. Shortages are about three times higher with 4 days than with 3.
- **PC shop:** weeks with a loss were left out of the average, which made ordering 2 PCs look better than it is.
- **Printer:** the average profit also left out the runs that lost money.
- **Traffic lights:** one light used another light's random number, and the linked version remembered lights from earlier trips.

## Run it

Tested with Python 3.11. Each script takes a few seconds.

```
pip install -r requirements.txt
python bank.py
python car_dealer.py
python short_problems.py
python -m unittest discover tests
```

Every rule and probability is in a table at the top of each script, so you can change one and run it again. The original code, reports and assignment are in [original_2022](original_2022).
