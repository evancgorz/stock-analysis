"""Reproducible baseline updates for chat and disk; no Streamlit dependency."""
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

import pandas as pd

from stock_analysis.data.market import download_market_data
from stock_analysis.data.sessions import completed_session, session_freshness
from stock_analysis.paths import REPORTS_DIR, ROOT
from stock_analysis.strategies.play_the_dip.daily_signal import build_recommendation
from stock_analysis.strategies.play_the_dip.engine import ResearchConfig, build_data_manifest, simulate_strategy
from stock_analysis.strategies.play_the_dip.logic import STRATEGY_VERSION
from stock_analysis.strategies.play_the_dip.policy import get_policy, next_condition
from stock_analysis.reporting.decision_journal import record_recommendation


def _previous(output: Path, report: dict):
    candidates = []
    for path in output.glob("*/*/analysis.json"):
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            continue
        if not isinstance(item, dict) or not item.get("generated_at_utc"):
            continue
        if (item.get("strategy_version") == report["strategy_version"]
                and item.get("parameters") == report["parameters"]
                and item.get("historical") == report["historical"]
                and item.get("session", "") <= report["session"]):
            candidates.append(item)
    return max(candidates, key=lambda item: item["generated_at_utc"]) if candidates else None


def render_update(report: dict) -> str:
    levels = report["levels"]
    changes = report["changes"]
    changed = "; ".join(changes) if changes else "No tracked model-state changes since the previous saved update."
    stop = levels["trailing_stop"]
    stop_text = f"{stop:,.2f}" if stop is not None else "Not armed"
    return f'''# Play the Dip update — {report["session"]}

**Model signal:** {report["action"]}

| Item | Status |
| --- | --- |
| As of | Completed session {report["session"]}; expected {report["freshness"]["expected_session"]} |
| Data | {report["data_source"]}; {report["freshness"]["status"]} |
| Generated | {report["generated_at_utc"]} |
| Strategy | Version {report["strategy_version"]}; frozen baseline |
| Model position → target | {report["active_asset"]} → {report["target_asset"]} |
| Phase | {report["phase"]} |
| Signal event | {report["signal_event"] or "No new event"} |
| Timing | {report["timing"]} |
| Actual holdings | Unknown; model positions do not establish executed trades |

**What changed:** {changed}

| Key level | Value |
| --- | ---: |
| S&P 500 total-return index close | {levels["signal_close"]:,.2f} |
| 200-session SMA | {levels["sma"]:,.2f} |
| Distance from SMA | {report["distance_to_sma"]:.2%} |
| Entry threshold | {levels["entry"]:,.2f} |
| Reset threshold | {levels["reset"]:,.2f} |
| TQQQ trailing close level | {stop_text} |

**Next trigger:** {report["next_trigger"]}

**Limitations:** {" ".join(report["limitations"])}

{report["source_note"]} Parameters, code revision, and data hash are in `manifest.json`; exact input bars are in `data_snapshot.csv`.
'''


def run_update(*, snapshot=None, end=None, output=None, as_of=None):
    expected = completed_session(as_of)
    historical = end is not None
    if end:
        requested = pd.Timestamp(end).normalize()
        if requested > expected:
            raise ValueError("End date is later than the latest completed session.")
        expected = completed_session(requested + pd.Timedelta(hours=23))
    if snapshot:
        data = pd.read_csv(snapshot, index_col=0, parse_dates=True)
    else:
        data = download_market_data(pd.Timestamp("2010-02-11"), expected)
    data.index = pd.DatetimeIndex(data.index).tz_localize(None).normalize()
    if data.index.has_duplicates or not data.index.is_monotonic_increasing:
        raise ValueError("Market bars must have unique, ascending session dates.")
    data = data.loc[data.index <= expected].copy()
    if data.empty:
        raise ValueError("No completed daily bars available.")
    config = ResearchConfig()
    if len(data) < config.sma_window:
        raise ValueError("Insufficient completed history for the 200-session SMA.")
    if data.index[0] > pd.Timestamp("2010-09-09"):
        raise ValueError("Baseline state requires full common TQQQ/VOO history (2010-09-09 or earlier).")
    result = simulate_strategy(data, config)
    if result.frame.empty:
        raise ValueError("Insufficient history for a valid strategy state.")
    freshness = session_freshness(data.index, expected)
    report = build_recommendation(result.frame, freshness)
    latest = result.frame.iloc[-1]
    stop = latest.get("tqqq_trailing_stop_level")
    report.update({
        "strategy": "play_the_dip", "policy_key": "baseline", "historical": historical,
        "data_source": "Supplied snapshot; original retrieval unverified" if snapshot else "Yahoo Finance via yfinance, adjusted daily bars",
        "source_note": "Input: supplied CSV snapshot; consult its original provenance." if snapshot else "Source: https://finance.yahoo.com/ (yfinance, auto_adjust=True).",
        "parameters": asdict(config),
        "timing": "Next trading session open" if freshness["status"] == "fresh" else "Refresh data; no confirmed action",
        "levels": {"signal_close": float(latest["spx_close"]), "sma": float(latest["spx_sma"]),
                   "entry": float(latest["spx_sma"]) * (1 + config.upper_band),
                   "reset": float(latest["spx_sma"]) * (1 + config.lower_band),
                   "trailing_stop": float(stop) if pd.notna(stop) else None},
        "next_trigger": next_condition(latest, get_policy("baseline"), config.upper_band, config.lower_band),
        "limitations": ["Actual holdings and fills have not been supplied.",
                        "Research baseline; prospective paper validation remains required.",
                        "Close-confirmed signals assume next-session open execution; gaps and taxes can affect outcomes.",
                        "State is reconstructed from full common adjusted TQQQ/VOO history; earlier signal history is outside this model."],
    })
    if historical:
        report["action"] = "Historical model signal: " + str(report["action"])
        report["timing"] = "Historical simulation only; no current trade instruction"
    elif freshness["status"] == "fresh" and report["active_asset"] == report["target_asset"]:
        report["timing"] = "No new model order"
    if snapshot:
        report["limitations"].append("Input is a supplied snapshot; its original retrieval time and revisions are unverified.")
    if freshness.get("missing_sessions"):
        report["limitations"].append(f"{len(freshness['missing_sessions'])} exchange sessions are missing from the input history; model state is unconfirmed.")
    output = Path(output) if output is not None else REPORTS_DIR
    previous = _previous(output, report)
    report["changes"] = ([f"{key}: {previous.get(key)} → {report[key]}" for key in
                          ("active_asset", "target_asset", "phase", "action") if previous.get(key) != report[key]]
                         if previous else ["First saved update for this version, parameter set, and analysis mode."])
    report["previous_generated_at_utc"] = previous["generated_at_utc"] if previous else None
    manifest = build_data_manifest(data)
    try:
        revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        dirty = bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True))
    except (OSError, subprocess.CalledProcessError):
        revision, dirty = None, None
    snapshot_text = data.to_csv(date_format="%Y-%m-%d")
    manifest.update({"code_revision": revision, "working_tree_dirty": dirty,
                     "source": str(Path(snapshot).resolve()) if snapshot else "Yahoo Finance via yfinance, auto_adjust=True",
                     "generated_at_utc": report["generated_at_utc"], "parameters": asdict(config),
                     "snapshot_sha256": hashlib.sha256(snapshot_text.encode("utf-8")).hexdigest()})
    if snapshot:
        manifest["retrieved_at_utc"] = None
        manifest["adjustment_note"] = "Input is a supplied snapshot; confirm adjustments from its original provenance."
    folder = output / report["session"] / datetime.now(timezone.utc).strftime("%H%M%S-%f")
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "analysis.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, allow_nan=False), encoding="utf-8")
    (folder / "data_snapshot.csv").write_text(snapshot_text, encoding="utf-8", newline="\n")
    (folder / "analysis.md").write_text(render_update(report), encoding="utf-8")
    if not historical and freshness["status"] == "fresh":
        record_recommendation(report)
    return report, folder
