import json
import re
import unittest

from safe_investing.build_data import PAGE, bond_return, build, stock_return


class ReturnTests(unittest.TestCase):
    def test_stock_return_includes_dividend(self):
        self.assertAlmostEqual(stock_return(100, 101, 12), 0.02)

    def test_bond_earns_its_yield_when_rates_do_not_move(self):
        self.assertAlmostEqual((1 + bond_return(0.05, 0.05)) ** 12, 1.05)

    def test_bond_falls_when_yields_rise(self):
        self.assertLess(bond_return(0.04, 0.05), -0.07)

    def test_build_drops_months_without_dividends(self):
        head = "Date,SP500,Dividend,Consumer Price Index,Long Interest Rate\n"
        body = "2000-01-01,100,12,100,5\n2000-02-01,101,12,101,5\n2000-03-01,50,,101,5\n"
        d = build(head + body)
        self.assertEqual((d["s"], d["i"], d["to"]), ([200], [100], "2000-02"))


class PageDataTests(unittest.TestCase):
    def test_embedded_history(self):
        d = json.loads(re.search(r"^const H=(.*);$", PAGE.read_text(), re.M).group(1))
        self.assertEqual(d["from"], "1926-01")
        self.assertGreater(len(d["s"]), 1200)
        self.assertEqual(len(d["s"]), len(d["b"]))
        self.assertEqual(len(d["s"]), len(d["i"]))


if __name__ == "__main__":
    unittest.main()
