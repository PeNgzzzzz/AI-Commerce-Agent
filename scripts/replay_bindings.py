"""Run the swapped-history study or its training recipe with the original parser."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from eval.transfer_protocol import ROOT
from eval.transfer_snapshot import snapshot
from scripts.replay_filter_release import supply_inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--verify", action="store_true")
    action.add_argument("--inspect", metavar="ID")
    action.add_argument(
        "--rebuild", type=Path, help="Write a new checkpoint and compare with make train-binding"
    )
    action.add_argument("--dir", type=Path, help="Reproduce all four policies and earlier replays")
    args = parser.parse_args()
    dest = args.dir or args.rebuild
    if dest:
        dest = dest.resolve()
        if any(dest.is_relative_to(ROOT / name) for name in ("eval/results", "backend/data")):
            parser.error("Write outside published traces and models")
    with snapshot("bindings") as restored:
        supply_inputs(ROOT / "eval", restored / "eval")
        (restored / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)

        def run(*options, module="eval.binding_study"):
            subprocess.run(
                [sys.executable, "-m", module, *options],
                cwd=restored,
                check=True,
                env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
            )

        if args.rebuild:
            run(
                "--output",
                dest,
                "--cache",
                ROOT / "backend/.artifacts/qwen-policy-features/tokens",
                module="eval.train_binding",
            )
        elif args.dir:
            run("--run", "all", "--dir", dest)
            run("--report", "--dir", dest)
        elif args.inspect:
            run("--inspect", args.inspect)
        else:
            run("--verify")


if __name__ == "__main__":
    main()
