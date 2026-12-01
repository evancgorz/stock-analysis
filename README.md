# Stock Analysis

A personal workspace for strategies, stock research, portfolio analysis, and ongoing research projects. Codex chats are the main interface; the existing TQQQ Streamlit dashboard remains available locally.

## Ask in chat
- "Update Play the Dip."
- "Compare these strategies over the same periods."
- "Start a project researching defensive alternatives to VOO."
- "Continue the volatility-sizing research."
- "Analyze this stock's valuation and portfolio fit."

The [workflow catalog](analysis/README.md) defines formats for updates, market reviews, stock research, backtests, comparisons, portfolio exposure, and scenarios. [AGENTS.md](AGENTS.md) gives future chats the workflow. General research uses those documented workflows; the executable update command currently supports Play the Dip.

## Layout
| Location | Purpose |
| --- | --- |
| `src/stock_analysis/data/` | Market data and completed-session checks |
| `src/stock_analysis/research/` | Shared metrics and reusable research tools |
| `src/stock_analysis/strategies/` | Strategy implementations and specific experiments |
| `src/stock_analysis/reporting/` | Saved chat reports and recommendation journal |
| `strategies/` | Canonical rules, validation gates, backlogs |
| `projects/` | Research questions, experiments, persistent findings |
| `analysis/` | Workflow catalog and response templates |
| `reports/` | Existing evidence and dated outputs |
| `apps/tqqq-dashboard/` | Optional local dashboard |
| `local/`, `data/` | Private state and local data, excluded from Git |
| `tests/` | Strategy and workflow verification |

## Setup
From the repository root:

```powershell
python -m pip install -e .
python -m stock_analysis update play-the-dip
python -m stock_analysis project defensive-alternatives --question "Which defensive holdings improve the strategy's risk profile?"
python -m unittest discover -s tests
```

Updates use full common TQQQ/VOO history and the latest completed NYSE session. They save Markdown, JSON, parameters, provenance, and input bars under `reports/play_the_dip/<session>/<run>/`. Stale data suppresses confirmed signals. Actual holdings remain unknown unless supplied separately.

Historical analysis with saved bars:

```powershell
python -m stock_analysis update play-the-dip --snapshot reports/play_the_dip/latest/data_snapshot.csv --end 2026-02-10
```

Historical results are labelled and excluded from the live recommendation journal. Default paths resolve from the workspace. Set `STOCK_ANALYSIS_HOME` for a non-editable installation or alternate workspace.

## Existing research
- [Play the Dip rules](strategies/play_the_dip/SPEC.md) and [validation gate](strategies/play_the_dip/VALIDATION.md)
- [Existing research project](projects/play-the-dip-research/BRIEF.md)
- [Baseline evidence](reports/play_the_dip/latest/modeling_report.md)
- [Fixed-policy comparisons](reports/play_the_dip/strategy_comparison/strategy_comparison.md)
- [Low-trading comparisons](reports/play_the_dip/low_trade_comparison/low_trade_comparison.md)

Preserved `latest/` and comparison folders contain historical artifacts; their names do not imply fresh data. New updates use dated folders.

## Optional dashboard
```powershell
python -m pip install -e '.[app]'
python -m streamlit run apps/tqqq-dashboard/app.py
```

See [dashboard instructions](apps/tqqq-dashboard/README.md). No automatic startup/deployment is configured. The separate hosted cockpit remains active pending hosting shutdown; see [hosting status](apps/tqqq-dashboard/HOSTING.md).
