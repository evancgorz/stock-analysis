"""Completed NYSE sessions, including holidays and early closes."""
import pandas as pd
import pandas_market_calendars as mcal


def completed_session(as_of=None) -> pd.Timestamp:
    now = pd.Timestamp(as_of) if as_of is not None else pd.Timestamp.now(tz="America/New_York")
    if now.tzinfo is None:
        now = now.tz_localize("America/New_York")
    schedule = mcal.get_calendar("NYSE").schedule(
        start_date=(now - pd.Timedelta(days=30)).date(), end_date=now.date()
    )
    completed = schedule.loc[schedule["market_close"] <= now.tz_convert("UTC")]
    if completed.empty:
        raise ValueError("No completed exchange session found.")
    return pd.Timestamp(completed.index[-1]).normalize()


def session_freshness(index, expected):
    expected = pd.Timestamp(expected).normalize()
    latest = pd.Timestamp(index[-1]).tz_localize(None).normalize() if len(index) else None
    fresh = latest == expected
    missing = []
    if len(index):
        dates = pd.DatetimeIndex(index).tz_localize(None).normalize()
        sessions = mcal.get_calendar("NYSE").schedule(start_date=dates[0].date(), end_date=expected.date()).index
        missing = [day.date().isoformat() for day in sessions.difference(dates)]
        fresh = fresh and not missing
    return {
        "status": "fresh" if fresh else "stale",
        "latest_session": latest.date().isoformat() if latest is not None else None,
        "expected_session": expected.date().isoformat(),
        "missing_sessions": missing,
        "message": "Completed session history is present." if fresh else "Completed session history is incomplete; no confirmed action.",
    }
