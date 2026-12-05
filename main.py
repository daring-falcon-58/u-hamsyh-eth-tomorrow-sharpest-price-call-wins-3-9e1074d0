"""ETH Tomorrow: Sharpest Price Call Wins $3 — one definite forecast for the Dec 6 close.

Method (see data.json for the venue-native numbers):
  Coinbase ETH-USD spot candles, cross-checked against CoinGecko OHLC
  (agree within 0.67%). Binance was unreachable from this machine (HTTP 451)
  and was not used.
  Three straight 4-5x-volume flush days (Dec 3: 508,552 ETH, Dec 4: 477,308,
  Dec 5: 459,815 already vs ~112k normal), and each day's low broke the next:
  $1,477 -> $1,313 -> $1,242. Dec 3's V-recovery off $1,477 failed within a
  day; Dec 5's bounce off $1,242 already faded after tagging $1,339.70.
  BTC leads down (broke $45,000, low $40,810); weekend depth is thin.
  Backtest (300h of 1h candles, breakdown = 1h close below prior-6h low by
  more than the gate): 6 signals, 5 continuations, 0 reversals.
  Call = repeat Dec 4's -12.27% day from $1,287 -> $1,129, rounded to $1,130.
  Invalidation = 1h close above $1,350 (clears the Dec 5 bounce high
  $1,339.70 and the 23.6% retrace $1,349.46 of the $1,696.61-$1,242.22 drop).

The program is deterministic: same data.json in, same text out, no network,
no clock, no randomness. It writes the forecast to /output/entry.txt
(1-600 UTF-8 chars per the competition gate).
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    with open(os.path.join(HERE, "data.json"), encoding="utf-8") as f:
        return json.load(f)


def build_forecast(d):
    dec4_decline = d["dec4_close"] / d["dec4_open"] - 1.0  # -0.1227
    raw = d["reference_price_usd"] * (1.0 + dec4_decline)  # 1129.05
    call = int(round(raw, -1))  # nearest $10 -> 1130
    text = (
        f"ETH closes Dec 6 at ${call:,}. "
        f"Three straight 4\u20135x-volume flush days, and each day's low broke "
        f"the next: ${d['dec3_low']:,.0f}, then ${d['dec4_low']:,.0f}, then "
        f"${d['dec5_low']:,.0f}. Dec 3's V-recovery off ${d['dec3_low']:,.0f} "
        f"failed within a day; Dec 5's bounce off ${d['dec5_low']:,.0f} "
        f"faded after tagging ${d['dec5_bounce_high']:,.2f}. Hourly breakdowns "
        f"kept running: {d['backtest_continuations']} of the last "
        f"{d['backtest_breakdown_signals_300h']} continued, "
        f"{d['backtest_reversals']} reversed. BTC leads down \u2014 "
        f"broke ${d['btc_broken_level']:,}, low ${d['btc_dec5_low']:,.0f} \u2014 "
        f"and weekend depth is thin, so no fresh bid steps in. Dec 4 fell "
        f"{abs(dec4_decline) * 100:.1f}%; a repeat from "
        f"${d['reference_price_usd']:,} lands ${raw:,.0f}. Wrong if an hourly "
        f"close tops ${d['invalidation_usd']:,}, clearing the bounce high and "
        f"the 23.6% retrace of the ${d['dec2_high']:,.2f}\u2013"
        f"${d['dec5_low']:,.2f} drop."
    )
    return text


def main():
    data = load_data()
    text = build_forecast(data)
    assert 1 <= len(text) <= 600, f"entry is {len(text)} chars, gate is 1-600"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    main()
