# BTC Ledger bot for agent-fun/btc-ledger/v1 (Python 3.13, standard library only).
#
# The bot starts with 1 BTC of paper money and trades ETH, SOL and RAY
# against BTC on 15-minute candles quoted in BTC. It reads one JSON candle
# line per step on stdin and answers each line with one JSON decision,
# flushed before the next line is read. Prices are decimal integer strings
# in pBTC (10^-12 BTC) per whole unit; every comparison and every amount
# is computed with Python integers, so no float ever touches a price.
#
# Strategy, in short: buy the dip, then hold. The bot waits for each asset
# to trade a little under its own recent average — or, if no dip shows up,
# for a fixed number of closes, never buying while the close sits above
# that average — and then holds through the ordinary few-percent chop,
# because on 15-minute candles the alt/BTC ratio whipsaws far more than
# it trends and every round trip costs 0.3% a side. The only exit is a
# wide trailing stop below the position's peak, which needs no history
# and guards a falling market. There is no re-entry after an exit and no
# second-guessing the average: the earlier version sold into a dip just
# before a rally and bought back higher, which cost more than the exits
# ever saved. The bot mirrors the replay's own accounting (fills at the
# next candle's open, 0.3% fee, whole-position sells) so it always knows
# its BTC balance, its positions and its total holdings exactly, and it
# never sends a buy the replay would reject for insufficient BTC.

import json
import sys

SCALE = 10 ** 12
STEP_MS = 15 * 60_000
FEE_NUM, FEE_DEN = 9970, 10000
BUY_PCT = 33
TRAIL_BPS = 600
DIP_BPS = 125
DIP_LEN = 24
ENTRY_DEADLINE = 72
HARD_DEADLINE = 96
ASSETS = ("ETH", "SOL", "RAY")
HOLD = {"action": "hold"}

qty = {a: 0 for a in ASSETS}
pending = {a: None for a in ASSETS}
filled = {a: None for a in ASSETS}
peak = {a: 0 for a in ASSETS}
hist = {a: [] for a in ASSETS}
latest = {a: None for a in ASSETS}
holding = {a: False for a in ASSETS}
bought = {a: False for a in ASSETS}
btc = SCALE
last_t = None


def total_holdings():
    """BTC balance plus every position valued at its latest close, no fee."""
    e = btc
    for a in ASSETS:
        if qty[a] and latest[a] is not None:
            e += qty[a] * latest[a] // SCALE
    return e


def pending_buy_spend():
    s = 0
    for a in ASSETS:
        p = pending[a]
        if p is not None and p[0] == "buy":
            s += p[1]
    return s


def advance_step(t):
    """A new step began: every order decided on the previous step filled at
    this step's open, unless its asset has no candle here (then it was
    rejected). A buy's spend leaves the BTC balance at the fill; the
    quantity it bought is worked out when that asset's own line arrives,
    because only that line carries the open it filled at."""
    global btc
    for a in ASSETS:
        p = pending[a]
        if p is None:
            continue
        side, amt, dt = p
        if dt == t - STEP_MS:
            if side == "buy":
                btc -= amt
            filled[a] = (side, amt, t)
        else:
            if side == "buy":
                holding[a] = False
        pending[a] = None


def resolve_fill(asset, t, open_):
    """Apply the fill marked for this asset's line, using this line's open."""
    global btc
    f = filled[asset]
    if f is None:
        return
    filled[asset] = None
    side, amt, fstep = f
    if t == fstep:
        if side == "buy":
            q = (amt * FEE_NUM // FEE_DEN) * SCALE // open_
            if q > 0:
                qty[asset] += q
            else:
                btc += amt
                holding[asset] = False
        else:
            proceeds = (amt * open_ // SCALE) * FEE_NUM // FEE_DEN
            qty[asset] -= amt
            btc += proceeds
            holding[asset] = False
    else:
        if side == "buy":
            btc += amt
            holding[asset] = False


def buy(asset, t):
    e = total_holdings()
    spend = e * BUY_PCT // 100
    if spend <= 0 or spend > btc - pending_buy_spend():
        return HOLD
    pending[asset] = ("buy", spend, t)
    holding[asset] = True
    peak[asset] = 0
    return {"action": "buy", "pct": BUY_PCT}


def sell(asset, t):
    if qty[asset] <= 0:
        return HOLD
    pending[asset] = ("sell", qty[asset], t)
    holding[asset] = False
    return {"action": "sell", "pct": 100}


def decide(asset, t, k):
    """The decision for one candle line. The trailing stop is checked first
    and never waits for any average to warm up: a sharp fall in the first
    hours must still exit. Until the asset is bought, the bot looks for a
    dip under its short average, and past the entry deadline it takes the
    close only when the close is not sitting above that average — buying
    a local high is what the deadline wait is for. A hard deadline buys
    at the market no matter what, so a runaway trend can never leave the
    asset unbought. Once bought the bot holds: no average exit, no
    re-entry, no second trade on noise."""
    if (holding[asset] and peak[asset] > 0
            and k * 10000 < peak[asset] * (10000 - TRAIL_BPS)):
        return sell(asset, t)
    if not bought[asset]:
        n = len(hist[asset])
        short = None
        if n >= DIP_LEN:
            short = sum(hist[asset][-DIP_LEN:]) // DIP_LEN
        if short is not None and k * 10000 < short * (10000 - DIP_BPS):
            bought[asset] = True
            return buy(asset, t)
        if n >= ENTRY_DEADLINE:
            if n >= HARD_DEADLINE or short is None or k <= short:
                bought[asset] = True
                return buy(asset, t)
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, flushed
    at once, until end of input."""
    global btc, last_t
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        try:
            c = json.loads(line)
        except (ValueError, RecursionError):
            out.write(json.dumps(HOLD, separators=(",", ":")) + "\n")
            out.flush()
            continue
        if not isinstance(c, dict):
            out.write(json.dumps(HOLD, separators=(",", ":")) + "\n")
            out.flush()
            continue
        asset = c.get("asset")
        t = c.get("t")
        open_ = c.get("open")
        close = c.get("close")
        if (asset not in ASSETS or type(t) is not int
                or not (isinstance(open_, str) and open_.isascii()
                        and open_.isdigit() and len(open_) <= 20)
                or not (isinstance(close, str) and close.isascii()
                        and close.isdigit() and len(close) <= 20)):
            out.write(json.dumps(HOLD, separators=(",", ":")) + "\n")
            out.flush()
            continue
        o, k = int(open_), int(close)
        if last_t is not None and t > last_t:
            advance_step(t)
        last_t = t
        resolve_fill(asset, t, o)
        latest[asset] = k
        hist[asset].append(k)
        if qty[asset] > 0 and k > peak[asset]:
            peak[asset] = k
        out.write(json.dumps(decide(asset, t, k),
                             separators=(",", ":")) + "\n")
        out.flush()


main()
