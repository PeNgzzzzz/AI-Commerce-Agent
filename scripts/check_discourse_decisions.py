"""Replay each return from its actual prefix with one model input or prediction changed."""

import argparse
from pathlib import Path

from eval import discourse


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--record", type=Path)
    actions.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    from eval.transfer_snapshot import replay_module

    if args.record and args.record.resolve().is_relative_to(discourse.ARCHIVE.parent):
        parser.error("Choose an output path outside the archive")
    action = ["--record", str(args.record.resolve())] if args.record else ["--verify"]
    replay_module(discourse.LATEST, "scripts.check_discourse_decisions", *action)


if __name__ == "__main__":
    main()
