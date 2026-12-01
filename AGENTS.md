# Stock analysis workspace

Multiple strategies, independent projects, and different analysis workflows belong here. Chat is the default interface. Keep the optional dashboard under `apps/`; do not deploy or start it unless requested.

## Resolve requests
- Read `analysis/README.md` to select the workflow and response template.
- For strategy work, read `strategies/README.md` and its specification, validation status, and backlog. Play the Dip is the default for "the current strategy". Clarify only when identity or necessary inputs remain ambiguous.
- For projects, read `projects/README.md` and the matching brief, findings, and experiment log. Continue saved work rather than relying on chat history alone.
- New project/strategy requests authorize creating files, but do not authorize silently promoting research rules into an existing strategy.

## Routine updates
Run `python -m stock_analysis update play-the-dip`. Present the report concisely and link its Markdown artifact. Use shared code; do not manually estimate strategy state from headlines.

Default to the latest completed NYSE session in America/New_York. Include date, source, freshness, policy/version, model position and target, changes since the previous compatible update, timing, levels, next trigger, and limitations. Stale/incomplete data cannot support confirmed actions. Never use historical `--end` output as a current instruction.

Never infer actual holdings, account size, or fills from model positions or UI defaults. Use explicitly supplied account inputs from `local/` when relevant, identify their as-of date, and keep them separate from simulation. Recommendations are not fills. Do not execute trades.

## Research
Use the matching template. Common requirements: question, date, sources, evidence, assumptions, limitations, conclusion, saved artifacts. Browse for current financial facts; prefer primary sources. Distinguish facts, model results, and judgment.

Create projects with `python -m stock_analysis project <slug> --question "..."`. Maintain `BRIEF.md`, `EXPERIMENTS.md`, and `FINDINGS.md`, including inconclusive results. Save evidence under project `artifacts/<date>/<run>/` or `reports/<strategy>/<session>/<run>/`. Do not overwrite evidence. Record revision, parameters, coverage, source/retrieval time, and hashes for quantitative runs.

Compare equivalent periods, benchmarks, execution assumptions, and costs. Preserve the Play the Dip frozen baseline and prospective validation gate. Challengers stay research-only until explicitly promoted by the user.

## Development
Install with `python -m pip install -e .`; use `.[app]` for the dashboard. Run `python -m unittest discover -s tests` for calculation/workflow changes. Core must run without Streamlit. Update imports, launchers, docs, and paths together.

Keep private state, caches, and journals out of Git. Consult `apps/tqqq-dashboard/HOSTING.md` before hosting work. No automatic deployment or recurring updates are configured.
