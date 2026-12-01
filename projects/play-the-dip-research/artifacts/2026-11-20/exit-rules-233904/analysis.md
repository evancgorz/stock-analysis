# Play the Dip exit review

**November 20, 2026 · Paper plan: 15% TQQQ closing trail from the entry fill**

The fresh v1.0 update shows Hold VOO, with both model position and target at 100% VOO. The S&P 500 Total Return Index closed at 15,522.21, below the 200-session average of 16,435.95 and current entry band of 16,600.31. The reset is complete, the exit trail is inactive, and there is no rotation queued. The index would need a 6.95% gain to reach the current entry band if it were fixed. The band recalculates each session. Actual holdings and fills are unknown. [November 20 update](../../../../../reports/play_the_dip/2026-11-20/233904-365971/analysis.md)

## Paper exit rule for the next confirmed entry

1. After the model confirms a TQQQ entry, record the paper fill at the next session’s open. Set the reference peak to the TQQQ fill price.
2. After each completed session, update the peak to the greater of the previous peak and that session’s TQQQ close. Multiply the peak by 0.85 to get the exit threshold. Keep fill, closes, and threshold on the same split and distribution-adjusted basis when comparing with the backtest.
3. If TQQQ closes at or below the threshold, record the signal and model the rotation to VOO at the next session’s open. For example, a $50 fill starts with a $42.50 level. A $70 highest close moves the level to $59.50.
4. After an exit, retain the existing entry process. The index must satisfy the reset condition by closing below 99% of its 200-session average, then close above 101% of that average. The reset can occur on the exit signal session if that close meets it.
5. Record the frozen baseline and paper challenger side by side, including signal time, threshold, modeled fill, any observed fill, and slippage. If the open is missed, record the delay and recheck the target before modeling a later fill.

The 15% rule starts immediately, which addresses the baseline’s exposure while waiting for an S&P closing record. The threshold rises automatically with TQQQ’s peak. It reaches the gross entry price once the peak is about 17.65% above the fill. A close through the threshold and the next opening gap may produce a loss even when the threshold has reached the entry price. The test stays fully invested in either TQQQ or VOO. The gain ladder adjusts an exit threshold while retaining the whole position.

Choose the 15% trail for the paper plan because it improved drawdown and annualized return relative to the baseline at both modeled execution times. The 10% trail is the tighter comparison and had the smallest full-period drawdown among the tested strategies. The prospective validation window and dedicated-account loss limit remain open for a live promotion decision. [Prospective validation](../../../../../strategies/play_the_dip/VALIDATION.md)

## Historical comparison

September 9, 2010 to November 20, 2026, with 4,076 common daily sessions and a 200-session warm-up for entries. All policies use the same index, bands, initial state, and reset. Account returns include full rotations into VOO after exits and 5 basis points per traded leg. Signals use completed closes, with fills at the following open in the table. Annualization uses 252 sessions. Giveback measures the decline from the best observed close or fill while holding TQQQ to the actual modeled exit price.

| Exit rule | CAGR | Annualized volatility | Max account drawdown | Closed TQQQ trades | Median giveback | Worst giveback |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuous VOO | 13.9% | | −34.0% | | | |
| Frozen baseline, 10% trail activates after S&P record | 21.4% | 44.5% | −75.5% | 9 | −12.9% | −22.3% |
| S&P close below 200-session SMA | 24.4% | 42.7% | −59.4% | 25 | −18.0% | −45.3% |
| Sell at first new S&P closing record | 17.2% | 42.9% | −75.5% | 9 | 0.0% | −22.3% |
| 10% TQQQ closing trail from fill | 20.0% | 24.7% | −37.8% | 24 | −11.1% | −17.9% |
| 15% TQQQ closing trail from fill | 24.0% | 30.3% | −45.8% | 20 | −16.6% | −23.5% |
| 20% TQQQ closing trail from fill | 19.4% | 34.7% | −64.9% | 20 | −23.3% | −41.1% |
| Fixed floor 15% below the TQQQ fill | 33.4% | 59.6% | −81.7% | 2 | −29.5% | −37.7% |
| Fixed floor plus gain ladder | 34.3% | 58.9% | −81.7% | 3 | −23.2% | −31.3% |

The ladder starts 15% below the fill and raises the threshold to the gross entry price after a +20% peak, +10% after a +35% peak, and +25% after a +50% peak. A large gain can leave the position far above the top rung, which allowed severe drawdowns in this sample. Both fixed-floor variants finished with an open TQQQ trade and very few closed episodes.

At next-session close for both entries and exits, the 15% trail returned 24.4% annualized with a 47.0% drawdown, compared with 22.0% and 75.6% for the baseline. At 25 basis points per leg and next-open execution, the corresponding numbers were 22.8% and 47.5% versus 20.9% and 75.6%. In 2016–2019 the 15% trail lagged the baseline in CAGR, 4.6% versus 11.0%. It performed better in 2020–2022, 5.0% versus −16.3%, and lagged in 2023 through the latest session, 64.6% versus 74.0%. The subperiods carry forward the strategy’s earlier state. The 15% trail beat matched VOO holdings in 11 of 20 closed episodes, with median outperformance of 6.7 percentage points after entry and exit costs.

## What happened in the most recent baseline trade

All rows below restart from the same April 9, 2026 modeled TQQQ fill at $47.82 on the adjusted series, and show gross TQQQ return through exit or the November 20 mark. The April 14 S&P closing record activated the baseline trail. TQQQ peaked at $86.85 on June 2 and closed at $72.74 on June 5. The baseline exit filled on June 8 at $76.54, about 11.9% below that June peak. Its next reset came November 19.

| Exit rule | Modeled exit or mark | TQQQ return | Giveback at exit or mark |
| --- | --- | ---: | ---: |
| Baseline, 10% trail from fill, and 15% trail from fill | June 8 exit | +60.1% | −11.9% |
| 20% trail from fill | June 11 exit | +47.6% | −18.7% |
| First new S&P record | April 15 exit | +11.6% | 0.0% |
| Gain ladder | July 30 exit | +27.6% | −29.8% |
| S&P close below 200-session SMA | November 20 exit | −0.6% | −45.3% |
| Fixed 15% closing floor | November 20 open-position mark | −13.8% | −52.6% |

The S&P’s October closing record came after the baseline had already rotated to VOO. TQQQ’s October 6 close of $84.25 stayed below its June closing peak. The trend-only replay illustrates the slow sell signal, triggering November 19, roughly five and a half months after the baseline exit. The baseline portion of the same-entry replay gained 49.4% after costs through November 20, including the subsequent VOO holding. The trend-only replay lost 3.9% on that matched horizon.

## Standing broker stop sensitivity

The same-entry replay also checks a fixed stop and a 15% trailing threshold set from the prior completed close. If the day opens below the threshold, the model uses the opening price. If the low touches the known threshold after an open above it, the model assumes threshold execution and stresses 0%, 0.5%, and 1% additional slippage. The trail touched on June 5 and showed about +52.8% to +54.4% gross on TQQQ in that illustration. The fixed stop touched November 20 at roughly −15.0% to −15.9% from entry. These are TQQQ leg illustrations for that one entry. Daily bars cannot establish actual broker trigger behavior, gap-through liquidity, or a simultaneous VOO fill. [SEC investor bulletin on stop orders](https://www.investor.gov/introduction-investing/general-resources/news-alerts/alerts-bulletins/investor-bulletins-15)

## Evidence and limits

The analysis used adjusted OHLC from the fresh Yahoo Finance download recorded at 6:39 p.m. ET on November 20. The sample begins at common ETF coverage in September 2010, so closing records are based on index history in that sample. This retrospective comparison uses a fixed set of candidate thresholds and historical subperiods. An overlapping sample, sparse episodes, tax exclusions, and sizable realized risk limit what it predicts. The fund targets triple the Nasdaq-100’s daily return, and prolonged drawdowns remain possible even with a closing rule. [Yahoo Finance](https://finance.yahoo.com/) · [ProShares TQQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq)

- [Run manifest](results/manifest.json) records the input coverage, revision, source, retrieval timestamp, parameters, and hashes.
- [Comparison](results/comparison.csv), [episode ledger](results/episode_ledger.csv), [matched recent entry](results/latest_matched_entry.csv), and [daily replay](results/latest_episode_path.csv) contain the measurements.
- [Reproduction script](reproduce.py) runs from the saved strategy snapshot and writes to a new output directory.
