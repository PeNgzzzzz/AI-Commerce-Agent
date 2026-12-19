"""Inspect category roles and compare endings after an identical correct setup, offline."""

import argparse
import json
from itertools import combinations

from backend.constraints import TOPIC_GROUPS, CatalogVocabulary, _words
from backend.embeddings import load_catalog
from backend.shopping_language import normalize
from eval import filter_study
from eval.context_policy_report import ProgramExpected
from eval.context_protocol import RETENTION, ROUTING_TASKS, STUDIES, SUITES
from eval.dataset import load_queries
from eval.filter_examples import filter_batches
from eval.generalization import expand
from eval.generalization_report import fraction, table
from eval.price_limits import cases as price_cases
from eval.role_examples import relation_batches
from eval.role_study import ARCHIVE, ARMS, PROTOCOL, REPLAYS, SOURCES, TASKS, grade
from eval.topic_routing import RoutingExpected
from eval.transfer_protocol import PRIOR
from eval.transfer_protocol import SOURCES as ORIGINAL_INPUTS

from .inspect_planner import inspect_episode, phrase_form


def members(names):
    return {item for name in names for item in TOPIC_GROUPS.get(name, (name,))}


def training_groups(batches, vocab, forms=None):
    """Cover even incidental and negated mentions and expand family names before counting."""
    groups = (set(), set(), set())
    for _, batch in batches:
        for row, context in batch:
            text = normalize(row.message)
            if forms is not None:
                forms.add(phrase_form(vocab, text))
            names = members(vocab.topics[m] for m in vocab.topic_pattern.findall(_words(text)))
            active = names | members(context.filters.subcategories)
            saved = active | members(name for name, _, _ in context.topics)
            for output, types in zip(groups, (names, active, saved), strict=True):
                if len(types) > 1:
                    output.add(frozenset(types))
    return groups


def combinations_seen(groups, size):
    return {entry for group in groups for entry in combinations(sorted(group), size)}


def prior_forms(form, catalog, vocab):
    """A sensitivity check. The shop's normalization can discard some Chinese context."""
    prior = {form(row.message) for _, rows in relation_batches() for row, _ in rows}
    # Preserve word boundaries until after entity masking, including for
    # original retrieval queries and the price and development checks.
    prior.update(form(turn["say"]) for turn, _ in price_cases(catalog))
    for name in ("context_development.json", "topics_development.json"):
        prior.update(form(text) for text in json.loads(PRIOR.with_name(name).read_text()))
    for path in ORIGINAL_INPUTS:
        if path != PRIOR:
            for case in load_queries(path):
                for turn in case.get("turns", [case]):
                    if text := turn.get("say") or turn.get("query"):
                        prior.add(form(text))
    for path in (
        PRIOR,
        *(path for path, *_ in SUITES.values()),
        *(s.tasks for s in STUDIES),
        ROUTING_TASKS,
        RETENTION.routing,
        REPLAYS["pairs"][0],
    ):
        for case in expand(load_queries(path)):
            prior.update(form(t["say"]) for t in case["turns"] if "say" in t)
    return prior, training_groups(RETENTION.batches(), vocab, prior)


def filter_overlap(prior, main_groups, tasks, vocab):
    """Count distinct groups without using any service responses or scores."""
    extra = training_groups(filter_batches(), vocab, prior)
    groups = [a | b for a, b in zip(main_groups, extra, strict=True)]
    saved_active, other_pairs, triples = set(), set(), set()
    for task in load_queries(tasks):
        if task["family"] != "switch":
            continue
        names = [t["filters"]["subcategories"][0] for t in task["setup"] if "filters" in t]
        saved_active.add(tuple(sorted((names[0], names[-1]))))
        triples.add(tuple(sorted(task["order"])))
        other_pairs.update(combinations(sorted(task["order"]), 2))
    rows = []
    for name, sample, size in (
        ("Saved and active", saved_active, 2),
        ("Any two of the three names", other_pairs, 2),
        ("All three names", triples, 3),
    ):
        remaining = [len(sample - combinations_seen(g, size)) for g in groups]
        rows.append([name, len(sample), *remaining])
    print("Category combinations absent from training as more context is included")
    print(table(["Group", "Distinct", "Message only", "With active", "With saved"], rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overlap", action="store_true")
    parser.add_argument("--sample", choices=("targets", "sources", "filters"))
    parser.add_argument("--pair", "--group", metavar="CONTRAST_ID")
    parser.add_argument("--language", choices=("en", "zh"), default="en")
    parser.add_argument("--style", choices=("direct", "conversational"), default="direct")
    parser.add_argument("--arm", choices=sorted(set(ARMS) | set(filter_study.ARMS)), default="context")
    args = parser.parse_args()
    reference = json.loads(PROTOCOL.read_text())
    products = load_catalog()
    vocab = CatalogVocabulary(products)
    catalog = {str(p["id"]): p for p in products}

    def form(text):
        return phrase_form(vocab, normalize(text))

    if args.overlap:
        prior, main_groups = prior_forms(form, catalog, vocab)
    matched = {}
    for sample, path, tasks, check in (
        ("targets", ARCHIVE, TASKS, RoutingExpected),
        ("sources", ARCHIVE / "sources", SOURCES, ProgramExpected),
        ("filters", filter_study.ARCHIVE, filter_study.TASKS, ProgramExpected),
    ):
        if args.sample and args.sample != sample:
            continue
        if args.pair and args.pair not in {t["contrast"] for t in load_queries(tasks)}:
            continue
        if sample == "filters":
            scores = filter_study.results(path, json.loads(filter_study.PROTOCOL.read_text()))
            if args.overlap:
                for source in (TASKS, SOURCES):
                    for case in expand(load_queries(source)):
                        prior.update(form(t["say"]) for t in case["turns"])
                filter_overlap(prior, main_groups, tasks, vocab)
        else:
            scores = {
                arm: grade(path, arm, tasks, check, reference, reference["sealed"], matched) for arm in ARMS
            }
        if args.pair:
            if args.arm not in scores:
                parser.error(f"Arm {args.arm} not recorded for {sample}")
            names = {t["id"]: t["contrast"] for t in load_queries(tasks)}
            for episode in scores[args.arm]:
                case = episode.case
                if (names[case["task"]], case["language"], case["wording"]) == (
                    args.pair,
                    args.language,
                    args.style,
                ):
                    print(inspect_episode(episode, catalog))
                    print("Final proposal", episode.rows[-1]["plan"])
            return
        aligned = [filter_study.aligned(rows) for rows in zip(*scores.values(), strict=True)]
        columns = ["Arm", "All", "Same correct setup", "Qwen turns", "All turns"]
        if args.overlap:
            columns.extend(["New ending", "All turns new"])
        summary = []
        for arm, episodes in scores.items():
            same = [e for e, ok in zip(episodes, aligned, strict=True) if ok]
            count = sum(bool(row["calls"]) for e in episodes for row in e.rows)
            row = [arm, fraction(episodes), fraction(same), count, sum(len(e.rows) for e in episodes)]
            if args.overlap:
                ending, all_text = [], []
                for e in episodes:
                    unknown = [form(t["say"]) not in prior for t in e.case["turns"]]
                    if unknown[-1]:
                        ending.append(e)
                    if all(unknown):
                        all_text.append(e)
                row.extend([fraction(ending), fraction(all_text)])
            summary.append(row)
        print(sample, table(columns, summary), sep="\n")
    if args.pair:
        parser.error("Unknown contrast or sample")


if __name__ == "__main__":
    main()
