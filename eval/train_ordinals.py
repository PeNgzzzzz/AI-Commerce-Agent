"""Train ordinal roles, search position and follow-up goal using shared Qwen token states."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from backend.context_policy import CHECKPOINT as PARENT
from backend.context_policy import span_network
from backend.ordinal import (
    CHECKPOINT,
    HISTORY,
    OPERATIONS,
    ROLES,
    SOURCES,
    TAGS,
    mentions,
)
from backend.qwen_policy import prompt

from .generalization import sha
from .ordinal_examples import training_data
from .train_binding import fingerprint, tensors
from .train_context import READOUT_SEEDS


def dataset():
    rows = training_data()
    width = max(len(row.roles) for row in rows)
    labels = {}
    for row in rows:
        # One whole-message span for the two global predictions followed by
        # the literal candidates. Padding has no role label and contributes no loss.
        anchor = (0, len(row.message), 0)
        spans = mentions(row.message)
        if len(spans) != len(row.roles):
            raise ValueError("Changed ordinal boundaries")
        pad = width - len(spans)
        targets = [
            HISTORY.index(row.rank) if row.rank else -100,
            OPERATIONS.index(row.goal),
            SOURCES.index(row.source) if row.source else -100,
            *row.roles,
            *([-100] * pad),
        ]
        labels[prompt(row.state, row.message)] = ([anchor, *spans, *([anchor] * pad)], targets)
    return [("ordinals", [(r, None) for r in rows])], labels


def fit(bank, order, spans, targets, *, seed, epochs):
    import torch
    from torch.nn.functional import cross_entropy

    torch.manual_seed(seed)
    model = span_network(bank.shape[1], len(TAGS))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.025)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, epochs, eta_min=0.0002)
    sizes = (len(HISTORY), len(OPERATIONS), len(SOURCES), len(ROLES))
    for epoch in range(epochs):
        counts = [0, 0, 0, 0]
        for batch in torch.randperm(len(order)).split(128):
            offsets, lengths = order[batch].unbind(1)
            slots = offsets[:, None] + torch.minimum(torch.arange(lengths.max()), lengths[:, None] - 1)
            scores = model(bank[slots], lengths, spans[batch])
            labels = targets[batch]
            history, operations, sources, roles = scores.split(sizes, dim=-1)
            tasks = (
                (history[:, 0], labels[:, 0]),
                (operations[:, 0], labels[:, 1]),
                (sources[:, 0], labels[:, 2]),
                (roles[:, 1:].reshape(-1, len(ROLES)), labels[:, 3:].flatten()),
            )
            loss = 0
            for i, (logits, truth) in enumerate(tasks):
                loss = loss + cross_entropy(logits, truth, reduction="sum") / (
                    truth != -100
                ).sum().clamp_min(1)
                counts[i] += int((logits.detach().argmax(dim=1) == truth).sum())
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 4.0)
            optimizer.step()
        schedule.step()
        print(seed, epoch + 1, counts, flush=True)
    return {k: v.numpy().astype(np.float16) for k, v in model.state_dict().items()}


def train(out: Path, cache: Path, epochs: int):
    batches, labels = dataset()
    digest = fingerprint(labels)
    print("Inputs", len(labels), digest, flush=True)
    bank, order, spans, targets, _ = tensors(batches, labels, cache, owner=False)
    tags = int((targets[:, 3:] != -100).sum())
    print("Role labels", tags, flush=True)
    members = [fit(bank, order, spans, targets, seed=seed, epochs=epochs) for seed in READOUT_SEEDS]
    values = {
        "parent": sha(PARENT),
        "shape": [bank.shape[1]],
        "examples": len(labels),
        "mentions": tags,
        "training_sha256": digest,
        "epochs": epochs,
        "ordinal.actions": TAGS,
        "ordinal.roles": ROLES,
        "ordinal.seeds": READOUT_SEEDS,
        **{"ordinal." + name: np.stack([m[name] for m in members]) for name in members[0]},
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = out.with_suffix(".partial")
    with temp.open("wb") as f:
        np.savez_compressed(f, **values)
    temp.replace(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--cache", type=Path, default=Path("backend/.artifacts/qwen-policy-features/tokens")
    )
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    if (
        args.epochs < 1
        or args.output.resolve().is_relative_to(PARENT.parent.resolve())
        or args.output.resolve().is_relative_to(Path(__file__).with_name("results").resolve())
    ):
        parser.error("Use positive epochs and a separate path outside the archives and model directory")
    train(args.output, args.cache, args.epochs)
    if args.compare:
        with np.load(CHECKPOINT, allow_pickle=False) as a, np.load(args.output, allow_pickle=False) as b:
            if set(a.files) != set(b.files) or any(not np.array_equal(a[k], b[k]) for k in a.files):
                raise ValueError("Ordinal checkpoint mismatch")
            print("Matched", len(a.files), "arrays")


if __name__ == "__main__":
    main()
