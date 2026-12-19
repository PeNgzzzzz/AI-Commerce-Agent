"""Fit a small supervised readout on the pinned Qwen backbone using the shopping curriculum."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from backend.qwen import REVISION, Qwen
from backend.qwen_policy import FEATURE_VERSION, HEADS, WEIGHTS, encode, prompt

from .policy_examples import samples


def embeddings(examples, cache):
    messages = [prompt(x.state, x.message) for x in examples]
    version = hashlib.sha256((REVISION + FEATURE_VERSION).encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    files = [cache / (hashlib.sha256((version + msg).encode()).hexdigest() + ".npy") for msg in messages]
    order = sorted(range(len(messages)), key=lambda i: len(messages[i]))
    qwen = None
    for offset in range(0, len(order), 24):
        group = order[offset : offset + 24]
        if all(files[i].exists() for i in group):
            continue
        if qwen is None:
            qwen = Qwen()
        vectors = encode(qwen, [messages[i] for i in group])
        for i, vector in zip(group, vectors, strict=True):
            np.save(files[i], vector, allow_pickle=False)
        if offset % 240 == 0:
            print("Encoded", offset + len(group), "of", len(order), flush=True)
    return np.stack([np.load(p, allow_pickle=False) for p in files])


def fit(rows, hidden):
    """Multi-output ridge regression on centered contextual features, with an unpenalized bias."""
    from backend.qwen_policy import features

    mean = hidden.mean(axis=0)
    std = hidden.std(axis=0).clip(min=1e-5)
    x = features(hidden, mean, std)
    params = {"center": mean, "scale": std, "version": FEATURE_VERSION, "revision": REVISION}
    groups = {}
    for head in HEADS:
        subset = tuple(i for i, r in enumerate(rows) if getattr(r, head))
        groups.setdefault(subset, []).append(head)
    for subset, heads in groups.items():
        blocks = []
        for head in heads:
            labels, y = np.unique([getattr(rows[i], head) for i in subset], return_inverse=True)
            params[head + "_labels"] = labels
            blocks.append(np.eye(len(labels), dtype=np.float32)[y])
            print(head, len(subset), "examples", len(labels), "classes", flush=True)
        targets = np.hstack(blocks)
        inputs = x[list(subset)]
        x_bar = inputs.mean(axis=0)
        y_bar = targets.mean(axis=0)
        inputs = inputs - x_bar
        dual = inputs.shape[0] < inputs.shape[1]
        gram = inputs @ inputs.T if dual else inputs.T @ inputs
        gram.flat[:: len(gram) + 1] += 0.15
        weight = (
            inputs.T @ np.linalg.solve(gram, targets - y_bar)
            if dual
            else np.linalg.solve(gram, inputs.T @ (targets - y_bar))
        )
        matrix = np.vstack((weight, y_bar - x_bar @ weight)).astype(np.float16)
        offset = 0
        for head, block in zip(heads, blocks, strict=True):
            params[head + "_weight"] = matrix[:, offset : offset + block.shape[1]]
            offset += block.shape[1]
    return params


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("backend/.artifacts/qwen-policy-features"))
    parser.add_argument("--output", type=Path, default=WEIGHTS)
    args = parser.parse_args()
    examples = list(samples())
    # Keep the original batches stable when extending the curriculum. Old
    # cached encodings then agree with a cold rebuild using the same libraries.
    initial = list(samples(expanded=False))
    if examples[: len(initial)] != initial:
        raise ValueError("The revision set must extend the original curriculum")
    encoded = np.concatenate(
        [embeddings(initial, args.cache), embeddings(examples[len(initial) :], args.cache / "revisions")]
    )
    weights = fit(examples, encoded)
    training = json.dumps([vars(row) for row in examples], sort_keys=True).encode()
    weights["training_sha256"] = hashlib.sha256(training).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tmp = args.output.with_suffix(".partial")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, **weights)
    tmp.replace(args.output)
    print("Policy written to", args.output, len(examples), "examples")


if __name__ == "__main__":
    main()
