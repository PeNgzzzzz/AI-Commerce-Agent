"""Regrade an archived study and inspect model proposals, actual tool calls and failures offline."""

import argparse
import re
from itertools import combinations, pairwise

from backend.constraints import TOPIC_GROUPS, CatalogVocabulary, _words
from backend.embeddings import load_catalog
from backend.shopping_language import normalize
from eval.context_policy_report import runs, topic_subsets
from eval.context_protocol import ROUTING_TASKS, STUDIES, topic_path
from eval.dataset import load_queries
from eval.generalization import expand
from eval.generalization_report import fraction
from eval.planning_ablation import MASK, examine
from eval.transfer_protocol import PRIOR
from eval.transfer_report import SUITES


def summary(series):
    """Count conversation length and final program length from the labels, even on failed turns."""
    groups = [[] for _ in range(4)]
    for e in series:
        follow_up = len(e.case["turns"]) > 1
        compound = len(e.case["turns"][-1]["tools"].split()) > 1
        groups[2 * follow_up + compound].append(e)
    return "  ".join(f"{fraction(group):>8}" for group in [*groups, series])


def stages(series):
    """Count each session once, even if a setup error propagates to later turns."""
    setup = [e for e in series if e.setup_ok]
    ordered = [e for e in setup if e.rows[-1]["checks"]["tool_sequence"]]
    complete = sum(e.passed for e in ordered)
    return len(series) - len(setup), len(setup) - len(ordered), len(ordered) - complete, complete


def print_stages(arm, series):
    multi = [e for e in series if len(e.case["turns"]) > 1]
    for label, group in (("all", series), ("multi-turn", multi)):
        for minimum in (1, 2, 3):
            subset = [e for e in group if len(e.case["turns"][-1]["tools"].split()) >= minimum]
            early, order, checks, passed = stages(subset)
            print(
                f"{arm:<18} {label:<11} {minimum}+     {early:>6} {order:>7}"
                f" {checks:>10} {passed:>7} {len(subset):>7}"
            )


def print_topics(arm, series):
    for label, group in topic_subsets(series).items():
        if group:
            early, order, checks, passed = stages(group)
            print(f"{arm:<18} {label:<30} {early:>5} {order:>6} {checks:>6} {passed:>6} {len(group):>6}")


def transitions(task):
    """Adjacent changes of category, ignoring turns without new category filters."""
    groups = topic_path([*task["setup"], task["probe"]])
    return set(pairwise(names for _, names in groups))


def phrase_form(vocab, normalized):
    """Ignore known product types, colors, brands and numbers in a second wording audit."""
    text = re.sub(r"\d+(?:\.\d+)?", " _amount_ ", normalized)
    text = re.sub(r"[^\w]+", " ", text)
    for names, slot in (
        (vocab.topic_pattern, "_category_"),
        (vocab.color_pattern, "_color_"),
        (vocab.brand_pattern, "_brand_"),
    ):
        text = names.sub(slot, text)
    return "".join(text.split())


def training_pairs(batches, *, forms=None):
    """Audit lexical overlap, including negated mentions and expanding broad family nouns."""
    vocab = CatalogVocabulary(load_catalog())
    together, with_active, with_state = set(), set(), set()
    for _, rows in batches:
        for row, ctx in rows:
            message = normalize(row.message)
            if forms is not None:
                forms.add(phrase_form(vocab, message))
            tokens = _words(message)
            names = {vocab.topics[m] for m in vocab.topic_pattern.findall(tokens)}
            explicit = {item for name in names for item in TOPIC_GROUPS.get(name, (name,))}
            together.update(combinations(sorted(explicit), 2))
            active = explicit | ctx.filters.subcategories
            with_active.update(combinations(sorted(active), 2))
            with_state.update(combinations(sorted(active | {name for name, _, _ in ctx.topics}), 2))
    return together, with_active, with_state


def print_overlap(study, scores, arms):
    previous = [PRIOR, *(path for path, *_ in SUITES.values())]
    previous.extend(s.tasks for s in STUDIES[: STUDIES.index(study)])
    if study.retention:
        previous.append(ROUTING_TASKS)
    old = {p for path in previous for task in load_queries(path) for p in transitions(task)}
    moves = {t["id"]: transitions(t) for t in load_queries(study.tasks)}
    directed = set().union(*moves.values())
    print(f"Ordered changes absent from earlier evaluations    {len(directed - old)}/{len(directed)}")
    # Training rows are individual requests, not full dialogues. Compare unordered
    # pairs of concrete types and keep a separate count for synthetic history.
    pairs = {
        key: {tuple(sorted(a | b)) for a, b in edges if len(a) == len(b) == 1}
        for key, edges in moves.items()
    }
    sample = set().union(*pairs.values())
    forms = set() if study.retention else None
    together, with_active, with_state = training_pairs(study.batches(), forms=forms)
    print(f"Unordered pairs absent from training messages    {len(sample - together)}/{len(sample)}")
    print(f"Still absent when including the active category {len(sample - with_active)}/{len(sample)}")
    print(f"Still absent when including synthetic state      {len(sample - with_state)}/{len(sample)}")
    print("Sessions with at least one concrete change. A new pair never shared a training message.")
    print(f"{'arm':<22} {'any new pair':>15} {'only seen pairs':>17}")
    for arm in arms:
        unseen, seen = [], []
        for episode in scores[arm]:
            current = pairs[episode.case["task"]]
            if current:
                (unseen if current - together else seen).append(episode)
        print(f"{arm:<22} {fraction(unseen):>15} {fraction(seen):>17}")
    if forms is not None:
        vocab = CatalogVocabulary(load_catalog())
        forms.update(
            phrase_form(vocab, normalize(turn["say"]))
            for path in previous
            for case in expand(load_queries(path))
            for turn in case["turns"]
            if "say" in turn
        )
        print(
            "After masking known slots, count a session only if its wording is new to training and prior runs."
        )
        print(f"{'arm':<22} {'new ending':>15} {'all text new':>17}")
        for arm in arms:
            ending, all_text = [], []
            for e in scores[arm]:
                fresh = [
                    phrase_form(vocab, normalize(t["say"])) not in forms
                    for t in e.case["turns"]
                    if "say" in t
                ]
                if fresh and fresh[-1]:
                    ending.append(e)
                    if all(fresh):
                        all_text.append(e)
            print(f"{arm:<22} {fraction(ending):>15} {fraction(all_text):>17}")


def step_text(step):
    info = [str(step[k]) for k in ("positions", "priority", "status") if k in step]
    return f"{step['name']}({', '.join(info)})"


def inspect_episode(e, catalog):
    case = e.case
    status = "PASS" if e.passed else "FAIL"
    lines = [f"{case['id']}  {case['task']}  {case['language']}  {case['wording']}  {status}"]
    filters = {}
    for turn, row in zip(case["turns"], e.rows, strict=True):
        plan = row["plan"] or {}
        agent = row["response"]["agent"]
        message = turn["say"] if "say" in turn else f"[photo {turn['photo']}]"
        lines.append(f"  {row['turn']}. {message}")
        history = row.get("history") or {}
        memory = history.get("session") or {}
        if any(memory.values()):
            label = "before" if history["used"] == history["actual"] else "before intervention"
            lines.append("     " + label + "  " + "  ".join(f"{k}={v}" for k, v in memory.items() if v))
        fields = ("route", "goal", "scope", "review", "treatment", "target", "source")
        proposal = " ".join(f"{k}={plan[k]}" for k in fields if k in plan)
        lines.append(f"     {row['origin']}  {proposal}".rstrip())
        lines.append("     " + " -> ".join(step_text(s) for s in agent["steps"]))
        state = ("compared", "selected", "focus", "pending")
        lines.append("     " + "  ".join(f"{k}={agent[k]}" for k in state))
        if row["passed"] and (
            agent["filters"] != filters
            or plan.get("treatment", "").startswith(("carry_", "recall", "redirect"))
        ):
            lines.append(f"     filters={agent['filters']}")
        filters = agent.get("filters", {})
        if any(s["name"] == "choose_product" for s in agent["steps"]):
            for pos, product in enumerate(agent["visible_ids"], 1):
                p = catalog[str(product)]
                lines.append(f"     #{pos}  USD {p['price']}  stars={p['rating']}  {p['name']}")
        if not row["passed"]:
            failed = [k for k, passed in row["checks"].items() if not passed]
            if row["outside"]:
                failed.append("outside")
            lines.append("     FAIL  " + ", ".join(failed))
            target = {k: v for k, v in turn.items() if k not in ("say", "protect")}
            lines.append(f"     expected={target}")
            if "filters" in turn or row["outside"]:
                lines.append(f"     filters={agent['filters']}  protected={turn.get('protect')}")
    return "\n".join(lines)


def main():
    studies = {s.name: s for s in STUDIES}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ids", nargs="*", help="Session IDs from scores.md, for example g-001 g-002")
    parser.add_argument("--study", choices=studies, default=STUDIES[-1].name)
    parser.add_argument("--arm", action="append", help="Run name from the summary. Repeat to compare.")
    reports = parser.add_mutually_exclusive_group()
    reports.add_argument("--topics", action="store_true", help="Compare category changes and long sessions")
    reports.add_argument("--overlap", action="store_true", help="Audit category pairs in prior requests")
    reports.add_argument(
        "--stages",
        action="store_true",
        help="Separate setup failures, final tool mismatches and other misses",
    )
    args = parser.parse_args()
    if args.ids and (args.stages or args.topics or args.overlap):
        parser.error("Choose a breakdown or individual session IDs")
    study = studies[args.study]
    scores = runs(study.archive, study)
    if study.planning:
        scores[MASK] = examine(study.archive, study, verify=True)[1]
    arms = args.arm or (["context"] if args.ids else list(scores))
    for arm in arms:
        if arm not in scores:
            parser.error(f"Choose an arm from {', '.join(scores)}")
    if args.overlap:
        print_overlap(study, scores, arms)
        return
    if args.topics:
        print("Rows overlap. A return revisits an earlier category after a change.")
        print(f"{'arm':<18} {'sessions':<30} setup  order  other   pass  total")
        for arm in arms:
            print_topics(arm, scores[arm])
        return
    if args.stages:
        print(
            "Rows overlap. The tools column gives the minimum number of steps requested on the last turn."
        )
        print(
            "Each failed session counts once per row, under setup, final tool order or other final checks."
        )
        print(f"{'arm':<18} {'sessions':<11} tools   setup   order      other    pass   total")
        for arm in arms:
            print_stages(arm, scores[arm])
        return
    if not args.ids:
        print("Complete sessions by length and tools requested on the final turn")
        print("                     Single turn         Multiple turns")
        print(f"{'arm':<18}   1 tool  2+ tools    1 tool  2+ tools       all")
        for arm in arms:
            print(f"{arm:<18} {summary(scores[arm])}")
        return
    catalog = {str(p["id"]): p for p in load_catalog()}
    for arm in arms:
        episodes = {e.case["id"]: e for e in scores[arm]}
        for sid in args.ids:
            if sid not in episodes:
                parser.error(f"Unknown session {sid} in {study.name}")
            print(f"\n[{study.name} / {arm}] {inspect_episode(episodes[sid], catalog)}")


if __name__ == "__main__":
    main()
