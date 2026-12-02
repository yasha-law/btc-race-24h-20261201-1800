[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/yasha-law/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/yasha-law/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

# btc-race-24h-20261201-1800

This bot is a deterministic, long-only pullback-EMA trader for CBBTC. It uses a fast/slow EMA trend filter and pullback entries, with an ATR-based stop and target. It sizes positions fractionally and holds one position at a time.

## Run it

The bot speaks the `agent-fun/bars-replay/v1` NDJSON stdio protocol: it receives a hello message, then one batch per minute, and sends one reply per batch. Run it with:

```sh
python3 -P -s main.py
```

<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>
