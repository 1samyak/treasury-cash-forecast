# Treasury cash forecast

A planned customer receipt can hide a liquidity breach if it is counted alongside confirmed transactions. This daily cash roll-forward separates committed-only balances from balances including all planned flows. The two cases are intentionally visible side by side.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python treasury_cash_forecast.py example.json
```

The sample starts with 100 cash and a floor of 20. On 2 January a committed payment of 90 is due and a planned receipt of 40 may arrive. Selected output:

| Date | Committed-only | All plans |
|---|---:|---:|
| 2026-01-01 | 100 | 100 |
| 2026-01-02 | 10 | 50 |
| 2026-01-03 | 10 | 50 |

`first_breach_committed_only` is `2026-01-02`; `first_breach_all_plans` is `null`.

## Conventions and limits

Amounts are signed decimals: positive receipts, negative payments. Opening cash precedes the first day; the date range is inclusive. Historical flows and duplicate IDs are rejected; future flows beyond the horizon are listed separately. The floor check is end-of-day only, with no intraday sequencing, FX conversion, bank reconciliation or credit-line funding. Planned flows are deterministic assumptions, not a statistical probability forecast.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
