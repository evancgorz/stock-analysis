# Existing evidence

- [Baseline modeling](../../reports/play_the_dip/latest/modeling_report.md) and adjacent experiment register, execution matrix, walk-forward folds, data manifest.
- [Fixed-policy comparison](../../reports/play_the_dip/strategy_comparison/strategy_comparison.md) and adjacent provenance and ledgers.
- [Low-trading comparison](../../reports/play_the_dip/low_trade_comparison/low_trade_comparison.md) and adjacent provenance and event logs.

These are pre-migration results; consult manifests for dates and revisions. No experiments were rerun during reorganization. Append new experiments with dated output links.

## November 20, 2026

Tested the frozen baseline, S&P trend failure, first S&P closing record, immediate 10%/15%/20% TQQQ closing trails, a fixed 15% floor, and a gain ladder on the fresh common history. Replayed the latest baseline entry across all exits and stressed two standing stop variants using daily bars. [Report and paper plan](artifacts/2026-11-20/exit-rules-233904/analysis.md) · [Run manifest](artifacts/2026-11-20/exit-rules-233904/results/manifest.json)
