"""Replay real decisions under paired changes to one input or one model output."""

import argparse
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from eval import clauses

ARMS = ("repeat", clauses.CONTROL, "hide-topics", "hide-message", "rules")
NOTE = (
    "Old-weights disables the new clause, sequence and attribute classifiers. "
    "The other classifiers and the executor stay fixed. "
    "The protocol checks that all earlier weights match the archived checkpoint."
)


def intervene(context, arm):
    if not context.clauses or not context.orders or not context.attributes:
        raise ValueError("Expected clause, sequence and attribute classifiers")
    if arm == clauses.CONTROL:
        return patch.multiple(context, clauses=[], orders=[], attributes=None)
    return nullcontext()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--record", type=Path)
    actions.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    from eval.transfer_snapshot import replay_module

    if args.record and args.record.resolve().is_relative_to(clauses.ARCHIVE.parent):
        parser.error("Choose an output path outside the archive")
    action = ["--record", str(args.record.resolve())] if args.record else ["--verify"]
    replay_module(clauses.LATEST, "scripts.check_clause_decisions", *action)


if __name__ == "__main__":
    main()
