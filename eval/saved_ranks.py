"""Probe saved searches by recency, changing the order but keeping the last page fixed."""

from collections import Counter
from hashlib import sha256

from backend.constraints import _words
from backend.shopping_language import normalize

from .context_policy_report import ProgramExpected, check_intervention, grouped_delta
from .context_protocol import INTERRUPTIONS, SOURCE
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .policy_examples import catalog
from .retention_examples import COMMON
from .role_study import grade
from .transfer_report import totals

TASKS = SOURCE / "saved_ranks.jsonl"
ARMS = ("eleventh-context", "eleventh-heads", "context", "recent-only")
RANKS = (("previous", "third"), ("second", "fourth"), ("oldest", "unknown"))
COUNT = 12
ORDER = {"previous": 1, "second": 2, "third": 3, "fourth": 4, "oldest": 4}


def reserve(groups):
    """Draw six types outside the auxiliary training vocabulary, without repeating a history."""
    counts = Counter()
    names = [key for key, *_ in catalog() if key not in COMMON]
    earlier = {frozenset(g) for g in groups if len(g) >= 6}
    chosen = []
    for seed in range(1000):
        trial = sorted(names, key=lambda k: (counts[k], sha256(f"rank/{seed}/{k}".encode()).digest()))[:6]
        if any(set(trial) <= g for g in earlier):
            continue
        counts.update(trial)
        earlier.add(frozenset(trial))
        chosen.append(trial)
        if len(chosen) == COUNT:
            return chosen
    raise ValueError("Could not reserve unseen six-category histories")


def operation(index, rank):
    """For each available address pair two lookups with a detail and a comparison."""
    if rank == "unknown":
        return {"tools": "ask_clarification", "pending": "topic"}
    block, pair = divmod(index, len(RANKS))
    if block == 1:
        # The single item number must differ from the saved search rank.
        return {"tools": "search_products get_product_details", "select": [(2, 3, 1)[pair]]}
    if block == 3:
        return {"tools": "search_products compare_products", "select": [[2, 3], [1, 3], [1, 2]][pair]}
    return {"tools": "search_products"}


def check_group(rows, names, index):
    ranks = RANKS[index % len(RANKS)]
    if len(names) != 6 or len(set(names)) != 6:
        raise ValueError("A history requires six distinct categories")
    if any(len(r["setup"]) != 15 for r in rows) or len({r["contrast"] for r in rows}) != 1:
        raise ValueError("Expected a matched 16-turn contrast")
    if [r["family"] for r in rows] != list(ranks) * 2:
        raise ValueError("Incorrect saved-search references")
    setup = rows[0]["setup"]
    # One earlier topic expires. Rotate the four survivors by two slots,
    # moving their whole three-turn blocks. Keep the same active search.
    other = setup[:1] + setup[7:13] + setup[1:7] + setup[13:]
    if [r["setup"] for r in rows] != [setup, setup, other, other]:
        raise ValueError("Only the order of the four inactive searches can change")
    if [i for i, t in enumerate(setup) if "filters" in t] != [0, 1, 4, 7, 10, 13]:
        raise ValueError("Expected exactly six separate searches")
    pages = [t["filters"] for t in setup if "filters" in t]
    if (
        any(t["tools"] != "search_products" for t in setup if "filters" in t)
        or [p["subcategories"] for p in pages] != [[k] for k in names]
        or len({p["max_price"] for p in pages}) != 6
    ):
        raise ValueError("The reserved categories need six distinct ceilings")
    for i, row in enumerate(rows):
        history = [t["filters"] for t in row["setup"] if "filters" in t]
        final = row["probe"]
        for lang in ("en", "zh"):
            if len(set(final[lang])) != 2 or final[lang] != rows[i % 2]["probe"][lang]:
                raise ValueError("Final wording must be unchanged under rotation")
        step = {k: v for k, v in final.items() if k not in {"en", "zh", "protect", "filters"}}
        if row["family"] == "unknown":
            if step != operation(index, row["family"]) or "filters" in final:
                raise ValueError("A fifth inactive search is unavailable and requires clarification")
        elif final["filters"] != history[-1 - ORDER[row["family"]]]:
            raise ValueError("Wrong saved filters for this ordering")
        elif step != operation(index, row["family"]):
            raise ValueError("Wrong inspection on the restored page")


def validate(protocol, check_script, products, vocab):
    rows = load_queries(TASKS)
    if len(rows) != 4 * COUNT or len({r["contrast"] for r in rows}) != COUNT:
        raise ValueError("Unexpected number of saved-search histories")
    for i, names in enumerate(protocol["rank_groups"]):
        check_group(rows[4 * i : 4 * i + 4], names, i)
    for row in rows:
        check_script(row, products)
        for lang in ("en", "zh"):
            for text in row["probe"][lang]:
                if vocab.topic_pattern.search(_words(normalize(text))):
                    raise ValueError("The final request cannot name a category")
    episodes = expand(rows)
    return {
        "rank_sha256": sha(TASKS),
        "rank_episodes": len(episodes),
        "rank_turns": sum(len(e["turns"]) for e in episodes),
    }


def results(folder, protocol):
    scores, common = {}, {}
    for arm in ARMS:
        scores[arm] = grade(
            folder,
            arm,
            TASKS,
            ProgramExpected,
            protocol,
            protocol["sealed"],
            common,
            previous=INTERRUPTIONS,
        )
    check_intervention(scores["context"], scores["recent-only"], "recent-only")
    return scores


def matched_rows(rows):
    """Check each counterfactual against the page actually returned by this service."""
    for i in range(0, len(rows), 16):
        for a, b in zip(rows[i : i + 8], rows[i + 8 : i + 16], strict=True):
            if a.case["turns"][-1]["say"] != b.case["turns"][-1]["say"]:
                raise ValueError("Different questions after rotation")
            if a.case["family"] != "unknown":
                yield a, b


def report(scores):
    summary, controls, differences, actions = [], [], [], []
    for arm, rows in scores.items():
        counts = [fraction([e for e in rows if e.case["family"] == f]) for ranks in RANKS for f in ranks]
        summary.append([arm, fraction(rows), *counts])
        ready = [e for e in rows if e.setup_ok]
        pairs = list(matched_rows(rows))
        recoverable = [e for e in rows if e.case["family"] != "unknown"]
        restored = [e for e in recoverable if e.setup_ok]
        recovered = sum(
            e.rows[-1]["response"]["agent"]["filters"] == e.case["turns"][-1]["filters"] for e in restored
        )
        actions.append(
            [
                arm,
                fraction(recoverable),
                *[
                    fraction(
                        [e for e in recoverable if e.case["turns"][-1]["tools"] == "search_products" + op]
                    )
                    for op in ("", " get_product_details", " compare_products")
                ],
                f"{recovered}/{len(restored)}",
                *[fraction([e for e in rows if e.case["language"] == lang]) for lang in ("en", "zh")],
            ]
        )

        def visible(e):
            agent = e.rows[-2]["response"]["agent"]
            return agent["filters"], agent["visible_ids"], agent["focus"], agent["compared"]

        identical = [(a, b) for a, b in pairs if a.setup_ok and b.setup_ok and visible(a) == visible(b)]
        t = totals(rows)
        controls.append(
            [
                arm,
                len(rows) - len(ready),
                f"{sum(e.passed for e in ready)}/{len(ready)}",
                f"{sum(a.passed and b.passed for a, b in pairs)}/{len(pairs)}",
                f"{sum(a.passed and b.passed for a, b in identical)}/{len(identical)}",
                f"{t['outside']}/{t['protected']}",
                f"{t['with_call']}/{t['text']}",
                t["fallback"],
            ]
        )
        if arm != "context":
            d = grouped_delta(rows, scores["context"], TASKS)
            differences.append([arm, d[1], d[2], d[-2], d[-1]])
    return (
        "\n\n".join(
            [
                "# Can the shopper refer to a saved search by its position?",
                (
                    "Each of 12 groups has six categories, two orderings, two endings and four English or Chinese phrasings. "
                    "All 16 turns must pass. The shopper moves on from the initial search, visits four other categories and then opens a sixth one. "
                    "The initial search has expired. The last request gives no category name or price. "
                    "The agent must recover the specified filters or ask about an unavailable fifth search while preserving the active page."
                ),
                table(
                    [
                        "Policy",
                        "All",
                        "Previous",
                        "Third",
                        "Second",
                        "Fourth",
                        "Oldest left",
                        "Fifth (ask)",
                    ],
                    summary,
                ),
                (
                    "Of the 160 requests for an available search, 80 end after retrieval, 40 ask to open one item and "
                    "40 ask for a comparison. In the detail tasks, the requested item and the saved search occupy different positions. "
                    "The filter column checks recovery after valid setups, even if the subsequent operation failed. Language counts include all endings."
                ),
                table(
                    [
                        "Policy",
                        "Available",
                        "Search",
                        "Open",
                        "Compare",
                        "Filters after valid setup",
                        "English",
                        "Chinese",
                    ],
                    actions,
                ),
                (
                    "To rule out a fixed category or price preference we move the four inactive searches by two slots while keeping the active page and request identical. "
                    "“Both orders” counts correct results in both histories, excluding requests for an expired search. "
                    "“Same page” restricts this to pairs with two valid setups and the same visible products, filters, focus and comparison group. "
                    "Outside counts protected turns that return an out-of-budget item."
                ),
                table(
                    [
                        "Policy",
                        "Earlier failures",
                        "Correct after valid setup",
                        "Both orders",
                        "Same page",
                        "Outside",
                        "Qwen turns",
                        "Fallback",
                    ],
                    controls,
                ),
                table(["Compared with", "Gained", "Lost", "Change (pp)", "95% interval (pp)"], differences),
                (
                    "The intervals resample the 12 groups. Eleventh-heads uses the previous decision layers on the updated service. "
                    "Recent-only removes saved searches on the last turn. Asking for an expired search may still pass in this arm. "
                    "These scripted cases use the same catalog as the [main test](../README.md). They measure retrieval of earlier search settings. Free-form transcript recall remains untested."
                ),
                "[Scripts](../../../saved_ranks.jsonl) · [First failures](misses.md) · [Frozen selection](../protocol.json)",
            ]
        )
        + "\n"
    )
