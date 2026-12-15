"""Strict as-of next-basket ranking, independent of the fashion simulator."""

from __future__ import annotations

import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from .personalization_metrics import (
    SEED,
    TREES,
    dump_rows,
    load_rows,
    publish,
    train_ranker,
)
from .retail_data import ARCHIVE, DAY, SHA256, load_baskets, minute

TRAIN = ("2011-04", "2011-06", "2011-08")
VALID = "2011-09"
TEST = "2011-11"
AUDIT = "2011-12"
GLOBAL = ("frequency", "month", "week", "since_first", "since_last", "log_price", "month_share")
HISTORY = GLOBAL + ("orders", "purchases", "repeat_rate", "price_fit")
TIMING = HISTORY + ("since_shopping", "since_purchase", "last_basket", "decayed_purchases")
NEIGHBORS = TIMING + ("nearest", "knn", "last_knn")
MODELS = {"global": GLOBAL, "history": HISTORY, "decay": TIMING, "neighbors": NEIGHBORS}
RULES = ("popular", "repeat", "recent", "knn")
POLICIES = (*RULES, "sampled", *MODELS, "shuffled")
K = 10


def window(month):
    if month == AUDIT:
        return minute("2011-12-01"), minute("2011-12-08")
    y, m = map(int, month.split("-"))
    return minute(month + "-01"), minute(f"{y + m // 12:04}-{m % 12 + 1:02}-01")


class Snapshot:
    """All learned features, co-occurrence counts and item IDs precede the cutoff."""

    def __init__(self, baskets, month):
        from scipy.sparse import csr_matrix

        start, end = window(month)
        self.month = month
        self.past = defaultdict(list)
        self.target = {}
        earlier = []
        for b in baskets:
            if b.minute < start:
                earlier.append(b)
            elif b.minute < end and (
                b.customer not in self.target or self.target[b.customer].minute > b.minute
            ):
                self.target[b.customer] = b
        codes = sorted({sku for b in earlier for sku in b.items})
        self.ids = {code: i for i, code in enumerate(codes)}
        self.items = np.arange(len(codes))
        row, idx, age, prices = [], [], [], []
        for i, b in enumerate(earlier):
            days = (start - b.minute) / DAY
            indices = [self.ids[sku] for sku in b.items]
            self.past[b.customer].append((days, indices))
            row.extend([i] * len(indices))
            idx.extend(indices)
            age.extend([days] * len(indices))
            prices.extend(b.items.values())
        idx = np.asarray(idx)
        age = np.asarray(age)
        freq = np.bincount(idx)
        month_count = np.bincount(idx, weights=age <= 30, minlength=len(codes))
        week = np.bincount(idx, weights=age <= 7, minlength=len(codes))
        first = np.zeros(len(codes))
        last = np.full(len(codes), np.inf)
        np.maximum.at(first, idx, age)
        np.minimum.at(last, idx, age)
        self.log_price = np.log1p(np.bincount(idx, weights=prices) / freq)
        self.base = np.column_stack(
            [freq, month_count, week, first, last, self.log_price, month_count / freq]
        ).astype(np.float32)
        # Cosine of historical basket membership. Shrink rare pairs, remove the diagonal.
        matrix = csr_matrix(
            (np.ones(len(idx), dtype=np.float32), (row, idx)), shape=(len(earlier), len(codes))
        )
        self.similarity = (matrix.T @ matrix).toarray()
        np.fill_diagonal(self.similarity, 0)
        norms = np.sqrt(freq).astype(np.float32)
        self.similarity /= norms[:, None] * norms[None, :] + 5
        self.popular = np.argsort(-month_count, kind="stable")
        self.users = sorted(self.target)
        self.baskets = len(earlier)

    def labels(self, user):
        return {self.ids[code] for code in self.target[user].items if code in self.ids}

    def observed(self, user):
        return {idx for _, indices in self.past.get(user, ()) for idx in indices}

    def features(self, user, items):
        x = np.zeros((len(items), len(NEIGHBORS)), dtype=np.float32)
        x[:, : len(GLOBAL)] = self.base[items]
        history = self.past.get(user)
        if not history:
            return x
        ages = []
        ids = []
        for days, indices in history:
            ids.extend(indices)
            ages.extend([days] * len(indices))
        n = len(self.ids)
        counts = np.bincount(ids, minlength=n)
        decayed = np.bincount(ids, weights=np.exp2(-np.asarray(ages) / 30), minlength=n)
        last = np.full(n, np.inf)
        np.minimum.at(last, ids, ages)
        last[np.isinf(last)] = -1
        since, latest = min(history, key=lambda entry: entry[0])
        known = np.flatnonzero(counts)
        full = items is self.items
        related = self.similarity[known] if full else self.similarity[np.ix_(known, items)]
        knn = np.einsum("i,ij->j", decayed[known], related) / max(1e-12, decayed.sum())
        x[:, len(GLOBAL) :] = np.column_stack(
            [
                np.full(len(items), len(history)),
                counts[items],
                counts[items] / len(history),
                np.abs(self.log_price[items] - self.log_price[ids].mean()),
                np.full(len(items), since),
                last[items],
                np.isin(items, latest),
                decayed[items],
                related.max(axis=0),
                knn,
                (self.similarity[latest] if full else self.similarity[np.ix_(latest, items)]).mean(axis=0),
            ]
        )
        return x


def fit(baskets):
    rng = np.random.default_rng(SEED)
    # Preallocate once to avoid duplicating the full candidate matrix during fitting.
    count = 0
    for month in TRAIN:
        start, end = window(month)
        count += len({sku for b in baskets if b.minute < start for sku in b.items}) * len(
            {b.customer for b in baskets if start <= b.minute < end}
        )
    x = np.empty((count, len(NEIGHBORS)), dtype=np.float32)
    y = np.zeros(count, dtype=np.int32)
    offset = 0
    sampled, indices, sizes, folds = [], [], [], []
    fitted = set()
    for month in TRAIN:
        snapshot = Snapshot(baskets, month)
        start = len(sizes)
        for user in snapshot.users:
            positives = snapshot.labels(user)
            if not positives:
                continue
            sample = rng.choice(snapshot.items, size=min(192, len(snapshot.ids)), replace=False)
            items = np.array(
                sorted(positives | snapshot.observed(user) | set(sample) | set(snapshot.popular[:64]))
            )
            if len(items) == len(positives):
                continue
            end = offset + len(snapshot.items)
            x[offset:end] = snapshot.features(user, snapshot.items)
            y[offset + np.array(sorted(positives))] = 1
            sizes.append(len(snapshot.items))
            sampled.append(len(items))
            indices.append(offset + items)
            offset = end
            fitted.add(user)
        folds.append(
            {
                "month": month,
                "groups": len(sizes) - start,
                "catalog": len(snapshot.ids),
                "baskets": snapshot.baskets,
            }
        )
        print("Training snapshot", folds[-1], flush=True)
        del snapshot
    subset = np.concatenate(indices)
    models = {"sampled": train_ranker(x[subset], y[subset], sampled, HISTORY)}
    for policy, features in MODELS.items():
        print("Fitting", policy, offset, "rows", flush=True)
        models[policy] = train_ranker(x[:offset], y[:offset], sizes, features)
    return models, folds, fitted


def predictions(s, models):
    """Score every known SKU for every customer, including new shoppers and new targets."""
    output = {}
    for start in range(0, len(s.users), 32):
        users = s.users[start : start + 32]
        matrix = np.stack([s.features(user, s.items) for user in users])
        scores = {
            name: model.predict(
                matrix[:, :, : model.num_feature()].reshape(-1, model.num_feature()), num_threads=4
            ).reshape(len(users), -1)
            for name, model in models.items()
        }
        for i, user in enumerate(users):
            # Stable ties break on 30-day popularity and SKU. No target used here.
            ranking = {"popular": s.popular[:K]}
            features = matrix[i]
            values = {
                name: features[:, NEIGHBORS.index(column)]
                for name, column in [
                    ("repeat", "purchases"),
                    ("recent", "decayed_purchases"),
                    ("knn", "knn"),
                ]
            }
            values.update({name: v[i] for name, v in scores.items()})
            for name, value in values.items():
                ranking[name] = s.popular[np.argsort(-value[s.popular], kind="stable")[:K]]
            output[user] = ranking
    return output


def donors(snapshot):
    """Derange warm shoppers within history-length strata. Cold shoppers stay cold."""
    rng = np.random.default_rng(SEED)
    strata = defaultdict(list)
    for user in snapshot.users:
        count = len(snapshot.past.get(user, ()))
        if count:
            strata[min(count, 5)].append(user)
    mapping = {}
    for users in strata.values():
        if len(users) < 2:
            raise ValueError("Need at least two shoppers per permutation stratum")
        rng.shuffle(users)
        mapping.update(zip(users, users[1:] + users[:1], strict=True))
    return mapping


def reserve_two(ranked, popular, seen):
    """Diagnostic only. Keep eight results, then recommend two unseen popular items."""
    if not seen:
        return ranked
    head = list(ranked[: K - 2])
    for item in popular:
        if item not in seen and item not in head:
            head.append(item)
            if len(head) == K:
                return head
    return [*head, *(item for item in ranked if item not in head)][:K]


def hit_masks(top, target, seen):
    """Two ten-bit masks retain the ranks of repeat and first-time hits."""
    return [
        sum(1 << j for j, item in enumerate(top) if item in target and (item in seen) == repeat)
        for repeat in (True, False)
    ]


def evaluate(baskets, month, models, fitted, selected=None):
    from .retail_report import summarize

    s = Snapshot(baskets, month)
    output = predictions(s, models)
    control = donors(s)
    rows = []
    for user in s.users:
        target = s.labels(user)
        seen = s.observed(user)
        masks = {policy: hit_masks(top, target, seen) for policy, top in output[user].items()}
        rows.append(
            {
                "orders": len(s.past.get(user, ())),
                "fit": user in fitted,
                "total": len(s.target[user].items),
                "known": len(target),
                "repeat": len(seen & target),
                "hits": masks,
            }
        )
    if selected is None:
        selected = max(MODELS, key=lambda p: summarize(rows, p, "warm")[0])
    for user, row in zip(s.users, rows, strict=True):
        top = output[control.get(user, user)][selected]
        seen = s.observed(user)
        target = s.labels(user)
        row["hits"]["shuffled"] = hit_masks(top, target, seen)
        mixed = reserve_two(output[user][selected], s.popular, seen)
        row["hits"]["discovery"] = hit_masks(mixed, target, seen)
    info = {"month": month, "catalog": len(s.ids), "baskets": s.baskets, "users": len(rows)}
    print("Scored", info, flush=True)
    return selected, info, rows


def run(path):
    baskets, source = load_baskets(path)
    models, folds, fitted = fit(baskets)
    selected, dev, valid = evaluate(baskets, VALID, models, fitted)
    _, test, heldout = evaluate(baskets, TEST, models, fitted, selected)
    _, audit, future = evaluate(baskets, AUDIT, models, fitted, selected)
    yield {
        "source": source,
        "sha256": SHA256,
        "train": folds,
        "validation": dev,
        "test": test,
        "audit": audit,
        "selected": selected,
        "seed": SEED,
        "trees": TREES,
    }
    yield from valid
    yield from heldout
    yield from future


def main():
    from .retail_report import report

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    parser.add_argument("--dir", type=Path, default=Path("backend/.artifacts/eval"))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = args.dir / "retail.jsonl"
    if not args.verify:
        dump_rows(path, run(args.archive))
    publish(path.with_suffix(".md"), report(load_rows(path)), verify=args.verify)


if __name__ == "__main__":
    main()
