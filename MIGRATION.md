# Workspace migration

## Paths

| Previous location | Current location |
| --- | --- |
| `tqqq-dashboard/app.py` and views | `apps/tqqq-dashboard/` |
| Strategy logic, simulation, policies, comparisons, runners | `src/stock_analysis/strategies/play_the_dip/` |
| Intraday data | `src/stock_analysis/data/intraday.py` |
| Daily market loader | `src/stock_analysis/data/market.py` |
| Decision journal code | `src/stock_analysis/reporting/decision_journal.py` |
| Local settings and journal files | `local/` (ignored) |
| `research_reports/` | `reports/play_the_dip/` |
| `STRATEGY_SPEC.md` | `strategies/play_the_dip/SPEC.md` |
| `PAPER_VALIDATION.md` | `strategies/play_the_dip/VALIDATION.md` |
| `MODELING_BACKLOG.md` | `strategies/play_the_dip/BACKLOG.md` |
| Paper observations | `strategies/play_the_dip/paper_observations.csv` |
| Tests alongside the app | `tests/` |

All 28 historical research artifacts retain their original content. Windows checkout line endings differ from Git object bytes. Original provenance remains associated with the original runs; no historical experiments were rerun. The strategy specification and calculation rules are preserved.

## Commands

Install with `python -m pip install -e .` or `python -m pip install -e '.[app]'`. Legacy script invocations become package module commands:

```powershell
python -m stock_analysis.strategies.play_the_dip.research_runner --help
python -m stock_analysis.strategies.play_the_dip.strategy_comparison --help
python -m stock_analysis.strategies.play_the_dip.low_trade_comparison --help
```

Default report paths now resolve from the workspace. Explicit `--output` paths remain caller-controlled. Existing research commands can overwrite their legacy named output directories; use an explicit dated output directory for new experiments to preserve evidence.

`python -m stock_analysis update play-the-dip` replaces the old daily-signal workflow. It replays full common TQQQ/VOO history, filters incomplete sessions, checks NYSE sessions including holidays and early closes, suppresses confirmation if session history is incomplete, and saves dated evidence. Historical `--end` runs are labelled and do not enter the live recommendation journal. This replaces the previous three-year daily-signal replay and business-day freshness approximation; it does not change frozen strategy rules.

## Verification

- Strategy and workflow unit tests, including holidays, early closes, missing-session suppression, historical/live separation, report hashes, comparison with previous output, and project creation safeguards.
- All historical report contents compared with the committed originals.
- Core imports checked with Streamlit deliberately unavailable.
- Dashboard cockpit rendered with the preserved offline dataset.
- Research command help checked after relocation.

No live market recommendation was generated as part of migration. Hosted website suspension remains outstanding; see [hosting status](apps/tqqq-dashboard/HOSTING.md).
