"""Isolate model contributions on page choices and cross-category follow-ups."""

import itertools
import unittest
from copy import deepcopy

from backend import review
from backend.prices import price_bounds
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request


def logits(names, key, margin=8.0):
    return {name: margin if name == key else 0.0 for name in names}


def choice(steps):
    return {
        "goal": logits(review.GOALS, "price", margin=4),
        "comparison": logits(("yes", "no"), "yes" if steps in {"compare", "both"} else "no", 2),
        "description": logits(("yes", "no"), "yes" if steps in {"details", "both"} else "no", 2),
        "scope": {"pair": 2},
        "source": {"saved": 4},
        "route": {"current": 6},
    }


class ProgramContrastTests(unittest.TestCase):
    def test_budget_source_contrasts_have_one_category_and_balanced_ownership(self):
        from collections import Counter

        from backend.context_policy import named_spans
        from eval.source_examples import contrasts, dataset

        vocab = get_lexical_index().vocabulary
        examples = list(contrasts())
        self.assertTrue(examples)
        for i in range(0, len(examples), 4):
            for language in (0, 1):
                current, saved = examples[i + language : i + 4 : 2]
                self.assertEqual((current.source, saved.source), ("current", "saved"))
                self.assertEqual((current.goal, current.state), (saved.goal, saved.state))
                self.assertNotEqual(current.message, saved.message)
                nouns = [[m[2] for m in named_spans(t.message, vocab)] for t in (current, saved)]
                self.assertEqual(len(nouns[0]), 1)
                self.assertEqual(nouns[0], nouns[1])
        _, labels = dataset()
        counts = Counter(truth[0] for _, truth in labels.values())
        self.assertEqual(counts[0], counts[1])
        self.assertGreater(counts[2], 0)

    def test_source_readout_cannot_change_an_action_or_invent_a_transfer(self):
        from types import SimpleNamespace

        from backend.qwen_policy import transfer_source

        def vote(current, saved, other=0.0):
            return SimpleNamespace(tolist=lambda: [current, saved, other])

        other_fields = choice("both")
        other_fields.pop("source")
        review.refine_origin(other_fields, vote(32, 0), 3)
        self.assertNotIn("source", other_fields)
        for scores, expected in ((vote(30, 0), ""), (vote(0, 30), "saved")):
            actions = {**deepcopy(other_fields), "source": {"current": 0.0, "saved": 0.0}}
            review.refine_origin(actions, scores, 3)
            self.assertEqual(transfer_source(actions, "carry_budget", ""), expected)
            self.assertEqual({k: v for k, v in actions.items() if k != "source"}, other_fields)
        for scores in (None, vote(1, 2), vote(0, 5), vote(1, 8, 15)):
            actions = {"source": {"current": 4.0, "saved": 3.0}}
            review.refine_origin(actions, scores, 3)
            self.assertEqual(actions["source"], {"current": 4.0, "saved": 3.0})
            self.assertEqual(transfer_source(actions, "carry_budget", ""), "unknown")
        tied = {"source": {"saved": 10 * review.ORIGIN_WEIGHT, "current": 0.0}}
        review.refine_origin(tied, vote(10, 0), 3)
        self.assertEqual(transfer_source(tied, "carry_budget", ""), "unknown")

    def test_requesting_a_comparison_does_not_alter_the_choice_clause(self):
        from eval.review_examples import step_pairs

        rows = list(step_pairs(size=24))
        self.assertEqual(len(rows), 24 * 8)
        for start in range(0, len(rows), 8):
            for lang in (0, 1):
                block = rows[start + lang : start + 8 : 2]
                self.assertEqual({row.state for row in block}, {"pair"})
                self.assertEqual(len({row.goal for row in block}), 1)
                versions = {r.review: r.message for r in block}
                plain = versions["none"]
                self.assertTrue(versions["details"].startswith(plain))
                suffix = versions["details"][len(plain) :]
                self.assertTrue(suffix)
                self.assertEqual(versions["both"], versions["compare"] + suffix)
                self.assertEqual(len(set(versions.values())), 4)
                # Only an insertion is allowed. In particular, replacing the
                # names with a pronoun would leak the label.
                extended = versions["compare"]
                added = len(extended) - len(plain)
                self.assertGreater(added, 0)
                self.assertTrue(
                    any(plain == extended[:i] + extended[i + added :] for i in range(len(plain) + 1))
                )


class ReviewTests(unittest.TestCase):
    def test_only_the_two_requested_steps_change_on_an_existing_pair(self):
        for original, requested in itertools.product(review.STEPS, repeat=2):
            with self.subTest(original=original, requested=requested):
                scores = choice(original)
                vote = logits(review.GOALS, "price"), logits(review.STEPS, requested)
                review.refine(scores, vote, on_pair=True, margin=3)
                for field, expected in choice(requested).items():
                    self.assertEqual(
                        max(scores[field], key=scores[field].get), max(expected, key=expected.get)
                    )
                    if field not in ("comparison", "description"):
                        self.assertEqual(scores[field], expected)

    def test_missing_ambiguous_and_conflicting_evidence_keeps_the_plan(self):
        steps = logits(review.STEPS, "both")
        for vote in (
            None,
            (logits(review.GOALS, "rating"), steps),
            (logits(review.GOALS, "compare"), steps),
            (logits(review.GOALS, "price", 2.9), steps),
            (logits(review.GOALS, "price"), logits(review.STEPS, "both", 2.9)),
        ):
            scores = choice("none")
            review.refine(scores, vote, on_pair=True, margin=3)
            self.assertEqual(scores, choice("none"))

    def test_a_reference_to_the_previous_pair_requires_stronger_step_evidence(self):
        for lead, expected in ((5.9, "yes"), (6, "no")):
            scores = choice("compare")
            scores["comparison"] = logits(("yes", "no"), "yes", 8)
            vote = logits(review.GOALS, "price"), logits(review.STEPS, "none", lead)
            review.refine(scores, vote, on_pair=True, margin=3)
            self.assertEqual(max(scores["comparison"], key=scores["comparison"].get), expected)

    def test_listing_action_must_overcome_the_existing_choice_vote(self):
        for lead, expected in ((3.5, "price"), (6, "compare")):
            scores = choice("details")
            scores["route"] = {"new": 5}
            scores["goal"] = logits(review.GOALS, "price", margin=6)
            before = deepcopy(scores)
            vote = logits(review.GOALS, "compare", lead), logits(review.STEPS, "none")
            review.refine(scores, vote, on_pair=False, margin=3)
            self.assertEqual(max(scores["goal"], key=scores["goal"].get), expected)
            self.assertEqual({**scores, "goal": before["goal"]}, before)


class PriceScopeTests(unittest.TestCase):
    def test_negating_an_inclusive_bound_leaves_a_strict_complement(self):
        for operator, key in (("低于", "max"), ("大于", "min")):
            for joiner, unit, negative in itertools.product(("或", "或者"), ("美元", "美金"), ("", "排除")):
                text = f"{negative}{operator}{joiner}等于14.75{unit}的选项。"
                with self.subTest(text=text):
                    field = ({"min": "max", "max": "min"}[key]) if negative else key
                    self.assertEqual(
                        price_bounds(text), {field + "_price": 14.75, field + "_inclusive": not negative}
                    )

    def test_scoped_affirmative_and_negative_amounts(self):
        vocabulary = get_lexical_index().vocabulary
        valid = (
            "能不能把价格上限改成14.75美元？",
            "能不能给我挑单价不超过14.75美金的？",
            "最高我们愿意付到14.75美金。",
            "14.75美元封顶，以前的筛选条件都不用。",
            "这件我想挑14.75美元或者更便宜的。",
            "Omit the old settings but apply a price limit of $14.75.",
            "I put aside 14.75 dollars for socks.",
            "My top price is $14.75.",
            "Can you make the budget on this page 14.75 dollars?",
            "Let's only go as high as $14.75.",
        )
        invalid = (
            "能不能不要用14.75美元这个价格上限？",
            "不能把预算改到14.75美金。",
            "运费低于或等于14.75美元。",
            "能不能把预算改到14.75美元左右？",
            "Could you ignore the previous settings but apply no limit of $14.75?",
            "Don't leave out the old filters and add a $14.75 cap.",
            "I have set aside $14.75 for shipping.",
            "This may go as high as $14.75.",
            "I'd rather not go as high as $14.75.",
        )
        for text in valid + invalid:
            with self.subTest(text=text):
                req = Request.parse(text, vocabulary, 3, interpret=False)
                self.assertEqual(req.invalid_budget, text in invalid)
                if text in valid:
                    self.assertEqual(req.changes.max_price, 14.75)
                    self.assertTrue(req.changes.max_inclusive)
                    self.assertIsNone(req.changes.min_price)
