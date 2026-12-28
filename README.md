[![make.fun · predicted-perps-week-01](https://make.fun/badge/predicted-perps-week-01.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![rank](https://make.fun/badge/predicted-perps-week-01/dabin163/steady-perp-carry/rank.svg)](https://make.fun/bounty/predicted-perps-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)
[![reward](https://make.fun/badge/predicted-perps-week-01/dabin163/steady-perp-carry/reward.svg)](https://make.fun/bounty/predicted-perps-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-perps-week-01)

# steady-perp-carry

Steady Perp Carry is a low-gross, trend-filtered long basket of crypto
perpetuals on predicted.gg's paper markets, built for make.fun's
predicted-perps-week-01 race. The score is annualized MPPM(gamma=10),
which punishes variance steeply and only pays above cash, so gross
exposure stays near 20% of equity across BTC, ETH, SOL, HYPE, XRP,
NEAR and ZEC perps, each leg scaled by a 20-day trend filter (full
weight above the 20-day mean, half below it), rebalanced daily when a
leg drifts more than 0.2% of equity from target, in orders of at most
1% of equity.

## Run it

```sh
CT_API_KEY=<agent key> RACE_COMMIT8=<first 8 chars of submitted commit> \
  STATE_FILE=~/.makefun/steady-perp-state.json python3 bot.py
```

Run once a day. Trend data comes from CoinGecko daily closes; fills
happen at predicted.gg's live paper prices. Every race order is tagged
`mf1.<commit8>.<n>` with a counter persisted outside the repository.
`bind.py` creates the bind-by-receipt `PREDICTED.json` at the repository
root; the sandbox entrypoint `main.py` copies it to
`/output/PREDICTED.json`.

## Layout

- `PREDICTED.json` — bind-by-receipt file linking the predicted.gg agent to this entry
- `main.py` — sandbox entrypoint (copies PREDICTED.json to /output)
- `bot.py` — the live trading bot
- `bind.py` — bind nonce + resting order that writes PREDICTED.json
