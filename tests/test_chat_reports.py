import json
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from stock_analysis.cli import create_project
from stock_analysis.data.sessions import completed_session, session_freshness
from stock_analysis.paths import ROOT
from stock_analysis.reporting.update import run_update


class ChatReportTests(unittest.TestCase):
    def test_completed_sessions_respect_holidays_and_early_closes(self):
        cases = {
            "2026-07-03 17:00:00-04:00": "2026-07-02",
            "2026-11-27 12:59:00-05:00": "2026-11-25",
            "2026-11-27 13:01:00-05:00": "2026-11-27",
            "2026-10-08 09:00:00-04:00": "2026-10-07",
        }
        for timestamp, expected in cases.items():
            with self.subTest(timestamp=timestamp):
                self.assertEqual(str(completed_session(timestamp).date()), expected)

    def test_missing_expected_session_is_stale(self):
        freshness = session_freshness(pd.to_datetime(["2026-10-06"]), "2026-10-07")
        self.assertEqual(freshness["status"], "stale")

    def test_historical_report_is_saved_without_journaling_and_compares_previous(self):
        snapshot = ROOT / "reports/play_the_dip/latest/data_snapshot.csv"
        with tempfile.TemporaryDirectory() as folder, patch("stock_analysis.reporting.update.record_recommendation") as journal:
            report, output = run_update(snapshot=snapshot, end="2026-02-10", output=folder, as_of="2026-10-08 09:00")
            self.assertTrue(report["historical"])
            self.assertIn("Historical model", report["action"])
            self.assertIn("no current trade", report["timing"])
            self.assertEqual(report["session"], "2026-02-10")
            self.assertEqual(json.loads((output / "analysis.json").read_text())["parameters"]["sma_window"], 200)
            self.assertTrue((output / "data_snapshot.csv").exists())
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(hashlib.sha256((output / "data_snapshot.csv").read_bytes()).hexdigest(), manifest["snapshot_sha256"])
            second, _ = run_update(snapshot=snapshot, end="2026-02-10", output=folder, as_of="2026-10-08 09:00")
            self.assertEqual(second["changes"], [])
            journal.assert_not_called()

    def test_internal_gap_prevents_confirmed_state_even_with_latest_session(self):
        freshness = session_freshness(pd.to_datetime(["2026-10-05", "2026-10-07"]), "2026-10-07")
        self.assertEqual(freshness["status"], "stale")
        self.assertEqual(freshness["missing_sessions"], ["2026-10-06"])

    def test_old_snapshot_never_produces_live_confirmed_action(self):
        snapshot = ROOT / "reports/play_the_dip/latest/data_snapshot.csv"
        with tempfile.TemporaryDirectory() as folder, patch("stock_analysis.reporting.update.record_recommendation") as journal:
            report, _ = run_update(snapshot=snapshot, output=folder, as_of="2030-10-08 09:00")
            self.assertEqual(report["freshness"]["status"], "stale")
            self.assertTrue(report["action"].startswith("No confirmed action"))
            journal.assert_not_called()

    def test_project_creation_preserves_existing_work_and_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as folder:
            task_root = Path(folder)
            template = task_root / "projects/_template"
            template.mkdir(parents=True)
            (template / "BRIEF.md").write_text("{{project}}: {{question}}")
            with patch("stock_analysis.cli.ROOT", task_root):
                created = create_project("defensive-assets", "What reduces risk?")
                self.assertIn("What reduces risk?", (created / "BRIEF.md").read_text())
                with self.assertRaises(FileExistsError):
                    create_project("defensive-assets", "Changed")
                for slug in ["../escape", "con", "com1"]:
                    with self.assertRaises(ValueError):
                        create_project(slug, "Question")


if __name__ == "__main__":
    unittest.main()
