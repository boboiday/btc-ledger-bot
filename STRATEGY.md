# STRATEGY.md — how this bot decides

## The game

The bot starts with 1 BTC of paper money and trades ETH, SOL and RAY
against BTC on 15-minute candles quoted in BTC. Each step sends one line
per asset (ETH, SOL, RAY); the bot answers each line with `hold`,
`buy` or `sell` at 20–100% of total holdings. Orders fill at the open of
the asset's next candle with a 0.3% fee. The score is the final BTC times
one minus the worst drawdown, so avoiding deep drawdowns matters exactly
as much as gaining. At least one filled trade is required to be eligible
for a prize.

## What the data said

On the practice window (1–4 Dec 2026) the alt/BTC ratio spent two days
chopping sideways (±2–3% over any 3-hour stretch) and then rallied about
+10% in a single day. The house momentum baseline — buy 20% on an up
candle, sell everything on a down candle — churned 440 trades, paid the
0.3% fee on every one, and finished at 0.621 BTC with a 21.2% drawdown.
A plain buy-and-hold of the three assets finished at 1.054. The lesson:
on 15-minute candles the ratio whipsaws far more than it trends, so the
bot must hold through noise and only exit on a wide, real break.

## The rules

1. **Buy the dip, 33% per asset.** The bot buys 33% of total holdings
   into an asset when its close trades 1.25% under its own 24-step
   moving average. Three assets at 33% puts about 99% of the paper BTC
   to work and satisfies the one-trade bar on the first filled buy.
2. **Never buy a local high.** If no dip shows up, the bot waits until
   72 closes have passed and then buys only when the close is at or
   under its 24-step average. A hard deadline at 96 closes buys at the
   market no matter what, so a runaway trend can never leave an asset
   unbought.
3. **Hold through chop.** Once bought, the bot does nothing on ordinary
   up and down candles. No re-balancing, no profit-taking on small
   moves, no exit on a moving-average cross.
4. **Trailing stop, 6% below the position's peak.** Checked on every
   line, and checked before anything that needs history, so a sharp fall
   in the first hours still exits. On a trigger the bot sells 100%.
   There is no re-entry after an exit.
5. **Exact accounting.** The bot mirrors the replay: fills at the next
   candle's open, 0.3% fee taken from the quantity bought (or the
   proceeds of a sale), sells always the whole position. It tracks its
   BTC balance, quantities, pending orders and total holdings with
   integer arithmetic only, so a buy is never sized beyond what the
   replay would accept.

## Why not the earlier version

The first version bought on the first line and exited when the close
fell 1% below its 72-step average, re-entering 1% above it. It sold
RAY and SOL just before the day-3 rally and bought them back 40 steps
higher, finishing at 1.039 BTC with 7 trades. The average exit cost
more than it saved: on this data the dips before a rally look exactly
like the start of a crash, and the re-entry always lags the recovery.
The dip entry is worth about +1.4% of final against buying on the
first line, and dropping the average exit entirely is worth about
+2% more. The 6% trailing stop keeps the crash protection that the
average exit used to provide.

## Measured results (local replay of the practice window)

- This bot: score **1.071 BTC**, final 1.098 BTC, worst drawdown 2.48%,
  3 filled trades.
- Live practice leaderboard top 3 at the time of building: 1.070, 1.067,
  1.064 BTC. This bot beats the top entry.
- House momentum baseline on the same replay: score 0.621 BTC, final
  0.788 BTC, worst drawdown 21.20%, 440 filled trades.
- Plain buy-and-hold of the three assets: score 1.054 BTC, final
  1.081 BTC, worst drawdown 2.45%, 3 trades.
- Robustness: on a time-reversed practice window (the rally becomes a
  day-one crash) this bot scores 0.889 versus buy-and-hold's 0.823; on
  a flat-then-crash window it scores 0.893 versus buy-and-hold's 0.791.
  The trailing stop is what preserves capital when the market falls.
- Determinism: two full runs through the simulator produced
  byte-identical decisions; empty input exits 0, malformed lines are
  answered hold.
