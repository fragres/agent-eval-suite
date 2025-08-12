import asyncio
import json
import sys
from pathlib import Path

import click

from .loader import load_yaml
from .report import EvalReport


@click.group()
def cli():
    """agent-eval-suite CLI."""


@cli.command()
@click.argument("cases_file")
@click.option("--agent", required=True, help="Python import path to async agent fn (module:fn)")
@click.option("--concurrency", default=4, show_default=True)
@click.option("--output", default=None, help="Write JSON report to file")
@click.option("--tag", default=None, help="Only run cases with this tag")
def run(cases_file, agent, concurrency, output, tag):
    """Run evaluation cases against an agent."""
    import importlib

    mod_path, fn_name = agent.rsplit(":", 1)
    mod = importlib.import_module(mod_path)
    agent_fn = getattr(mod, fn_name)

    from .runner import Runner
    cases = load_yaml(cases_file)
    if tag:
        cases = [c for c in cases if tag in c.tags]
    if not cases:
        click.echo("No cases to run.")
        sys.exit(0)

    runner = Runner(agent_fn)
    results = asyncio.run(runner.run_all(cases, concurrency=concurrency))
    report = EvalReport(results)
    report.print_summary()

    if output:
        Path(output).write_text(report.to_json())
        click.echo(f"Report written to {output}")

    sys.exit(0 if report.failed == 0 else 1)



@cli.command()
@click.argument("baseline_run_id")
@click.argument("current_run_id")
@click.option("--db", default="eval_results.sqlite")
def diff(baseline_run_id, current_run_id, db):
    """Show cases that regressed between two runs."""
    from .store import ResultStore
    store = ResultStore(db)
    regressions = store.regressions(current_run_id, baseline_run_id)
    if not regressions:
        click.echo("No regressions.")
        return
    click.echo(f"Regressions vs {baseline_run_id}:")
    for case_id in regressions:
        click.echo(f"  - {case_id}")
    sys.exit(1)
