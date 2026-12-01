"""Reproduce the 2026-11-20 exit study from its saved strategy update."""

from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import pandas as pd

from stock_analysis.strategies.play_the_dip.engine import (
    FilledExitContext, ResearchConfig, score_window, simulate_strategy,
)
from stock_analysis.strategies.play_the_dip import engine


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
UPDATE = ROOT / "reports/play_the_dip/2026-11-20/233904-365971"


@dataclass(frozen=True)
class ExitPolicy:
    mode: str = "ath_trailing_close"
    trail: float | None = None
    fixed_loss: float | None = None
    ladder: tuple[tuple[float, float], ...] = ()

    def custom_exit(self, state: FilledExitContext) -> str:
        floors = []
        if self.trail is not None:
            floors.append((state.peak * (1 - self.trail), "TQQQ closing trail"))
        if self.fixed_loss is not None:
            floors.append((state.entry_price * (1 - self.fixed_loss), "Fixed TQQQ loss floor"))
        for activation, gain_floor in self.ladder:
            if state.peak >= state.entry_price * (1 + activation):
                floors.append((state.entry_price * (1 + gain_floor), "TQQQ gain ladder floor"))
        floor, reason = max(floors)
        return reason if state.close <= floor else ""


POLICIES = {
    "Baseline": ExitPolicy(),
    "Trend below SMA": ExitPolicy(mode="trend_failure"),
    "Sell at first S&P record": ExitPolicy(mode="sell_at_ath"),
    "10% trail from fill": ExitPolicy(trail=.10),
    "15% trail from fill": ExitPolicy(trail=.15),
    "20% trail from fill": ExitPolicy(trail=.20),
    "Fixed 15% loss floor": ExitPolicy(fixed_loss=.15),
    "Gain ladder": ExitPolicy(fixed_loss=.15, ladder=((.20, 0), (.35, .10), (.50, .25))),
}
EXECUTIONS = (("next_open", 5), ("next_close", 5), ("next_open", 25))
WINDOWS = (("Full", None, None), ("2016–2019", "2016-01-01", "2019-12-31"),
           ("2020–2022", "2020-01-01", "2022-12-31"),
           ("2023–latest", "2023-01-01", None))


def filled_trades(data, result):
    """Use actual modeled exit fills and closes available before the exit."""
    fills = result.fills.reset_index(drop=True)
    entries = fills.loc[fills.new_asset == "TQQQ"]
    for index, entry in entries.iterrows():
        exit_fill = fills.iloc[index + 1] if index + 1 < len(fills) else None
        entry_date = pd.Timestamp(entry.fill_date)
        exit_date = pd.Timestamp(exit_fill.fill_date) if exit_fill is not None else data.index[-1]
        entry_price = entry.new_fill_price
        exit_price = exit_fill.old_fill_price if exit_fill is not None else data.at[exit_date, "tqqq_close"]
        closes = data.loc[entry_date:exit_date, "tqqq_close"]
        if exit_fill is not None and exit_fill.fill_type == "open":
            closes = closes.iloc[:-1]
        peak_price = max(entry_price, exit_price, closes.max())
        round_trip_cost = (1 - entry.cost_rate) * (1 - exit_fill.cost_rate) if exit_fill is not None else 1 - entry.cost_rate
        voo_entry = data.at[entry_date, "voo_" + entry.fill_type]
        voo_exit = data.at[exit_date, "voo_" + exit_fill.fill_type] if exit_fill is not None else data.at[exit_date, "voo_close"]
        yield {
            "entry": entry_date, "exit_or_mark": exit_date,
            "exit_signal": exit_fill.signal_date if exit_fill is not None else None,
            "status": "Closed" if exit_fill is not None else "Open",
            "exit_reason": exit_fill.reason if exit_fill is not None else None,
            "entry_price": entry_price, "exit_or_mark_price": exit_price, "peak_price": peak_price,
            "peak_to_exit_pct": (exit_price / peak_price - 1) * 100,
            "tqqq_gross_pct": (exit_price / entry_price - 1) * 100,
            "net_pct": (exit_price / entry_price * round_trip_cost - 1) * 100,
            "voo_pct": (voo_exit / voo_entry - 1) * 100,
            "excess_pp": (exit_price / entry_price * round_trip_cost - voo_exit / voo_entry) * 100,
        }


def recent_episode(data, baseline, policy, entry_date, signal_date, standing=False, slippage=0):
    """Same-entry replay without reentry, valued at one common closing date."""
    entry = data.at[entry_date, "tqqq_open"]
    baseline_peak = data.at[signal_date, "tqqq_close"]
    peak = entry
    record_seen = False
    pending = False
    exit_date = None
    reason = ""
    path = data.loc[entry_date:]
    for day, bar in path.iterrows():
        if pending:
            exit_date, exit_price, voo_fill = day, bar.tqqq_open, bar.voo_open
            break
        if standing:
            floor = entry * (1 - policy.fixed_loss) if policy.fixed_loss else peak * (1 - policy.trail)
            if bar.tqqq_low <= floor:
                reason = "Open below stop" if bar.tqqq_open <= floor else "Day low touched stop"
                exit_date = day
                exit_price = min(bar.tqqq_open, floor) * (1 - slippage)
                break
        peak = max(peak, bar.tqqq_close)
        if standing:
            continue
        baseline_peak = max(baseline_peak, bar.tqqq_close)
        signal = baseline.frame.loc[day]
        record_seen = record_seen or signal.is_new_ath
        below_sma = signal.spx_close < signal.spx_sma
        if policy.trail or policy.fixed_loss:
            reason = policy.custom_exit(FilledExitContext(bar.tqqq_close, entry, peak, below_sma))
        elif policy.mode == "trend_failure" and below_sma:
            reason = "S&P below SMA"
        elif policy.mode == "sell_at_ath" and signal.is_new_ath:
            reason = "S&P closing record"
        elif policy.mode == "ath_trailing_close" and record_seen and bar.tqqq_close <= baseline_peak * .90:
            reason = "Baseline trailing exit"
        if reason:
            exit_signal = day
            pending = True

    current = path.iloc[-1]
    ending = exit_price if exit_date is not None else current.tqqq_close
    growth = ending / entry
    account_growth = None if standing else growth * .999
    if not standing and exit_date is not None:
        account_growth *= .999 * current.voo_close / voo_fill
    return {
        "entry_date": entry_date, "entry_price": entry,
        "exit_signal": exit_signal if pending else None, "exit_date": exit_date,
        "exit_reason": reason, "exit_or_mark_price": ending,
        "tqqq_gross_pct": (growth - 1) * 100,
        "peak_to_exit_pct": (ending / max(peak, ending) - 1) * 100,
        "account_net_to_common_close_pct": (account_growth - 1) * 100 if account_growth is not None else None,
    }


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    snapshot = UPDATE / "data_snapshot.csv"
    manifest = json.loads((UPDATE / "manifest.json").read_text())
    digest = lambda path: sha256(path.read_bytes()).hexdigest()
    assert digest(snapshot) == manifest["sha256_csv"]
    data = pd.read_csv(snapshot, index_col="Date", parse_dates=True, float_precision="round_trip")
    assert len(data) == manifest["rows"] and data.index[-1].date().isoformat() == manifest["end"]
    base_config = ResearchConfig(**manifest["parameters"])
    pd.DataFrame([{"policy": key, **asdict(policy)} for key, policy in POLICIES.items()]).to_csv(output / "rules.csv", index=False)
    summaries, trade_rows = [], []
    for execution, cost in EXECUTIONS:
        for label, policy in POLICIES.items():
            config = replace(base_config, execution=execution, cost_bps_per_leg=cost, exit_mode=policy.mode)
            rule = policy.custom_exit if policy.trail or policy.fixed_loss else None
            result = simulate_strategy(data, config, filled_exit_rule=rule)
            trades = pd.DataFrame(filled_trades(data, result))
            tags = {"policy": label, "execution": execution, "cost_bps_per_leg": cost}
            if label == "Baseline" and (execution, cost) == EXECUTIONS[0]:
                baseline = result
            trade_rows.append(trades.assign(**tags))
            for window, start, end in WINDOWS:
                summary = score_window(result, start, end)
                frame = result.frame.loc[start:end]
                strategy = (1 + frame.strategy_return).cumprod()
                voo = (1 + frame.voo_return).cumprod()
                dates = trades.exit_or_mark.between(start or data.index[0], end or data.index[-1])
                closed = trades.loc[dates & trades.status.eq("Closed")]
                summaries.append({
                    **tags, "window": window,
                    "cagr_pct": (strategy.iloc[-1] ** (252 / len(frame)) - 1) * 100,
                    "max_drawdown_pct": ((strategy / strategy.cummax().clip(lower=1)).min() - 1) * 100,
                    "annual_vol_pct": frame.strategy_return.std() * 252 ** .5 * 100,
                    "voo_cagr_pct": (voo.iloc[-1] ** (252 / len(frame)) - 1) * 100,
                    "voo_max_drawdown_pct": ((voo / voo.cummax().clip(lower=1)).min() - 1) * 100,
                    "annualized_excess_pp": (strategy.iloc[-1] ** (252 / len(frame)) - voo.iloc[-1] ** (252 / len(frame))) * 100,
                    "full_position_turnover": summary["Turnover"],
                    "closed_episodes": len(closed),
                    "median_peak_to_exit_pct": closed.peak_to_exit_pct.median(),
                    "worst_peak_to_exit_pct": closed.peak_to_exit_pct.min(),
                    "median_excess_pp": closed.excess_pp.median(),
                    "beat_voo_pct": 100 * (closed.excess_pp > 0).mean(),
                })
    pd.DataFrame(summaries).to_csv(output / "comparison.csv", index=False)
    pd.concat(trade_rows, ignore_index=True).to_csv(output / "episode_ledger.csv", index=False)

    last_entry = baseline.fills.loc[baseline.fills.new_asset == "TQQQ"].iloc[-1]
    entry_date, signal_date = pd.Timestamp(last_entry.fill_date), pd.Timestamp(last_entry.signal_date)
    recent = [{"policy": key, **recent_episode(data, baseline, policy, entry_date, signal_date)}
              for key, policy in POLICIES.items()]
    assert recent[0]["exit_date"] == pd.Timestamp(baseline.fills.iloc[-1].fill_date)
    for key in ("Fixed 15% loss floor", "15% trail from fill"):
        for slip in (0, .005, .01):
            recent.append({
                "policy": f"{key} standing, {slip:.1%} slippage",
                **recent_episode(data, baseline, POLICIES[key], entry_date, signal_date, standing=True, slippage=slip),
            })
    pd.DataFrame(recent).to_csv(output / "latest_matched_entry.csv", index=False)
    path = data.loc[entry_date:, ["spx_close", "tqqq_open", "tqqq_close", "tqqq_low", "voo_close"]]
    path = path.join(baseline.frame[["active_asset", "target_asset", "spx_sma", "is_new_ath", "tqqq_trailing_stop_level", "event"]])
    path.to_csv(output / "latest_episode_path.csv")
    provenance = {
        "snapshot": str(snapshot.relative_to(ROOT)), "snapshot_sha256": digest(snapshot),
        "source": manifest["source"], "retrieved_at_utc": manifest["retrieved_at_utc"],
        "coverage": [manifest["start"], manifest["end"]], "sessions": len(data),
        "updated_code_revision": subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip(),
        "engine_sha256": digest(Path(engine.__file__)), "runner_sha256": digest(Path(__file__)),
        "base_config": asdict(base_config), "executions": EXECUTIONS, "windows": WINDOWS,
        "policies": {key: asdict(policy) for key, policy in POLICIES.items()},
        "generated_at_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "evidence_sha256": {file.name: digest(file) for file in sorted(output.glob("*.csv"))},
    }
    (output / "manifest.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python reproduce.py NEW_OUTPUT_DIRECTORY")
    destination = Path(sys.argv[1]).resolve()
    if destination.exists() and any(destination.iterdir()):
        raise SystemExit("Choose a new or empty output directory.")
    main(destination)
