# TQQQ if the S&P 500 Total Return Index revisits its closing high

Assume a hypothetical purchase at the 2026-11-20 close and a mark when the S&P 500 Total Return Index returns to 17,539.28, its highest close in the saved sample (2026-10-06). From 15,522.21, that requires +12.99%.

| Conditional path | Nasdaq-100 gain | Hypothetical TQQQ gain | Value per $10,000 |
| --- | ---: | ---: | ---: |
| Nasdaq-100 matches S&P rebound, even daily gains | +12.99% | +44.08% | $14,408 |
| Nasdaq-100 matches QQQ rebound to its October 6 close, even daily gains | +24.85% | +93.76% | $19,376 |
| Same QQQ rebound, with alternating up and down days | +24.85% | +78.62% | $17,862 |

At the October 6 S&P closing high, adjusted TQQQ was $84.25. From the November 20 close of $41.20, revisiting that specific TQQQ price would return +104.49%, to $20,449 per $10,000. Revisiting VOO's same-date adjusted close would return +12.69%. These are independent endpoint comparisons.

The model uses 33 sessions, the length of the observed decline, solely as an illustrative horizon. QQQ adjusted return is a proxy for Nasdaq-100 performance. Smooth paths use a constant daily return. The choppy path divides one day's gross return by 1.03 and multiplies the next by 1.03, preserving the same cumulative return. Synthetic TQQQ compounds three times the daily Nasdaq-100 return and excludes fees, financing, tracking differences, transaction costs, and taxes. Returns are conditional examples and can fall outside these values.

The entry is hypothetical. The latest Play the Dip model signal is Hold VOO. Recompute with any actual entry price or revised Nasdaq-100 path.

Sources: [November 20 strategy snapshot](../../../../play_the_dip/2026-11-20/232645-336955/analysis.md), [ProShares TQQQ](https://www.proshares.com/our-etfs/leveraged-and-inverse/tqqq), and [Invesco QQQ](https://www.invesco.com/us/en/financial-products/etfs/invesco-qqq-trust-series-1.html). The strategy snapshot uses Yahoo Finance adjusted daily bars from September 9, 2010 through November 20, 2026. See evidence.json for the input hash, retrieval timestamp, and modeled paths.
