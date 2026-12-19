"""Verify a retrained checkpoint independently of the order of NPZ entries."""

import argparse
import json
from pathlib import Path

import numpy as np

from backend.context_policy import CHECKPOINT
from eval.generalization import sha


def check_arrays(reference, rebuilt):
    if reference.resolve() == rebuilt.resolve():
        raise ValueError("Use a separate output path for retraining")
    with np.load(reference, allow_pickle=False) as old, np.load(rebuilt, allow_pickle=False) as new:
        if sorted(old.files) != sorted(new.files):
            raise ValueError("Checkpoint keys differ")
        for key in old.files:
            a, b = old[key], new[key]
            if a.dtype != b.dtype or a.shape != b.shape or a.tobytes() != b.tobytes():
                raise ValueError(f"Different checkpoint entry {key}")
        return len(old.files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rebuilt", type=Path)
    parser.add_argument("--binding", action="store_true")
    args = parser.parse_args()
    study = "bindings" if args.binding else "returns"
    record = Path(__file__).resolve().parents[1] / "eval/results" / study / "protocol.json"
    reference = CHECKPOINT if args.binding else record.parent / "versions" / CHECKPOINT.name
    if json.loads(record.read_text())["context_sha256"] != sha(reference):
        raise ValueError("The reference checkpoint does not match the frozen study")
    size = check_arrays(reference, args.rebuilt)
    print(f"All {size} checkpoint entries match the frozen study, including labels and weights.")


if __name__ == "__main__":
    main()
