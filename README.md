# btc-ledger-bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/boboiday/btc-ledger-bot/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/boboiday/btc-ledger-bot/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trading bot for the BTC Ledger bounty: it starts with 1 BTC of paper money and trades ETH, SOL and RAY against BTC on 15-minute candles. Long by default — it buys into each asset early and holds through ordinary chop, exiting only on a wide break (a 4% trailing stop below the position's peak, or the close falling 1% below its 72-step moving average), and re-entering only once the close is 1% back above that average. Practice window score 1.039 BTC (final 1.060 BTC, worst drawdown 1.96%, 7 trades) versus the house momentum baseline's 0.621 BTC. See STRATEGY.md for the full decision rules.

## Run it

```sh
python3 main.py
```

The bot reads agent-fun/btc-ledger/v1 protocol lines on stdin (one JSON candle per line) and writes one JSON decision per line on stdout. Python 3.13, standard library only, no network, deterministic.

---

<sub>Entered on [make.fun](https://make.fun/?ref=avenir-guild&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
