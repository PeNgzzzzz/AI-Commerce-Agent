"""Run the archived search and price validation study with its own service."""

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
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inspect", metavar="ID")
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--dir", type=Path)
    mode.add_argument(
        "--replicas",
        choices=("topics", "triples", "interruptions", "returns", "revisits", "bindings", "reopens"),
    )
    args = parser.parse_args()
    dest = args.dir.resolve() if args.dir else None
    if dest and dest.is_relative_to(ROOT / "eval/results"):
        parser.error("Choose an unpublished output directory")
    with snapshot("limits") as root:
        supply_inputs(ROOT / "eval", root / "eval")
        (root / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)

        def run(*options, module="eval.reopen_study"):
            subprocess.run(
                [sys.executable, "-m", module, *options],
                cwd=root,
                check=True,
                env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
            )

        if args.replicas:
            flags = [] if args.replicas == "topics" else ["--" + args.replicas]
            run(*flags, module="scripts.check_topic_replicas")
        elif dest:
            run("--run", "all", "--dir", dest)
            run("--report", "--dir", dest)
        elif args.inspect:
            run("--inspect", args.inspect)
        else:
            run("--verify")


if __name__ == "__main__":
    main()
