"""Run with: python -m unittest discover tests"""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import bank
import car_dealer
from common import average
from short_problems import pc_shop, printer_profit, trip_minutes


class BankTest(unittest.TestCase):
    def setUp(self):
        self.day = bank.simulate_day(random.Random(1), room=1, customers=2000)

    def test_one_customer_at_a_time(self):
        for place in ["drive-in", "inside"]:
            people = self.day[self.day["place"] == place]
            finish = people["start"] + people["service"]
            self.assertTrue((people["start"].iloc[1:].values >= finish.iloc[:-1].values).all())

    def test_drive_in_queue_never_overflows(self):
        for room in [1, 2, 3]:
            day = bank.simulate_day(random.Random(1), room, customers=2000)
            self.assertEqual(bank.longest_queue(day[day["place"] == "drive-in"]), room)

    def test_averages_match_the_tables(self):
        self.assertAlmostEqual(self.day["service"].mean(), average(bank.SERVICE_TIME), delta=0.1)
        self.assertAlmostEqual(self.day["gap"].mean(), average(bank.TIME_BETWEEN_ARRIVALS), delta=0.1)


class CarDealerTest(unittest.TestCase):
    def test_stock_stays_within_limits(self):
        for period in [1, 3, 8]:
            year = car_dealer.simulate(random.Random(1), period, days=3000)
            self.assertTrue(year["showroom"].between(0, car_dealer.SHOWROOM_SIZE).all())
            self.assertTrue(year["inventory"].between(0, car_dealer.INVENTORY_SIZE).all())

    def test_sales_are_lost_only_when_everything_is_sold(self):
        year = car_dealer.simulate(random.Random(1), 8, days=3000)
        short = year[year["lost"] > 0]
        self.assertTrue((short["showroom"] + short["inventory"] == 0).all())


class ShortProblemsTest(unittest.TestCase):
    def test_average_printer_profit(self):
        # (249 - 45 - 90) x 15,000 - 1,000,000 = 710,000
        self.assertAlmostEqual(printer_profit(1_000_000).mean(), 710_000, delta=3_000)

    def test_ordering_two_pcs_builds_up_stock(self):
        self.assertGreater(pc_shop(1)[0], pc_shop(2)[0])
        self.assertGreater(pc_shop(2)[1], 100)

    def test_trip_times(self):
        rng = random.Random(0)
        trips = [trip_minutes(rng, lights_linked=False) for _ in range(100_000)]
        # 10 + 0.4 x 2 + 0.1 x 1 + 0.7 x 3 = 13
        self.assertAlmostEqual(sum(trips) / len(trips), 13, delta=0.05)
        self.assertEqual((min(trips), max(trips)), (10, 16))


if __name__ == "__main__":
    unittest.main()
