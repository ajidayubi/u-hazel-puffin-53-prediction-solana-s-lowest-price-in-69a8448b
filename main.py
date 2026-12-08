#!/usr/bin/env python3
"""One-line call: Solana's lowest price over the next 24 hours.

The read, in prose: SOL bounced into two lower highs, $62.97 then
$62.93, and failed both times, so the bounce is a ceiling, not a
floor. Price now sits under today's $58.68 intraday low with the
Dec 6 shelf at $56.49 already thin from repeated tests. Under that
shelf the book is air until the $52.58 weekly lower Bollinger band,
just above last week's $51.74 capitulation low. Recent daily ranges
ran $3.50 to $6.50, so one hard leg from the high $50s wicks deep
into the $54s and stalls there, short of the band. The call is
$54.37: bold, exact to the cent, and earned by the levels.
"""
import os
import re
import sys

PRICE_CENTS = 5437
FAILED_HIGH_CENTS = (6297, 6293)
INTRADAY_LOW_CENTS = 5868
LOWER_BAND_CENTS = 5258
HEDGE_WORDS = ("maybe", "could", "might", "perhaps", "possibly", "around", "roughly")
OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 180


def money(cents):
    return "$%d.%02d" % (cents // 100, cents % 100)


def build_line():
    price = money(PRICE_CENTS)
    highs = "/".join(money(cents) for cents in FAILED_HIGH_CENTS)
    return (
        "SOL's 24-hour low prints %s: the %s lower-high failure strands "
        "price under %s, opening thin air toward %s."
        % (price, highs, money(INTRADAY_LOW_CENTS), money(LOWER_BAND_CENTS))
    )


def validate_levels():
    """The call must sit in the thin zone the reason describes."""
    problems = []
    if FAILED_HIGH_CENTS[0] <= FAILED_HIGH_CENTS[1]:
        problems.append("failed highs must step down, not up")
    if not LOWER_BAND_CENTS < PRICE_CENTS < INTRADAY_LOW_CENTS:
        problems.append("call must sit between the band and the intraday low")
    if PRICE_CENTS % 100 in (0, 50):
        problems.append("call must be exact to an unround cent")
    drop = INTRADAY_LOW_CENTS - PRICE_CENTS
    if not 300 <= drop <= 650:
        problems.append("drop from intraday low outside recent daily ranges")
    return problems


def validate(line):
    price = money(PRICE_CENTS)
    problems = validate_levels()
    if not 1 <= len(line) <= MAX_CHARS:
        problems.append("length %d outside 1-%d" % (len(line), MAX_CHARS))
    if line != line.strip() or not line.strip():
        problems.append("blank or padded with whitespace")
    if "\n" in line or "\r" in line or "\t" in line:
        problems.append("not a single clean line")
    if "  " in line:
        problems.append("double space")
    if line.count(price) != 1:
        problems.append("predicted price must appear exactly once")
    if not re.search(r"\$\d+\.\d{2}\b", line):
        problems.append("no exact dollar-and-cents price")
    lowered = line.lower()
    for word in HEDGE_WORDS:
        if re.search(r"\b%s\b" % word, lowered):
            problems.append("hedge word present: %s" % word)
    if "-" in line.split(":")[0].replace("24-hour", ""):
        problems.append("range-like dash before the reason")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not UTF-8 encodable")
    return problems


def main():
    line = build_line()
    problems = validate(line)
    if problems:
        for problem in problems:
            print("invalid entry: " + problem, file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="") as handle:
        handle.write(line)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
