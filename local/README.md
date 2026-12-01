# Private local state

This folder holds device-local settings, account inputs, and the decision journal. Contents other than this README are excluded from Git. Existing dashboard settings were preserved as `user_state.json`. Model recommendations and actual fills remain separate record types in `decision_journal.jsonl`.

If supplying holdings, include assets, quantities or weights, valuation date, and relevant account scope. Never infer holdings from model allocations or UI defaults.
