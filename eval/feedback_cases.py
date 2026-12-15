"""Deterministic, synthetic shoppers. This module never imports a scoring function."""

from __future__ import annotations

import hashlib
import random
from collections import defaultdict
from dataclasses import dataclass

from .build_queries import split_subcategories, stable_id
from .personalization_metrics import SEED

ATTRIBUTES = ("color", "brand", "style", "season", "price_band", "gender")
SCENARIOS = ("stable", "switch", "return", "avoid")
BLOCKS = 6
NOW = 1_800_000_000


@dataclass(frozen=True)
class Case:
    shopper: str
    article: str
    block: int
    scenario: str
    step: int
    attribute: str
    value: str
    prefix: tuple[str, ...]
    pool: tuple[str, ...]
    positives: frozenset[str]
    # Days before scoring, action, product ID and whether in the current conversation.
    events: tuple[tuple[float, str, str, bool], ...]

    def profile(self, catalog):
        from backend.dialogue import Conversation, Search
        from backend.personalization import default_profile, log_event

        episode = self.shopper + "-current"
        profile = {**default_profile(), "_episode": episode, "_now": NOW}
        for i, (days, kind, pid, current) in enumerate(self.events):
            state = Conversation(
                turn=i,
                episode=episode if current else self.shopper + "-previous",
                search=Search(query=self.article.replace("_", " ")),
                visible=tuple(catalog[p] for p in self.prefix),
            )
            log_event(profile, state, kind, (self.prefix.index(pid) + 1,), at=NOW - days * 86400)
        return profile


def partitions(catalog):
    groups = defaultdict(list)
    for p in catalog.values():
        groups[p["subcategory"]].append(p)
    test = split_subcategories(groups)
    dev = sorted(set(groups) - test, key=lambda k: stable_id("personalization/" + k))
    return {"train": sorted(dev[10:]), "valid": sorted(dev[:10]), "test": sorted(test)}


def available(prefix, pool, catalog):
    """Choose a latent category with two distinct examples and both held-out labels."""
    options = []
    for attr in ATTRIBUTES:
        for value in sorted({catalog[p][attr] for p in prefix}):
            likes = [p for p in prefix if catalog[p][attr] == value]
            others = [p for p in prefix if catalog[p][attr] != value]
            gold = frozenset(p for p in pool if catalog[p][attr] == value)
            if len(likes) >= 2 and len(others) >= 2 and 0 < len(gold) < len(pool):
                options.append((attr, value, likes, others, gold))
    return options


def cases(catalog, article):
    ids = sorted(p for p, v in catalog.items() if v["subcategory"] == article)
    seed = hashlib.sha256(f"{SEED}/{article}".encode()).digest()
    rng = random.Random(int.from_bytes(seed, "big"))
    for block in range(BLOCKS):
        for _ in range(50):
            rng.shuffle(ids)
            prefix = tuple(ids[: len(ids) // 2])
            pool = tuple(sorted(ids[len(prefix) :]))
            choices = available(prefix, pool, catalog)
            if len(choices) >= 2:
                break
        else:
            raise ValueError(f"Insufficient attributes for {article}")
        rng.shuffle(choices)
        for j, scenario in enumerate(SCENARIOS * 2):
            shopper = f"{article}/{block}/{j}"
            attr, value, likes, others, gold = choices[j % len(choices)]
            a, b = rng.sample(likes, 2)
            c, d = rng.sample(others, 2)
            prior = [(45, "select", c, False), (37, "like", d, False)]
            if scenario == "stable":
                events = [(35, "like", a, False), (21, "reference", c, False), (7, "select", b, False)]
            elif scenario == "avoid":
                events = [(8, "dislike", a, False), (2, "dislike", b, False)]
                gold = frozenset(pool) - gold
            elif scenario == "return":
                events = [*prior, (3, "like", a, False), (1, "select", b, False)]
            else:
                events = [*prior, (2 / 1440, "like", a, True), (1 / 1440, "select", b, True)]
            for step in (0, 1, 2) if scenario == "switch" else (2,):
                yield Case(
                    shopper,
                    article,
                    block,
                    scenario,
                    step,
                    attr,
                    value,
                    prefix,
                    pool,
                    gold,
                    tuple(events[: len(events) - 2 + step]),
                )


def shuffled(cases):
    """Other histories on the exact same candidate pool and feedback horizon."""
    groups = defaultdict(list)
    for case in cases:
        groups[case.article, case.block, case.scenario, case.step].append(case)
    for group in groups.values():
        for i, case in enumerate(group):
            other = group[(i + 1) % len(group)]
            if case.shopper == other.shopper or case.pool != other.pool:
                raise ValueError("Bad permutation")
            yield case, other
