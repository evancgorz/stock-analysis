# Optional TQQQ dashboard

The cockpit, market snapshot, grid search, exit tests, and robustness pages are preserved and use the packaged calculation code.

From the repository root:

```powershell
python -m pip install -e '.[app]'
python -m streamlit run apps/tqqq-dashboard/app.py
```

Alternatively run `apps/tqqq-dashboard/run_dashboard.ps1`. It starts only when launched. Settings and recommendation/fill records now live in ignored `local/`; existing settings were moved there.

[Strategy rules](../../strategies/play_the_dip/SPEC.md), [reports](../../reports/play_the_dip/), [hosting status](HOSTING.md). Dashboard research inputs remain interactive; the chat command uses the frozen baseline.
