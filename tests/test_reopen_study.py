"""Check the independent labels for histories with exactly one intervening return."""

import unittest
from collections import Counter
from copy import deepcopy
from itertools import permutations

from eval import reopen_protocol as spec
from eval.generalization import expand
from eval.generalization_report import Episode
from eval.reopen_study import action_contrasts, contrasts, setup_rows


def fixture(index):
    group = {"names": list("ABCDEF"), "caps": [91, 92, 93, 94, 95, 96], "revised": 58, "fresh": 73}
    labels = {k: (k, k) for k in group["names"]}
    rows = []
    for length, returned, family in spec.combinations_for_group():
        position, ledger = spec.schedule(group, index, returned)
        setup = []
        for i, filters in enumerate(ledger):
            text = filters["subcategories"][0] if i == position else f"t{i}"
            setup.append(
                {
                    "en": text,
                    "zh": f"z {text}",
                    "tools": "refine_search" if i == position + 1 else "search_products",
                    "filters": filters,
                }
            )
        for n in range(length - len(setup) - 3):
            task = spec.ACTIONS[1 + n % 3]
            setup.append(dict(en=f"read {n}", zh=f"z read {n}", tools=task, **fields(task)))
        for n, step in enumerate(spec.choice(index)):
            setup.append(dict(en=f"action {n}", zh=f"z action {n}", **step))
        noun = (
            " ".join(group["names"][n] for n in spec.order(index))
            if family in ("named", "fresh")
            else group["names"][1 - index % 2]
        )
        probe = {lang: [f"{lang} {family} {noun} {k}" for k in range(2)] for lang in ("en", "zh")}
        if family == "fresh":
            for lang, label in (("en", "$73"), ("zh", "73美元")):
                probe[lang] = [f"{phrase} {label}" for phrase in probe[lang]]
        expected = spec.expected(group, index, returned, family)
        if expected is None:
            probe.update(tools="ask_clarification", pending="topic")
        else:
            action = spec.operation(index, family)
            probe.update(filters=expected, tools=("search_products " + action).strip(), **fields(action))
        key = f"return-{index + 1:02}"
        rows.append(
            {
                "id": f"{key}-{length}-{returned}-{family}",
                "contrast": key,
                "family": family,
                "setup": setup,
                "probe": probe,
            }
        )
    return rows, group, labels


def fields(op):
    return {
        "get_product_details": {"select": [2]},
        "compare_products": {"select": [1, 3]},
        "choose_product": {"priority": "rating", "among": [3, 2]},
        "": {},
    }[op]


class LanguageControlTests(unittest.TestCase):
    def test_mask_only_the_final_encoder_input_and_verify_snapshot_and_prefix(self):
        from contextlib import ExitStack

        from backend import qwen_policy
        from eval.policy_ablation import digest
        from eval.reopen_study import check_prompts, mask_prompt

        turns = [{"say": "Can we look at shirts?"}, {"say": "Please show me the second one."}]
        original = qwen_policy.prompt
        baseline = Episode({"turns": turns}, [])
        control = deepcopy(baseline)
        with ExitStack() as stack:
            events = mask_prompt(stack, [], "without-message")
            for i, step in enumerate(turns):
                before = {"final": bool(i), "mode": "list", "actual": "before", "used": "before"}
                events.append(before.copy())
                value = qwen_policy.prompt("list", step["say"])
                self.assertEqual(value, original("list", "" if i else step["say"]))
                row = {"history": before, "origin": "qwen", "calls": [{}], "plan": {}, "response": {}}
                baseline.rows.append(row)
                control.rows.append({**row, "history": events[-1]})
        self.assertIs(qwen_policy.prompt, original)
        control.rows[-1]["plan"] = {"goal": "list"}
        check_prompts([baseline], [control])
        for index, key, value in (
            (0, "response", {"wrong": True}),
            (1, "calls", []),
            (1, "history", {**events[1], "used": "different"}),
            (0, "history", {**events[0], "encoder_sha256": digest(original("list", ""))}),
            (1, "history", {**events[1], "encoder_sha256": digest(original("list", turns[1]["say"]))}),
        ):
            with self.subTest(index=index, key=key):
                invalid = deepcopy(control)
                invalid.rows[index][key] = value
                with self.assertRaises(ValueError):
                    check_prompts([baseline], [invalid])


class ReopenChecks(unittest.TestCase):
    def test_count_price_exposure_once_but_propagate_failure_on_shared_history(self):
        from types import SimpleNamespace

        from eval.reopen_study import budget_exposure

        first = {"passed": True}
        missed = {"passed": False, "outside": True}
        late = {"passed": False, "outside": True}
        end = {"passed": False, "outside": False}
        episodes = [
            SimpleNamespace(rows=[first, missed, late]),
            SimpleNamespace(rows=[{**r, "reused_from": "prior"} for r in (first, missed)] + [end]),
        ]
        clean, prior = budget_exposure(episodes)
        self.assertEqual(clean, [first, missed])
        self.assertEqual(prior, [late, end])

    def test_history_address_and_product_order_have_separate_annotations(self):
        probe = {
            "select": [2, 1],
            "en": ["first second first", "2 1 1"],
            "zh": ["第一 第二 第一", "2 1 1"],
        }
        spec.check_addresses(probe, 0)
        for wrong in ("1 2 1", "2 1 first", "2 1 1 1"):
            with self.assertRaises(ValueError):
                spec.check_addresses({**probe, "en": [probe["en"][0], wrong]}, 0)
        with self.assertRaises(ValueError):
            spec.check_addresses({**probe, "select": [2, 3]}, 0)
        variants = Counter((i % 2, i // 6 % 2) for i in range(spec.COUNT) if spec.operation(i, "rank"))
        self.assertEqual(sorted(variants.values()), [6, 6, 6, 6])

    def test_all_positions_and_operations_are_balanced(self):
        orders = Counter(tuple(spec.order(i)) for i in range(spec.COUNT))
        self.assertEqual(orders, Counter({p: 4 for p in permutations(range(3))}))
        for family in spec.FAMILIES:
            cells = Counter((i % 2, spec.rank(i), spec.operation(i, family)) for i in range(spec.COUNT))
            self.assertEqual(len(cells), 18 if family == "rank" else 24)
            actions = Counter(spec.operation(i, family) for i in range(spec.COUNT))
            self.assertEqual(len(actions), 3 if family == "rank" else 4)
            self.assertEqual(len(set(actions.values())), 1)
        reviews = Counter(
            (spec.choice(i)[1]["tools"], spec.choice(i)[1]["priority"]) for i in range(spec.COUNT)
        )
        self.assertEqual(sorted(reviews.values()), [6, 6, 6, 6])
        for i in range(spec.COUNT):
            rows, group, labels = fixture(i)
            spec.check_group(rows, group, i, labels)
            for k in (0, 1):
                # Reconstruct the four-slot ledger without using the expected helper.
                active, last = None, None
                saved = {}
                for t in rows[k * len(spec.FAMILIES)]["setup"][:-2]:
                    filters = t["filters"]
                    category = filters["subcategories"][0]
                    if active and active != category:
                        saved[active] = last
                    active, last = category, filters
                    saved.pop(active, None)
                    if len(saved) > 4:
                        del saved[next(iter(saved))]
                self.assertNotIn("BA"[k], saved)
                self.assertEqual(len(saved), 4)
                restored = list(reversed(saved))[spec.rank(i) - 1]
                self.assertEqual(restored, "AB"[k])
                self.assertEqual(saved[restored], spec.expected(group, i, k, "rank"))
                self.assertEqual(saved[restored]["max_price"], 58)
                self.assertTrue(saved[restored]["in_stock"])
                self.assertEqual(sum(spec.expected(group, i, k, f) is None for f in spec.FAMILIES), 1)
                reset = spec.expected(group, i, k, "fresh")
                self.assertEqual(reset["subcategories"], ["AB"[i % 2]])
                self.assertEqual(reset["max_price"], 73)
                self.assertNotIn("in_stock", reset)
                self.assertEqual(spec.operation(i, "fresh"), spec.operation(i, "named"))

    def test_review_cannot_change_the_candidates_or_add_a_second_comparison(self):
        for key, value in (
            ("among", [3, 1]),
            ("select", [1, 2]),
            ("tools", "compare_products choose_product"),
        ):
            rows, group, labels = fixture(0)
            for row in rows:
                row["setup"][-1][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                spec.check_group(rows, group, 0, labels)

    def test_explicit_second_comparison_leaves_the_winning_card_to_the_catalog(self):
        for i in range(spec.COUNT):
            lookup, choice = spec.choice(i)
            self.assertEqual(choice["among"], lookup["select"])
            self.assertNotIn("select", choice)

    def test_only_the_intervening_name_can_change(self):
        for slot in ("setup", "probe", "eviction", "caption", "budget"):
            rows, group, labels = deepcopy(fixture(1))
            if slot == "setup":
                for row in rows[5:10] + rows[15:20]:
                    row["setup"][6]["en"] = "something else"
            elif slot == "caption":
                for row in rows[5:10] + rows[15:20]:
                    row["setup"][5]["zh"] += " again"
            elif slot == "eviction":
                rows[0]["probe"]["pending"] = "budget"
            elif slot == "budget":
                rows[1]["probe"]["filters"]["max_price"] = 91
            else:
                rows[5]["probe"]["en"][0] += " later"
            with self.subTest(slot=slot), self.assertRaises(ValueError):
                spec.check_group(rows, group, 1, labels)

    def test_history_and_length_pairs_are_distinct(self):
        cases = expand(fixture(0)[0])
        series = [
            Episode(c, [{"plan": None, "response": {}, "history": {}, "passed": True} for _ in c["turns"]])
            for c in cases
        ]
        self.assertEqual(len(setup_rows(series)), 8)
        self.assertEqual(len(list(action_contrasts(series))), 16)
        pairs = list(contrasts(series, 20))
        self.assertEqual(len(pairs), 40)
        self.assertEqual(sum(a.case["turns"][-1] != b.case["turns"][-1] for a, b in pairs), 24)
        self.assertEqual(len(list(contrasts(series, 40))), 40)
        series[20].case["turns"][7]["say"] = "another change"
        with self.assertRaises(ValueError):
            list(contrasts(series, 20))

    def test_new_price_and_selected_products_are_fixed_before_inference(self):
        for change in ("price", "text", "card"):
            rows, g, labels = fixture(0)
            turn = rows[4]["probe"]
            if change == "price":
                turn["filters"]["max_price"] = 58
            elif change == "text":
                turn["zh"][1] = turn["zh"][1].replace("73美元", "96美元")
            else:
                turn["select"] = [1]
            with self.subTest(change=change), self.assertRaises(ValueError):
                spec.check_group(rows, g, 0, labels)
