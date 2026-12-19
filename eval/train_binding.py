"""Train per-mention readouts for the target search and the owner of borrowed filters."""

from __future__ import annotations

import argparse
import hashlib
import json
from itertools import chain
from os.path import commonprefix
from pathlib import Path

import numpy as np

from backend.constraints import CatalogVocabulary
from backend.context_policy import (
    CHECKPOINT,
    SPAN_ACTIONS,
    SPAN_ROLES,
    SPAN_SOURCES,
    named_spans,
    span_network,
    token_spans,
)
from backend.embeddings import load_catalog
from backend.qwen import QWEN, REVISION
from backend.qwen_policy import prompt

from .context_tokens import key, prepare
from .generalization import sha
from .intent_examples import intent_batches
from .ownership_examples import owner_batches
from .train_context import READOUT_SEEDS


def training_data(*, owner=False):
    # The same utterance is often paired with several possible histories.
    # This readout conditions only on Qwen tokens. Count each distinct input once.
    vocabulary = CatalogVocabulary(load_catalog())
    batches, examples = [], {}
    for name, batch in chain(intent_batches(), owner_batches() if owner else ()):
        # Already available independent searches and recalls form the
        # negative examples for a proposed field transfer.
        if owner and name in {"timing", "errands", "detours"}:
            examples_in_batch = batch
        else:
            examples_in_batch = [
                (row, state)
                for row, state in batch
                if (getattr(row, "source", "") if owner else row.target)
            ]
        if not examples_in_batch:
            continue
        batches.append((name, examples_in_batch))
        for row, _ in examples_in_batch:
            spans = named_spans(row.message.strip(), vocabulary)
            if len(spans) != (1 if owner else 3) or len({key for _, _, key in spans}) != len(spans):
                continue
            text = prompt(row.state, row.message)
            label = (
                SPAN_SOURCES.index(row.source or ("recall" if row.treatment == "recall" else "literal"))
                if owner
                else SPAN_ROLES.index(row.target) * 2 + SPAN_ACTIONS.index(row.treatment)
            )
            if examples.setdefault(text, (spans, label)) != (spans, label):
                raise ValueError("Conflicting supervision for the same Qwen input")
    return batches, examples


def fingerprint(examples):
    return hashlib.sha256(json.dumps(examples, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def source_cues(batches):
    """Which words changed when only the filter owner changed? Training only."""
    cues = {}
    # Each block has one row per language and field combination, repeated
    # for each owner. Stated includes a third version with an explicit value.
    for name, batch in batches:
        if name not in {"selective", "limits", "owners", "possessives", "stated", "focus"}:
            continue
        stride = 6 if name in {"selective", "limits"} else 2
        sources = ("current", "saved", "literal") if name == "stated" else ("current", "saved")
        width = stride * len(sources)
        for i in range(0, len(batch), width):
            for j in range(stride):
                rows = [row for row, _ in batch[i + j : i + width : stride]]
                if tuple(row.source for row in rows) != sources or len({row.state for row in rows}) != 1:
                    raise ValueError("Incomplete or reordered owner contrasts")
                messages = [prompt(row.state, row.message) for row in rows]
                start = len(commonprefix(messages))
                suffix = len(commonprefix([text[::-1] for text in messages]))
                for text in messages:
                    end = len(text) - suffix
                    if start < end:
                        cues[text] = start, end
    return cues


def tensors(batches, examples, cache, *, owner):
    import torch
    from transformers import AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(
        QWEN, revision=REVISION, local_files_only=True, trust_remote_code=False
    )
    positions, spans, labels, ids = [], [], [], set()
    cues, boundaries = source_cues(batches) if owner else {}, []
    # Cache only raw token states. Span boundaries and labels always come from
    # the current training inputs.
    parts = prepare(batches, cache)
    # A concatenation would briefly keep two complete copies of each token
    # bank in RAM. Read the small length arrays first, then copy one shard at a time.
    files = [cache / (key(messages) + ".npz") for messages in parts]
    total = 0
    for path in files:
        with np.load(path, allow_pickle=False) as data:
            total += int(data["lengths"].sum())
    tokens, start = None, 0
    for messages, path in zip(parts, files, strict=True):
        with np.load(path, allow_pickle=False) as data:
            bank = data["tokens"]
            lengths = data["lengths"]
        offsets = tokenizer(messages, add_special_tokens=False, return_offsets_mapping=True).offset_mapping
        if bank.ndim != 2 or bank.dtype != np.int8 or len(bank) != sum(lengths) or min(lengths) < 1:
            raise ValueError("Invalid token cache")
        if tokens is None:
            tokens = np.empty((total, bank.shape[1]), dtype=bank.dtype)
        tokens[start : start + len(bank)] = bank
        del bank
        for message, n, mapping in zip(messages, lengths, offsets, strict=True):
            if message in examples and message not in ids:
                mention, label = examples[message]
                indices = token_spans(mention, mapping, message.index("\n") + 1)
                if not indices or len(mapping) != n:
                    raise ValueError("Token boundaries disagree with the frozen transformer")
                spans.append(indices)
                hint = token_spans([(*cues[message], "")], mapping, 0) if message in cues else None
                boundaries.append(hint[0] if hint else (-1, -1))
                positions.append((start, n))
                labels.append(label)
                ids.add(message)
            start += n
    if tokens is None or start != total or len(ids) != len(examples):
        raise ValueError("Missing Qwen evidence")
    return (
        torch.from_numpy(tokens),
        torch.tensor(positions, dtype=torch.long),
        torch.tensor(spans),
        torch.tensor(labels),
        torch.tensor(boundaries) if owner else None,
    )


def fit(bank, order, spans, targets, boundaries, *, seed, epochs):
    import torch
    from torch.nn import functional as F

    torch.manual_seed(seed)
    owner = spans.shape[1] == 1
    model = span_network(bank.shape[1], len(SPAN_SOURCES) if owner else len(SPAN_ACTIONS))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.025)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, epochs, eta_min=0.0002)
    for epoch in range(epochs):
        correct = 0
        for batch in torch.randperm(len(order)).split(192):
            offsets, lengths = order[batch].unbind(1)
            slots = offsets[:, None] + torch.minimum(torch.arange(lengths.max()), lengths[:, None] - 1)
            if owner:
                joint, weights = model(bank[slots], lengths, spans[batch], with_attention=True)
            else:
                joint = model(bank[slots], lengths, spans[batch])
            labels = targets[batch]
            # Compete across all six bindings. The marginal losses transfer
            # action evidence across nouns and target evidence across actions.
            loss = F.cross_entropy(joint.flatten(1), labels)
            if owner:
                # Train one head to attend to a phrase distinguishing the
                # sources. No lexical rule or hint is available at inference.
                left, right = boundaries[batch].split(1, dim=1)
                which = torch.arange(weights.shape[1])
                inside = (left <= which) & (which <= right)
                mass = (weights * inside).sum(dim=1).clamp_min(1e-8)
                valid = inside.any(dim=1)
                loss = loss - 0.4 * (mass.log() * valid).sum() / valid.sum().clamp_min(1)
            else:
                loss = loss + 0.5 * F.cross_entropy(joint.logsumexp(dim=2), labels // 2)
                loss = loss + 0.5 * F.cross_entropy(joint.logsumexp(dim=1), labels % 2)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 4.0)
            optimizer.step()
            correct += int((joint.detach().flatten(1).argmax(1) == labels).sum())
        schedule.step()
        print("Source" if owner else "Binding", seed, epoch + 1, round(correct / len(order), 4), flush=True)
    return {k: v.numpy().astype(np.float16) for k, v in model.state_dict().items()}


def train(cache, epochs, *, owner):
    batches, examples = training_data(owner=owner)
    digest = fingerprint(examples)
    print(len(examples), "distinct inputs", digest, flush=True)
    data = tensors(batches, examples, cache, owner=owner)
    if owner:
        print("Matched owner cues", int((data[-1][:, 0] >= 0).sum()), flush=True)
    members = [fit(*data, seed=s, epochs=epochs) for s in READOUT_SEEDS]
    return {
        "seeds": READOUT_SEEDS,
        "roles": ("single",) if owner else SPAN_ROLES,
        "actions": SPAN_SOURCES if owner else SPAN_ACTIONS,
        "training_sha256": digest,
        "examples": len(examples),
        "epochs": epochs,
        **{k: np.stack([model[k] for model in members]) for k in members[0]},
    }


def save(out, parent, spans, owners):
    with np.load(parent, allow_pickle=False) as data:
        if any(name.startswith(("span.", "owner.")) for name in data.files):
            raise ValueError("Start from a checkpoint without a span readout")
        parameters = dict(data)
    parameters["span.parent"] = sha(parent)
    for prefix, values in (("span.", spans), ("owner.", owners)):
        parameters.update({prefix + key: value for key, value in values.items()})
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.with_suffix(".partial").open("wb") as file:
        np.savez_compressed(file, **parameters)
    out.with_suffix(".partial").replace(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--parent", type=Path, default=Path("eval/results/returns/versions") / CHECKPOINT.name
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=12)
    parser.add_argument(
        "--cache", type=Path, default=Path("backend/.artifacts/qwen-policy-features/tokens")
    )
    args = parser.parse_args()
    if args.output.resolve() in {
        args.parent.resolve(),
        CHECKPOINT.resolve(),
    } or args.output.resolve().is_relative_to(Path(__file__).with_name("results").resolve()):
        parser.error("Use a separate output path outside the published checkpoints")
    if args.epochs < 1:
        parser.error("At least one training epoch is required")
    spans = train(args.cache, args.epochs, owner=False)
    owners = train(args.cache, args.epochs, owner=True)
    save(args.output, args.parent, spans, owners)


if __name__ == "__main__":
    main()
