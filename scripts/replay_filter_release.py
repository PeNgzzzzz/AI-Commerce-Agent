"""Replay an archived category study with its recorded service and scorer."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from eval.transfer_protocol import ROOT
from eval.transfer_snapshot import snapshot


def supply_inputs(source: Path, copy: Path):
    """Expose data and unchanged support files without replacing any restored file."""
    for path in source.iterdir():
        if path.name.startswith(".") or path.name == "__pycache__":
            continue
        target = copy / path.name
        if not target.exists():
            target.symlink_to(path, target_is_directory=path.is_dir())
        elif path.is_dir() and not target.is_symlink():
            supply_inputs(path, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=("filters", "triples", "interruptions", "returns", "revisits"))
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--dir", type=Path, help="Record and grade a fresh run outside the archives")
    action.add_argument("--inspect", help="Show one recorded return or interruption")
    action.add_argument(
        "--rebuild-intent", type=Path, help="Retrain the original return model with its parser"
    )
    args = parser.parse_args()
    service = {"triples": "filters", "revisits": "returns"}.get(args.study, args.study)
    module = {
        "filters": "eval.filter_study",
        "triples": "scripts.check_topic_triples",
        "interruptions": "eval.interruption_study",
        "returns": "eval.interruption_study",
        "revisits": "eval.revisits",
    }[args.study]
    if args.dir and args.dir.resolve().is_relative_to(ROOT / "eval/results"):
        parser.error("Do not overwrite any published study")
    if args.inspect and args.study not in {"returns", "interruptions"}:
        parser.error("Choose returns or interruptions to inspect a recorded episode")
    if args.rebuild_intent:
        output = args.rebuild_intent.resolve()
        if args.study != "returns" or any(
            output.is_relative_to(ROOT / folder) for folder in ("eval/results", "backend/data")
        ):
            parser.error("Choose returns and write outside the published models")
    with snapshot(service) as folder:
        supply_inputs(ROOT / "eval", folder / "eval")
        (folder / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)

        def run(*options, entry=module):
            subprocess.run(
                [sys.executable, "-m", entry, *options],
                cwd=folder,
                env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
                check=True,
            )

        if args.inspect:
            run("--inspect", args.inspect)
        elif args.rebuild_intent:
            run(
                "--intent-only",
                "--output",
                str(output),
                "--cache",
                str(ROOT / "backend/.artifacts/qwen-policy-features"),
                entry="eval.train_context",
            )
        elif args.dir:
            outside = str(args.dir.resolve())
            run("--run", "all", "--dir", outside)
            run("--report", "--dir", outside)
            if args.study == "returns":
                run("--run", "all", "--dir", outside, entry="eval.return_decisions")
                run("--report", "--dir", outside, entry="eval.return_decisions")
            if args.study in {"interruptions", "returns"}:
                run("--study", args.study, "--dir", outside, entry="scripts.plot_planner")
        else:
            run("--verify")
            if args.study == "returns":
                run("--verify", entry="eval.return_decisions")
            if args.study in {"interruptions", "returns"}:
                run("--study", args.study, "--verify", entry="scripts.plot_planner")


if __name__ == "__main__":
    main()
