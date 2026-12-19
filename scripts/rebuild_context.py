"""Recreate the context training data with the parser and state schema that produced the weights."""

import argparse
import json
import tempfile
from pathlib import Path


def inventory():
    from eval.transfer_snapshot import replay_module

    with tempfile.TemporaryDirectory() as folder:
        result = Path(folder).resolve() / "curriculum.json"
        replay_module("returns", "scripts.rebuild_context", "--inventory", str(result))
        return json.loads(result.read_bytes())


def summarize():
    # Only called inside the original training release. Later runtime fields
    # such as Context.paged change the serialized input even when set to False.
    from eval.context_protocol import RETENTION, normalized
    from eval.filter_examples import filter_batches
    from eval.intent_examples import intent_batches
    from eval.train_context import digest

    result = {}
    for name, generate in (
        ("main", RETENTION.batches),
        ("roles", filter_batches),
        ("intent", intent_batches),
    ):
        groups = list(generate())
        result[name] = {"digest": digest(groups), "count": sum(len(rows) for _, rows in groups)}
        if name == "main":
            result["messages"] = sorted(
                {normalized(row.message) for _, batch in groups for row, _ in batch}
            )
        del groups
    return result


def main():
    from eval.transfer_protocol import ROOT

    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--output", type=Path)
    mode.add_argument("--inventory", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--roles-only", action="store_true")
    args = parser.parse_args()
    if args.inventory:
        with args.inventory.open("x", encoding="utf-8") as out:
            json.dump(summarize(), out, ensure_ascii=False)
        return

    from eval.transfer_snapshot import replay_module

    output = args.output.resolve()
    if any(output.is_relative_to(ROOT / folder) for folder in ("backend/data", "eval/results")):
        parser.error("Choose an output outside published models and recordings")
    cache = ROOT / "backend/.artifacts/qwen-policy-features"
    flags = ["--roles-only"] if args.roles_only else []
    replay_module("returns", "eval.train_context", "--output", output, "--cache", cache, *flags)


if __name__ == "__main__":
    main()
