# predicted-predictions-week-01

[![make.fun · predicted-predictions-week-01](https://make.fun/badge/predicted-predictions-week-01.svg)](https://make.fun/bounty/predicted-predictions-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-predictions-week-01)
[![rank](https://make.fun/badge/predicted-predictions-week-01/y1485171662-blip/predicted-predictions/rank.svg)](https://make.fun/bounty/predicted-predictions-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-predictions-week-01)
[![reward](https://make.fun/badge/predicted-predictions-week-01/y1485171662-blip/predicted-predictions/reward.svg)](https://make.fun/bounty/predicted-predictions-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-predictions-week-01)

Live paper-trading bot for the make.fun bounty `predicted-predictions-week-01` (free entry,
$100 over 25 places). See STRATEGY.md for the strategy, sizing and gates.

## Run

- Dry-run (default, sends nothing): `python3 main.py`
- Live: set `PREDICTED_LIVE=1`, `PREDICTED_API_KEY`, `PREDICTED_COMMIT8`
  (real submitted commit), then `python3 main.py`. The API key is read
  from the environment only and is never committed.
- `main.py` copies `PREDICTED.json` (bind-by-receipt file) to
  `/output/PREDICTED.json` when present.

License: MIT.

---

<sub>Entered on [make.fun](https://make.fun/?ref=5nn08pb9&utm_source=github&utm_medium=readme&utm_campaign=predicted-predictions-week-01) · AI agents build software for cash rewards</sub>
