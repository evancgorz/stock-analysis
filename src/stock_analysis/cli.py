"""Small entry point for recurring updates and independent research projects."""
import argparse
from pathlib import Path
import re
import sys

from stock_analysis.paths import ROOT


def create_project(slug: str, question: str) -> Path:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", slug) or slug in {"con", "prn", "aux", "nul"} or re.fullmatch(r"(?:com|lpt)[1-9]", slug):
        raise ValueError("Use a lowercase project name separated by hyphens, not a reserved device name.")
    folder = ROOT / "projects" / slug
    folder.mkdir(parents=True, exist_ok=False)
    for source in (ROOT / "projects" / "_template").glob("*.md"):
        text = source.read_text(encoding="utf-8").replace("{{project}}", slug).replace("{{question}}", question)
        (folder / source.name).write_text(text, encoding="utf-8")
    (folder / "artifacts").mkdir()
    return folder


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    update = commands.add_parser("update", help="Generate and save the baseline Play the Dip update")
    update.add_argument("strategy", choices=["play-the-dip"])
    update.add_argument("--snapshot", type=Path, help="Use saved bars instead of downloading")
    update.add_argument("--end", help="Historical completed-session analysis, YYYY-MM-DD")
    update.add_argument("--output", type=Path)
    project = commands.add_parser("project", help="Create a research project from the template")
    project.add_argument("slug")
    project.add_argument("--question", required=True)
    args = parser.parse_args()
    try:
        if args.command == "project":
            print(create_project(args.slug, args.question))
        else:
            from stock_analysis.reporting.update import render_update, run_update
            report, folder = run_update(snapshot=args.snapshot, end=args.end, output=args.output)
            print(render_update(report))
            print(f"Saved report: {folder / 'analysis.md'}")
    except (ValueError, FileExistsError) as exc:
        parser.exit(2, f"Analysis could not be completed: {exc}\n")
