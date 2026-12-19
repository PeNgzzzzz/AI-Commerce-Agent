"""Cache the frozen model's sentence and unpadded token features by training input."""

import hashlib
import json
from pathlib import Path

import numpy as np

from backend.qwen import REVISION, Qwen
from backend.qwen_policy import (
    FEATURE_VERSION,
    TOKEN_VERSION,
    Readout,
    encode,
    features,
    prompt,
)


def shards(batches):
    # Keep the starting batches stable when the training set grows. Equal
    # prompts can have different observed state and labels, but share raw Qwen features.
    for _, batch in batches:
        inputs = {prompt(row.state, row.message) for row, _ in batch}
        ordered = sorted(inputs, key=lambda s: (len(s), s))
        for i in range(0, len(ordered), 960):
            yield ordered[i : i + 960]


def key(messages):
    data = [REVISION, FEATURE_VERSION, TOKEN_VERSION, messages]
    return hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest()


def prepare(batches, cache: Path):
    parts = list(shards(batches))
    cache.mkdir(parents=True, exist_ok=True)
    model = None
    for i, messages in enumerate(parts, 1):
        path = cache / (key(messages) + ".npz")
        if path.exists():
            continue
        model = model or Qwen()
        pooled, values, lengths = [], [], []
        for start in range(0, len(messages), 48):
            hidden, tokens, sizes = encode(model, messages[start : start + 48], with_tokens=True)
            pooled.append(hidden)
            values.extend(row[:n] for row, n in zip(tokens, sizes, strict=True))
            lengths.extend(sizes)
        tmp = path.with_suffix(".partial")
        with tmp.open("wb") as out:
            np.savez(out, pooled=np.concatenate(pooled), tokens=np.concatenate(values), lengths=lengths)
        tmp.replace(path)
        print("Cached Qwen input shard", i, "of", len(parts), flush=True)
    return parts


def representations(batches, cache):
    parts = prepare(batches, cache)
    readout = Readout()
    encodings, tokens, lengths, index = [], [], [], {}
    for messages in parts:
        with np.load(cache / (key(messages) + ".npz"), allow_pickle=False) as bank:
            first = len(lengths)
            index.update((msg, first + i) for i, msg in enumerate(messages))
            encodings.append(features(bank["pooled"], readout.center, readout.scale))
            tokens.append(bank["tokens"])
            lengths.extend(bank["lengths"])
            if len(messages) != len(encodings[-1]) or len(tokens[-1]) != sum(lengths[first:]):
                raise ValueError("Invalid token cache")
    order = [index[prompt(row.state, row.message)] for _, batch in batches for row, _ in batch]
    offsets = np.cumsum([0, *lengths])
    local = np.concatenate(tokens)
    del tokens
    return np.concatenate(encodings)[order], local, offsets[:-1][order], np.asarray(lengths)[order]
