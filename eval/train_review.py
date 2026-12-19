"""Fit independent action, category and filter models on cached token states from the same Qwen pass."""

import argparse
from pathlib import Path

import numpy as np

from backend import (
    card_scope,
    clauses,
    conditions,
    evidence,
    grounding,
    stock_intent,
    temporal,
)
from backend.constraints import CatalogVocabulary
from backend.context_policy import named_spans, span_network
from backend.embeddings import load_catalog
from backend.ordinal import CHECKPOINT as PARENT
from backend.qwen_policy import prompt
from backend.review import (
    ADDRESSES,
    CHECKPOINT,
    DIRECTIONS,
    GOALS,
    LOCATIONS,
    ORIGINS,
    PROGRAM_LABELS,
    PROGRAM_SIZES,
    SIZES,
    STEPS,
    SWITCHES,
    TAGS,
    TARGETS,
)

from .card_examples import dataset as display_dataset
from .clause_examples import dataset as clause_dataset
from .condition_examples import dataset as condition_dataset
from .direction_examples import dataset as direction_dataset
from .discourse_examples import dataset as grounding_dataset
from .discourse_examples import recipient_labels
from .evidence_examples import dataset as instruction_dataset
from .generalization import sha
from .inventory_examples import dataset as permission_dataset
from .order_examples import dataset as order_dataset
from .ordinal_examples import training_data
from .request_examples import dataset as request_dataset
from .review_examples import contrasts, prior_comparisons, step_pairs
from .scheduled_examples import scheduled_tasks
from .source_examples import dataset as origin_dataset
from .switch_examples import dataset as switch_dataset
from .temporal_examples import dataset as timing_dataset
from .train_binding import fingerprint, tensors
from .train_context import READOUT_SEEDS
from .transition_examples import transition_batches


def labels_for(source, row):
    """Only supervise reference order on an unnamed return with product coordinates."""
    if source == "scheduled":
        return row.treatment, ""
    if source in ("prior", "steps"):
        return "pair", ""
    if source == "ordinals":
        if not row.rank:
            return (row.source if row.source in {"recall", "redirect"} else "other"), ""
        if row.rank == "page":
            return "current", ""
        if len(row.roles) < 2:
            return "history", ""
        address = "absent"
        if row.roles[0] == 0:
            address = "first"
        elif row.roles[-1] == 0:
            address = "last"
        elif 0 in row.roles:
            address = ""
        return "history", address
    return getattr(row, "location", ""), getattr(row, "address", "")


def dataset():
    batches = [
        ("scheduled", list(scheduled_tasks())),
        ("reviews", [(r, None) for r in contrasts()]),
        ("steps", [(r, None) for r in step_pairs()]),
        ("prior", [(r, None) for r in prior_comparisons()]),
        ("ordinals", [(r, None) for r in training_data()]),
        *transition_batches(),
    ]
    labels = {}
    for source, batch in batches:
        if source in {"postponed", "priorities"}:
            continue
        for row, _ in batch:
            if row.goal not in GOALS:
                continue
            text = prompt(row.state, row.message)
            review = (
                STEPS.index(getattr(row, "review", "none")) if row.goal in ("price", "rating") else -100
            )
            location, address = labels_for(source, row)
            label = (
                [(0, len(row.message.strip()), 0)],
                [
                    GOALS.index(row.goal),
                    review,
                    LOCATIONS.index(location) if location else -100,
                    ADDRESSES.index(address) if address else -100,
                ],
            )
            if labels.setdefault(text, label) != label:
                raise ValueError("Conflicting programs for one Qwen input")
    return batches, labels


def categories(batches):
    """One shared scalar per noun. Labels identify an object independently of the search action."""
    vocabulary = CatalogVocabulary(load_catalog())
    labels = {}
    for source, batch in batches:
        if source not in {"scheduled", "postponed", "priorities", "switches"}:
            continue
        for row, _ in batch:
            if not row.target:
                continue
            nouns = named_spans(row.message.strip(), vocabulary)
            if len(nouns) != len(TARGETS) or len({n for _, _, n in nouns}) != len(TARGETS):
                raise ValueError("Expected three distinct category mentions")
            text = prompt(row.state, row.message)
            label = (nouns, [TARGETS.index(row.target)])
            if labels.setdefault(text, label) != label:
                raise ValueError("Conflicting category labels")
    return labels


def fit(bank, order, spans, targets, *, seed, epochs, outputs=SIZES):
    import torch
    from torch.nn.functional import cross_entropy

    torch.manual_seed(seed)
    nouns = spans.shape[1] > 1
    sizes = (spans.shape[1],) if nouns else outputs
    model = span_network(bank.shape[1], 1 if nouns else sum(sizes))
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.002, weight_decay=0.025)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, epochs, eta_min=0.0002)
    for epoch in range(epochs):
        correct = [0] * len(sizes)
        for batch in torch.randperm(len(order)).split(128):
            offsets, lengths = order[batch].unbind(1)
            slots = offsets[:, None] + torch.minimum(torch.arange(lengths.max()), lengths[:, None] - 1)
            raw = model(bank[slots], lengths, spans[batch])
            scores = raw[:, :, 0] if nouns else raw[:, 0]
            loss = 0
            for j, logits in enumerate(scores.split(sizes, dim=1)):
                truth = targets[batch, j]
                count = (truth != -100).sum().clamp_min(1)
                loss = loss + cross_entropy(logits, truth, reduction="sum") / count
                correct[j] += int((logits.detach().argmax(dim=1) == truth).sum())
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 4.0)
            optimizer.step()
        schedule.step()
        print(seed, epoch + 1, correct, flush=True)
    return {k: v.numpy().astype(np.float16) for k, v in model.state_dict().items()}


def ridge(x, y):
    # Same centering, unpenalized intercept and regularization as
    # the first catalog model. Use the smaller of the two systems.
    center, prior = x.mean(0), y.mean(0)
    x, y = x - center, y - prior
    dual = len(x) < x.shape[1]
    gram = x @ x.T if dual else x.T @ x
    gram.flat[:: len(gram) + 1] += 0.15
    w = x.T @ np.linalg.solve(gram, y) if dual else np.linalg.solve(gram, x.T @ y)
    return np.vstack((w, prior - center @ w))


def fit_description_gate(vectors, labels):
    """Fit a binary logit on both final-token and mean-pooled states.

    Predicting a continuation is a different task from naming the
    product. Use log loss here rather than summing 74 category scores.
    """
    from scipy.optimize import minimize
    from scipy.special import expit

    x = np.ascontiguousarray(vectors, dtype=np.float64)
    y = np.array([bool(k) for k in labels], dtype=np.float64)
    penalty = 0.1

    def objective(params):
        # The last coordinate is an unpenalized intercept.
        w = params[:-1]
        logits = x @ w + params[-1]
        loss = np.logaddexp(0, logits).sum() - logits @ y + 0.5 * penalty * np.sum(w**2)
        residual = expit(logits) - y
        grad = np.append(x.T @ residual + penalty * w, residual.sum())
        return loss, grad

    result = minimize(
        objective,
        np.zeros(x.shape[1] + 1),
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": 300, "ftol": 1e-9},
    )
    if not result.success or not np.isfinite(result.x).all():
        raise ValueError(f"Continuation classifier failed to converge: {result.message}")
    return result.x.astype(np.float16)


def fit_descriptions(cache):
    """Compare a new product description with a continuation, and identify the product in the same fit."""
    from .description_examples import groups

    return fit_recognizer(cache, *groups(), "description")


def fit_attributes(cache):
    from .attribute_examples import dataset

    batch, labels = dataset()
    return fit_recognizer(cache, {"attributes": batch}, labels, "attribute")


def fit_recognizer(cache, batches, labels, kind):
    """Fit an independent gate and conditional category readout for a language curriculum."""
    from backend.qwen_policy import Readout, features

    from .train_policy import embeddings

    readout = Readout()
    names = readout.heads["article"][0]
    raw = np.concatenate([embeddings(batch, cache / name) for name, batch in batches.items()])
    vectors = features(raw, readout.center, readout.scale)
    design = grounding.mean_features(vectors)
    # A follow-up supplies a negative example for every category.
    y = np.zeros((len(labels), len(names)), dtype=np.float32)
    for i, key in enumerate(labels.values()):
        if key:
            y[i, names.index(key)] = 1
    del raw
    return {
        kind + "s": len(labels),
        kind + "_sha256": fingerprint(labels),
        kind + "_weight": ridge(design, y).astype(np.float16),
        kind + "_gate": fit_description_gate(vectors, labels.values()),
    }


def fit_category(cache):
    """Predict the product conditional on a request for a new list.

    A follow-up can mention the very same attributes as a purchase.
    It is a negative for the switch gate, but supplies no target here.
    """
    from backend.qwen_policy import Readout, features

    from .evidence_examples import named_products
    from .train_policy import embeddings

    batches, labels = named_products()
    readout = Readout()
    names = readout.heads["article"][0]
    design = [
        grounding.mean_features(features(embeddings(rows, cache / name), readout.center, readout.scale))
        for name, rows in batches.items()
    ]
    targets = [
        names.index(labels[prompt(row.state, row.message)]) for rows in batches.values() for row in rows
    ]
    y = np.eye(len(names), dtype=np.float32)[targets]
    return {
        "category_examples": len(labels),
        "category_sha256": fingerprint(labels),
        "category_weight": ridge(np.concatenate(design), y).astype(np.float16),
    }


def fit_purpose(cache):
    """Fit two balanced ridge regressions, then average their weights for serving."""
    from backend.qwen_policy import Readout, features

    from .purpose_examples import dataset as descriptions
    from .train_policy import embeddings

    rows, labels = descriptions()
    raw = embeddings(rows, cache / "usage")
    readout = Readout()
    names = readout.heads["article"][0]
    vectors = features(raw, readout.center, readout.scale)
    x = grounding.mean_features(vectors)
    y = np.eye(len(names), dtype=np.float32)[[names.index(r.article) for r in rows]]

    recipient = np.array([target[1] for target in labels.values()])
    weight = (ridge(x[recipient], y[recipient]) + ridge(x, y)) / 2
    return {
        "purposes": len(labels),
        "purpose_sha256": fingerprint(labels),
        "purpose_labels": names,
        "purpose_weight": weight.astype(np.float16),
    }


def train(out: Path, cache: Path, epochs: int):
    batches, labels = dataset()
    names = categories(batches)
    origin_batches, origins = origin_dataset()
    switch_batches, switches = switch_dataset()
    direction_batches, directions = direction_dataset()
    request_batches, requests = request_dataset()
    grounding_batches, groundings = grounding_dataset()
    pairs = [*direction_batches, *grounding_batches]
    recipients = recipient_labels(pairs)
    condition_batches, fields = condition_dataset()
    timing_batches, times = timing_dataset()
    clause_batches, relations = clause_dataset()
    order_batches, sequences = order_dataset()
    instruction_batches, instructions = instruction_dataset()
    stock_batches, permissions = permission_dataset()
    display_batches, displays = display_dataset()
    values = {
        "parent": sha(PARENT),
        "examples": len(labels),
        "training_sha256": fingerprint(labels),
        "target_sha256": fingerprint(names),
        "targets": len(names),
        "origins": len(origins),
        "origin_sha256": fingerprint(origins),
        "switches": len(switches),
        "switch_sha256": fingerprint(switches),
        "directions": len(directions),
        "direction_sha256": fingerprint(directions),
        "requests": len(requests),
        "request_sha256": fingerprint(requests),
        "recipients": len(recipients),
        "recipient_sha256": fingerprint(recipients),
        "timing_count": len(times),
        "timing_sha256": fingerprint(times),
        "clauses": len(relations),
        "clause_sha256": fingerprint(relations),
        "orders": len(sequences),
        "order_sha256": fingerprint(sequences),
        "instructions": len(instructions),
        "permissions": len(permissions),
        "displays": len(displays),
        "display_sha256": fingerprint(displays),
        "permission_sha256": fingerprint(permissions),
        "instruction_sha256": fingerprint(instructions),
        "conditions": len(fields),
        "condition_sha256": fingerprint(fields),
        "groundings": len(groundings),
        "grounding_sha256": fingerprint(groundings),
        "epochs": epochs,
    }
    # Release each bank before building the next one. All use the same
    # immutable Qwen features, with their own labels and span boundaries.
    for prefix, examples, roles, actions, inputs, outputs in (
        ("review.", labels, ("request",), TAGS, batches, SIZES),
        ("noun.", names, TARGETS, ("requested",), batches, (len(TARGETS),)),
        ("origin.", origins, ("request",), ORIGINS, origin_batches, (len(ORIGINS),)),
        ("switch.", switches, ("request",), SWITCHES, switch_batches, (len(SWITCHES),)),
        ("direction.", directions, ("request",), DIRECTIONS, direction_batches, (len(DIRECTIONS),)),
        ("request.", requests, ("request",), PROGRAM_LABELS, request_batches, PROGRAM_SIZES),
        ("grounding.", groundings, ("request",), grounding.TAGS, grounding_batches, grounding.SIZES),
        ("recipient.", recipients, ("first", "last"), ("recipient",), pairs, (2,)),
        ("condition.", fields, ("request",), conditions.TAGS, condition_batches, conditions.SIZES),
        ("timing.", times, ("request",), temporal.TAGS, timing_batches, temporal.SIZES),
        ("clause.", relations, ("request",), clauses.TAGS, clause_batches, clauses.SIZES),
        ("order.", sequences, ("request",), temporal.ORDER_TAGS, order_batches, temporal.ORDER_SIZES),
        ("instruction.", instructions, ("request",), evidence.TAGS, instruction_batches, evidence.SIZES),
        ("permission.", permissions, ("request",), stock_intent.TAGS, stock_batches, stock_intent.SIZES),
        ("display.", displays, ("request",), card_scope.TAGS, display_batches, card_scope.SIZES),
    ):
        print(prefix, "inputs", len(examples), fingerprint(examples), flush=True)
        selected = [
            (key, batch)
            for key, batch in inputs
            if any(prompt(row.state, row.message) in examples for row, _ in batch)
        ]
        bank, order, spans, targets, _ = tensors(selected, examples, cache, owner=False)
        if "shape" in values and values["shape"] != [bank.shape[1]]:
            raise ValueError("Feature width changed between tasks")
        values["shape"] = [bank.shape[1]]
        if prefix == "review.":
            counts = (targets != -100).sum(dim=0).tolist()
            print("Labels by task", counts, flush=True)
            values.update(programs=counts[1], locations=counts[2], addresses=counts[3])
        members = [
            fit(bank, order, spans, targets, seed=seed, epochs=epochs, outputs=outputs)
            for seed in READOUT_SEEDS
        ]
        values[prefix + "actions"] = actions
        values[prefix + "roles"] = roles
        values[prefix + "seeds"] = READOUT_SEEDS
        for name in members[0]:
            values[prefix + name] = np.stack([m[name] for m in members])
        del bank, order, spans, targets
    values.update(fit_purpose(cache))
    values.update(fit_descriptions(cache))
    values.update(fit_attributes(cache))
    values.update(fit_category(cache))
    print("category inputs", values["category_examples"], values["category_sha256"], flush=True)
    print("attribute inputs", values["attributes"], values["attribute_sha256"], flush=True)
    print("description inputs", values["descriptions"], values["description_sha256"], flush=True)
    print("purpose inputs", values["purposes"], values["purpose_sha256"], flush=True)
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
                raise ValueError("Review checkpoint mismatch")
            print("Matched", len(a.files), "arrays")


if __name__ == "__main__":
    main()
