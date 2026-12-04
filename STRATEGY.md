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

1. **Enter early, 33% per asset.** On each asset's first line the bot
   buys 33% of total holdings. Three assets at 33% puts about 99% of the
   paper BTC to work from the start and satisfies the one-trade bar on
   the first step.
2. **Hold through chop.** While holding, the bot does nothing on
   ordinary up and down candles. No re-balancing, no profit-taking on
   small moves.
3. **Trailing stop, 4% below the position's peak.** Checked on every
   line, and checked before anything that needs history, so a sharp fall
   in the first hours still exits. On a trigger the bot sells 100%.
4. **Long-average band exit.** Once 72 closes of history exist, the bot
   also sells 100% when the close falls 1% below the 72-step moving
   average of closes.
5. **Re-entry only on a confirmed recovery.** After an exit the bot buys
   33% again only when the close rises 1% above the 72-step moving
   average. The 1% band on both sides is a dead zone that stops the bot
   buying and selling around the average.
6. **Exact accounting.** The bot mirrors the replay: fills at the next
   candle's open, 0.3% fee taken from the quantity bought (or the
   proceeds of a sale), sells always the whole position. It tracks its
   BTC balance, quantities, pending orders and total holdings with
   integer arithmetic only, so a buy is never sized beyond what the
   replay would accept.

## Measured results (local replay of the practice window)

- This bot: score **1.039 BTC**, final 1.060 BTC, worst drawdown 1.96%,
  7 filled trades.
- House momentum baseline on the same replay: score 0.621 BTC, final
  0.788 BTC, worst drawdown 21.20%, 440 filled trades.
- Robustness: on a time-reversed practice window (the rally becomes a
  day-one crash) this bot scores 0.874 versus buy-and-hold's 0.823; on
  a flat-then-crash window it scores 0.953 versus buy-and-hold's 0.791.
  The exits cost about 0.015 on the up window and pay for themselves
  several times over when the market falls.
