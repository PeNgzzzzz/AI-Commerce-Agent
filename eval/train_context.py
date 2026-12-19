"""Fit conditional shopping decisions on Qwen encodings and observable session facts."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from dataclasses import asdict, replace
from io import BytesIO
from pathlib import Path

import numpy as np

from backend.constraints import Constraints
from backend.context_policy import CHECKPOINT, OUTPUTS, VERSION, Context, network
from backend.qwen_policy import WEIGHTS
from backend.retrieval import get_lexical_index

from .context_examples import Turn, examples
from .context_tokens import representations
from .generalization import sha
from .policy_examples import catalog, samples

SEED = 2031
READOUT_SEEDS = (2031, 2032, 2033)
GROUPS = (
    "orders",
    "continuations",
    "reuse",
    "programs",
    "contrasts",
    "revise",
    "transitions",
    "chains",
    "ellipses",
    "minimal",
    "anchors",
)
SCALE = 26.0


def series(
    *,
    expanded=False,
    planning=False,
    handoff=False,
    grounding=False,
    continuity=False,
    topics=False,
    retention=False,
):
    # Match historical batches so rebuilding from a warm cache and a cold cache use identical vectors.
    old = [Turn(**vars(x)) for x in samples()]
    count = sum(1 for _ in samples(expanded=False))
    yield "", old[:count]
    yield "revisions", old[count:]
    for group in GROUPS:
        yield "context/" + group, list(examples(group, relative=expanded))
    if expanded:
        from .followup_examples import additional_batches

        yield from additional_batches()
    if planning:
        if not expanded:
            raise ValueError("Training the planning model requires the full context curriculum")
        from .planning_examples import planning_batches

        yield from planning_batches()
    if handoff:
        if not planning:
            raise ValueError("Use the full planning curriculum for the handoff examples")
        from .handoff_examples import handoff_batches

        yield from handoff_batches()
    if grounding:
        if not handoff:
            raise ValueError("The grounding examples build on the handoff curriculum")
        from .grounding_examples import grounding_batches

        yield from grounding_batches()
    if continuity:
        if not grounding:
            raise ValueError("Use the grounding curriculum before continuity training")
        from .continuity_examples import continuity_batches

        yield from continuity_batches()
    if topics:
        if not continuity:
            raise ValueError("The topics curriculum builds on continuity")
        from .topics_examples import topics_batches

        yield from topics_batches()
    if retention:
        if not topics:
            raise ValueError("The retention curriculum builds on topics")
        from .retention_examples import retention_batches

        yield from retention_batches()


def prior(row, rng, articles):
    """Synthesize the state before the utterance, independently of the requested action."""
    mode = row.state
    if mode == "start":
        return Context()
    active = row.active
    if not active and mode not in {"product", "photo"} and rng.random() < 0.72:
        active = rng.choice(articles)
    search = Constraints(
        subcategories=frozenset([active]) if active else frozenset(),
        colors=frozenset([rng.choice(("black", "blue", "white", "red"))])
        if rng.random() < 0.35
        else frozenset(),
        in_stock=rng.random() < 0.44,
        max_price=rng.choice((None, None, 78.0, 120.0)),
        min_price=rng.choice((None, None, None, 29.0)),
    )
    size = 0 if mode in {"product", "empty", "permission", "budget"} else rng.choice((3, 3, 3, 3, 2))
    indices = list(range(1, size + 1))
    compared = ()
    if mode in {"pair", "priority", "repair"}:
        compared = tuple(rng.sample(indices, rng.choice((2, 2, size))))
    winner = rng.choice(compared) if row.criterion and compared else None
    focus = (
        winner
        if winner and rng.random() < 0.62
        else (rng.choice(indices) if mode == "focus" or (mode == "pair" and rng.random() < 0.24) else None)
    )
    if row.previous_color:
        search = replace(search, colors=frozenset([row.previous_color]))
    return Context(
        mode,
        size,
        compared,
        focus,
        winner,
        row.criterion,
        mode == "photo" or row.photo,
        search,
        row.waiting,
    )


def past(ctx, row, rng, articles):
    """Sample independent older episodes, without looking at the action labels."""
    if ctx.mode == "start":
        return ctx
    saved = getattr(row, "saved", "")
    candidates = [x for x in articles if x not in ctx.filters.subcategories and x != saved]
    prior = ([saved] if saved else []) + rng.sample(candidates, rng.choice((0, 0, 1, 2, 3)))
    topics = []
    for name in prior:
        last = rng.choice(("price", "rating", ""))
        first = rng.choice(("price", "rating")) if last else ""
        topics.append((name, first, last))
    return replace(
        ctx,
        original=rng.choice(("price", "rating")) if ctx.criterion else "",
        topics=tuple(topics),
        opening=bool(ctx.compared),
        selection=bool(ctx.winner),
    )


def curriculum(
    *,
    expanded=False,
    planning=False,
    handoff=False,
    grounding=False,
    continuity=False,
    topics=False,
    retention=False,
):
    rng = random.Random(SEED)
    history = random.Random(SEED + 1)
    articles = [item[0] for item in catalog()]
    for directory, rows in series(
        expanded=expanded,
        planning=planning,
        handoff=handoff,
        grounding=grounding,
        continuity=continuity,
        topics=topics,
        retention=retention,
    ):
        pairs = [(row, prior(row, rng, articles)) for row in rows]
        if topics:
            pairs = [(row, past(ctx, row, history, articles)) for row, ctx in pairs]
        yield directory, pairs


def digest(batches):
    h = hashlib.sha256()
    for _, batch in batches:
        for row, ctx in batch:
            value = json.dumps([vars(row), asdict(ctx)], default=sorted, sort_keys=True)
            h.update((value + "\n").encode())
    return h.hexdigest()


def tensors(batches, cache):
    vocabulary = get_lexical_index().vocabulary
    records = [row for _, batch in batches for row, _ in batch]
    observations = np.stack(
        [ctx.vector(row.message, vocabulary) for _, batch in batches for row, ctx in batch]
    )
    return records, observations, *representations(batches, cache / "tokens")


def supervision(row, name):
    if name == "reference":
        rank = getattr(row, "history", "")
        if rank:
            return "page" if rank == "page" else "search"
        return ""
    if name == "binding":
        return row.target + "_" + row.treatment if getattr(row, "target", "") else ""
    if name == "action":
        return row.treatment if getattr(row, "target", "") else ""
    explicit = row.treatment.startswith("carry_") and row.treatment != "carry_filters"
    if name == "extent":
        if row.treatment == "carry_filters":
            return "all"
        return "fields" if explicit else ""
    if name.startswith("keep_"):
        if not explicit:
            return ""
        return "yes" if name[5:] in row.treatment.split("_") else "no"
    if name == "treatment" and explicit:
        return "carry_named"
    return getattr(row, name, "")


def fit(rows, observations, vectors, local, offsets, lengths, epochs, seed=SEED, outputs=OUTPUTS):
    import torch
    from torch.nn import functional as F

    torch.manual_seed(seed)
    # Keep the shared NumPy features unchanged for the next initialization.
    x = torch.from_numpy(vectors)
    facts = torch.from_numpy(observations)
    token_bank = torch.from_numpy(local)
    starts = torch.from_numpy(offsets)
    sizes_by_row = torch.from_numpy(lengths)
    labels = {}
    # Paging and inspection are independent. A bare next-page request
    # uses the same route as one followed by an explicit comparison.
    rows = [replace(row, route="next", goal="list") if row.goal == "more" else row for row in rows]
    targets = []
    weights = []
    for name in outputs:
        values = [supervision(row, name) for row in rows]
        counts = Counter(x for x in values if x)
        print(name, len(counts), sum(counts.values()), flush=True)
        classes = sorted(counts)
        labels[name] = np.array(classes)
        ids = {c: i for i, c in enumerate(classes)}
        targets.append(torch.tensor([ids.get(v, -100) for v in values]))
        weights.append(torch.tensor([counts[c] ** -0.25 for c in classes]))
    sizes = [len(labels[name]) for name in outputs]
    shape = (x.shape[1], facts.shape[1], sum(sizes), token_bank.shape[1])
    model = network(*shape)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.0017, weight_decay=0.024)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, epochs, eta_min=0.00019)
    for epoch in range(epochs):
        correct = torch.zeros(len(outputs))
        count = correct.clone()
        model.train()
        for idx in torch.randperm(len(rows)).split(224):
            # Pad just the current batch. Clamp padding to the same example's
            # last token and then mask it in attention.
            length = sizes_by_row[idx]
            columns = torch.arange(length.max())
            positions = starts[idx, None] + torch.minimum(columns, length[:, None] - 1)
            y = model(x[idx] * SCALE, facts[idx], token_bank[positions], length).split(sizes, dim=1)
            losses = []
            for i, (values, truth, w) in enumerate(zip(y, targets, weights, strict=True)):
                target = truth[idx]
                if not (target != -100).any():
                    continue
                # Sum the four conditional losses as one task, so that short
                # transfers do not swamp paging, ordering or relative choices.
                factor = 0.25 if outputs[i].startswith("keep_") else 1.0
                losses.append(factor * F.cross_entropy(values, target, weight=w))
                correct[i] += (values.detach().argmax(1) == target).sum()
                count[i] += (target != -100).sum()
            optimizer.zero_grad(set_to_none=True)
            sum(losses).backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 4.0)
            optimizer.step()
        schedule.step()
        print(
            epoch + 1,
            " ".join(f"{name}={v:.3f}" for name, v in zip(outputs, correct / count, strict=True)),
            flush=True,
        )
    return {
        **labels,
        **{key: tensor.detach().numpy().astype(np.float16) for key, tensor in model.state_dict().items()},
        "shape": shape,
        "scale": SCALE,
        "version": VERSION,
        "base": sha(WEIGHTS),
        "epochs": epochs,
        "seed": seed,
    }


def combine(members):
    """Store ordered state tensors once per seed, sharing all category and output labels."""
    first = members[0]
    seeds = [int(m["seed"]) for m in members]
    if len(seeds) != len(set(seeds)):
        raise ValueError("Repeated context seed")
    keys = network(*first["shape"]).state_dict()
    shared = {k: v for k, v in first.items() if k not in keys and k != "seed"}
    if any(not np.array_equal(m[k], v) for m in members[1:] for k, v in shared.items()):
        raise ValueError("Cannot combine context models with different metadata or label order")
    params = {k: np.stack([m[k] for m in members]) for k in keys}
    return {**shared, **params, "seed": SEED, "seeds": seeds}


def fit_relations(cache, prefix, batches, outputs, seeds=(SEED,)):
    from backend.context_policy import history_evidence, role_evidence
    from backend.shopping_language import Request

    vocabulary = get_lexical_index().vocabulary
    batches = list(batches)
    pairs = [pair for _, batch in batches for pair in batch]
    facts = []
    for row, ctx in pairs:
        req = Request.parse(row.message, vocabulary, ctx.size, ctx.mode, ctx.compared, interpret=False)
        # Include independent searches as counterexamples to recall. Every
        # label sees the same facts, even when no earlier search exists.
        if getattr(row, "history", ""):
            if req.changes.subcategories or req.changes.excluded_subcategories:
                raise ValueError("Expected an unnamed reference in " + row.message)
            facts.append(history_evidence(ctx))
            continue
        observed = role_evidence(ctx, req, vocabulary, "recall")
        if observed is None or bool(observed[-1]) == bool(row.target):
            raise ValueError("Unexpected category count for " + row.message)
        facts.append(observed)
    data = (
        [row for row, _ in pairs],
        np.stack(facts),
        *representations(batches, cache / "tokens"),
    )
    members = [fit(*data, epochs=16, seed=seed, outputs=tuple(outputs)) for seed in seeds]
    trained = members[0] if len(members) == 1 else combine(members)
    trained.update(training_sha256=digest(batches), examples=len(pairs))
    return {prefix + "." + key: value for key, value in trained.items()}


def main():
    from backend.context_policy import INTENT_OUTPUTS, ROLE_OUTPUTS

    from .filter_examples import filter_batches
    from .intent_examples import intent_batches

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("backend/.artifacts/qwen-policy-features"))
    parser.add_argument("--output", type=Path, default=CHECKPOINT)
    parser.add_argument("--epochs", type=int, default=17)
    reuse = parser.add_mutually_exclusive_group()
    reuse.add_argument(
        "--intent-only", action="store_true", help="Reuse the frozen filter and retention networks"
    )
    reuse.add_argument("--roles-only", action="store_true", help="Reuse the frozen retention networks")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(Path(__file__).with_name("results").resolve()):
        parser.error("Do not overwrite historical models")
    if args.epochs < 1:
        parser.error("At least one training epoch is required")
    batches = list(
        curriculum(
            expanded=True,
            planning=True,
            handoff=True,
            grounding=True,
            continuity=True,
            topics=True,
            retention=True,
        )
    )
    if args.roles_only or args.intent_only:
        from .context_protocol import FILTERS, RETENTION

        parent = FILTERS if args.intent_only else RETENTION
        base = parent.archive / "versions" / CHECKPOINT.name
        if sha(base) != json.loads(parent.protocol.read_text())["context_sha256"]:
            raise ValueError("Parent checkpoint changed")
        with np.load(base, allow_pickle=False) as archive:
            params = {k: archive[k] for k in archive.files}
        if params["training_sha256"].item() != digest(batches) or params["base"].item() != sha(WEIGHTS):
            raise ValueError("Main curriculum or Qwen readout differs from the frozen version")
        params["version"] = VERSION
    else:
        data = tensors(batches, args.cache)
        params = combine([fit(*data, args.epochs, seed=seed) for seed in READOUT_SEEDS])
        params.update(training_sha256=digest(batches), examples=len(data[0]))
        del data
    del batches
    if args.intent_only:
        if params["roles.training_sha256"].item() != digest(filter_batches()):
            raise ValueError("The filter training set changed")
    else:
        params.update(fit_relations(args.cache, "roles", filter_batches(), ROLE_OUTPUTS))
    with BytesIO() as snapshot:
        np.savez_compressed(snapshot, **params)
        parent_key = hashlib.sha256(snapshot.getbuffer()).hexdigest()
    params.update(fit_relations(args.cache, "intent", intent_batches(), INTENT_OUTPUTS, READOUT_SEEDS))
    params["intent.parent"] = parent_key
    args.output.parent.mkdir(exist_ok=True, parents=True)
    tmp = args.output.with_suffix(".partial")
    with tmp.open("wb") as f:
        np.savez_compressed(f, **params)
    tmp.replace(args.output)
    print(args.output, params["training_sha256"], params["examples"])
    print(params["intent.training_sha256"], params["intent.examples"])


if __name__ == "__main__":
    main()
