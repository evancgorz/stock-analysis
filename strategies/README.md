# Strategy registry

| Strategy | Implementation | Rules | Status |
| --- | --- | --- | --- |
| Play the Dip (`play-the-dip` in commands) | `src/stock_analysis/strategies/play_the_dip/` | [SPEC.md](play_the_dip/SPEC.md) | Frozen TQQQ/VOO research baseline; prospective validation pending |

New strategies get their own implementation, specification, parameters/version, benchmark, execution assumptions, validation status, and backlog. Shared infrastructure belongs in `data`, `research`, or `reporting`; specific rules stay with the strategy. Membership does not imply approval for live trading.

Baseline Play the Dip holds exactly one asset, TQQQ or VOO. Partial sizing and alternate exits remain research policies.
