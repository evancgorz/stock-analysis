# Analysis workflow catalog

Select the workflow matching the request. Keep the answer concise unless deeper research is requested. All outputs identify the question, as-of date, sources, evidence, assumptions, limitations, and next step. Save conclusions and evidence so future chats can continue.

| Request | Template | Method |
| --- | --- | --- |
| Strategy update | [strategy-update](templates/strategy-update.md) | Shared strategy calculation; compare previous compatible update |
| Market review | [market-review](templates/market-review.md) | Current primary data; distinguish intraday and completed-session observations |
| Stock research | [stock-research](templates/stock-research.md) | Filings, earnings, valuation assumptions, business evidence |
| Backtest | [backtest](templates/backtest.md) | Frozen rules, reproducible inputs, realistic costs and execution |
| Strategy comparison | [comparison](templates/comparison.md) | Same periods, benchmark, costs; out-of-sample evidence |
| Portfolio exposure | [portfolio](templates/portfolio.md) | Supplied holdings and as-of dates; concentration and overlaps |
| Scenario analysis | [scenario](templates/scenario.md) | Explicit conditional assumptions; sensitivity rather than predictions |

Routine strategy updates go under `reports/<strategy>/<session>/<run>/`. Other standalone analyses go under `reports/analysis/<type>/<date>/<run>/`. Investigations span workflows and belong in `projects/<slug>/`, with evidence under `artifacts/<date>/<run>/`. These general workflows are instructions for Codex, not additional automated engines.
