# Play the Dip update — 2026-11-20

**Model signal:** Hold VOO

| Item | Status |
| --- | --- |
| As of | Completed session 2026-11-20; expected 2026-11-20 |
| Data | Yahoo Finance via yfinance, adjusted daily bars; fresh |
| Generated | 2026-11-20T23:26:44.823115+00:00 |
| Strategy | Version 1.0; frozen baseline |
| Model position → target | VOO → VOO |
| Phase | Armed for next buy signal |
| Signal event | No new event |
| Timing | No new model order |
| Actual holdings | Unknown; model positions do not establish executed trades |

**What changed:** First saved update for this version, parameter set, and analysis mode.

| Key level | Value |
| --- | ---: |
| S&P 500 total-return index close | 15,522.21 |
| 200-session SMA | 16,435.95 |
| Distance from SMA | -5.56% |
| Entry threshold | 16,600.31 |
| Reset threshold | 16,271.59 |
| TQQQ trailing close level | Not armed |

**Next trigger:** Enter only after the S&P 500 closes above 16,600.31.

**Limitations:** Actual holdings and fills have not been supplied. Research baseline; prospective paper validation remains required. Close-confirmed signals assume next-session open execution; gaps and taxes can affect outcomes. State is reconstructed from full common adjusted TQQQ/VOO history; earlier signal history is outside this model.

Source: https://finance.yahoo.com/ (yfinance, auto_adjust=True). Parameters, code revision, and data hash are in `manifest.json`; exact input bars are in `data_snapshot.csv`.
