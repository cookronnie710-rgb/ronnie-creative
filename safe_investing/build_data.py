"""Refresh the market history embedded in index.html.

Source: Robert Shiller's monthly US series, as published at
https://github.com/datasets/s-and-p-500 (monthly average prices).

    python -m safe_investing.build_data            # download and rewrite index.html
    python -m safe_investing.build_data data.csv   # use a local copy
"""
import csv
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
PAGE = Path(__file__).with_name("index.html")
START = "1926-01-01"


def stock_return(p0, p1, annual_dividend):
    """One month's total return: price change plus a twelfth of the yearly dividend."""
    return (p1 + annual_dividend / 12) / p0 - 1


def bond_return(y0, y1):
    """One month's return on a new 10-year par bond when its yield moves y0 -> y1."""
    price = y0 / y1 * (1 - (1 + y1) ** -10) + (1 + y1) ** -10
    return (1 + y1) ** (1 / 12) * price - 1


def build(text):
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r["Date"] >= START]
    # The newest months are published before their dividends are known.
    rows = [r for r in rows if r["Dividend"] and float(r["Dividend"]) > 0]
    out = {"from": rows[0]["Date"][:7], "to": rows[-1]["Date"][:7], "s": [], "b": [], "i": []}

    def num(row, key):
        return float(row[key])

    def bp(x):  # hundredths of a percent
        return round(x * 10000)

    for a, b in zip(rows, rows[1:]):
        out["s"].append(bp(stock_return(num(a, "SP500"), num(b, "SP500"), num(b, "Dividend"))))
        out["b"].append(bp(bond_return(num(a, "Long Interest Rate") / 100, num(b, "Long Interest Rate") / 100)))
        out["i"].append(bp(num(b, "Consumer Price Index") / num(a, "Consumer Price Index") - 1))
    return out


def main(argv):
    if argv:
        text = Path(argv[0]).read_text()
    else:
        with urllib.request.urlopen(URL, timeout=30) as r:
            text = r.read().decode()
    data = build(text)
    line = "const H=" + json.dumps(data, separators=(",", ":")) + ";"
    page, n = re.subn(r"^const H=.*;$", lambda _: line, PAGE.read_text(), flags=re.M)
    if n != 1:
        raise SystemExit("could not find the data line in index.html")
    PAGE.write_text(page)
    print(f"{len(data['s'])} months, {data['from']} to {data['to']}")


if __name__ == "__main__":
    main(sys.argv[1:])
