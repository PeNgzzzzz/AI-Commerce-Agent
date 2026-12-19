"""Protect explicit card operations, ordinal roles and budget scope during a switch."""

import unittest
from importlib.util import find_spec

from backend import ordinal, review
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request
from tests.test_review import logits


def proposal(location, goal="compare", *, address="absent", gap=8):
    return review.Evidence(
        logits(review.GOALS, goal),
        logits(review.STEPS, "none"),
        logits(review.LOCATIONS, location, gap),
        logits(review.ADDRESSES, address),
    )


def prior():
    return {
        "route": {"next": 4, "current": 0},
        "scope": {"pair": 3, "page": 2, "mentioned": 0},
        "goal": logits(review.GOALS, "unsure", 4),
        "target": {"first": 5, "last": 0},
    }


class LocationTests(unittest.TestCase):
    def test_changing_only_the_model_page_vote_changes_paging(self):
        for page in ("current", "next"):
            scores = prior()
            review.page(scores, proposal(page), compared=(2, 3), refs=[3, 1], margin=3)
            self.assertEqual(ordinal.winner(scores["route"])[0], page)
            self.assertEqual(ordinal.winner(scores["goal"])[0], "compare")
            self.assertEqual(ordinal.winner(scores["scope"])[0], "mentioned")
            self.assertEqual(scores["target"], prior()["target"])

    def test_clear_page_and_weak_goal_change_only_the_page(self):
        scores = prior()
        before = prior()
        vote = proposal("current")._replace(goals=logits(review.GOALS, "rating", 1))
        review.page(scores, vote, compared=(), refs=[1, 3], margin=3)
        self.assertEqual(ordinal.winner(scores.pop("route"))[0], "current")
        before.pop("route")
        self.assertEqual(scores, before)

    def test_no_guess_for_missing_pairs_or_unresolved_positions(self):
        for vote, pair, refs in (
            (proposal("pair"), (), []),
            (proposal("pair"), (1, 2), [3]),
            (proposal("next", gap=2.9), (), [1, 2]),
            (proposal("current"), (1, 2), [3]),
            (proposal("history"), (1, 2), [1, 2]),
            (None, (1, 2), []),
        ):
            scores = prior()
            review.page(scores, vote, compared=pair, refs=refs, margin=3)
            self.assertEqual(scores, prior())

    @unittest.skipUnless(find_spec("torch"), "requires the local model environment")
    def test_only_aligned_nouns_receive_scores_and_local_controls_disable_both_heads(self):
        from types import SimpleNamespace

        import torch

        from backend.context_policy import ContextReadout

        def action(tokens, lengths, locations):
            return torch.zeros((1, 3, 2))

        def noun(tokens, lengths, locations):
            return locations[:, :, :1].float()

        scorer = SimpleNamespace(spans={3: [action]}, nouns=[noun])
        order = ("belts", "wallets", "watches")
        text = "belts wallets watches"
        vocab = get_lexical_index().vocabulary
        offsets = [(i, i + 1) for i in range(len(text))]

        def scores(names):
            return ContextReadout.mention_scores(scorer, names, text, vocab, offsets, 0, None, None)

        local, nouns = scores(order)
        self.assertEqual(tuple(local.shape), (3, 2))
        self.assertEqual(nouns, {"first": 0, "middle": 6, "last": 14})
        self.assertEqual(scores(order[::-1]), (None, None))
        scorer.spans = {}
        self.assertEqual(scores(order), (None, None))

    def test_only_timing_changes_the_active_slot_in_a_three_category_request(self):
        from backend.context_policy import named_spans
        from eval.transition_examples import priorities

        vocab = get_lexical_index().vocabulary
        rows = list(priorities(12))
        self.assertEqual(len(rows), 12 * 3 * 2 * 2)
        for start in range(0, len(rows), 12):
            for j in range(4):
                contrasts = rows[start + j : start + 12 : 4]
                self.assertEqual(tuple(r.target for r in contrasts), review.TARGETS)
                self.assertEqual(len({(r.state, r.goal, r.location) for r in contrasts}), 1)
                self.assertEqual(len({r.message for r in contrasts}), 3)
                names = [tuple(key for _, _, key in named_spans(r.message, vocab)) for r in contrasts]
                self.assertEqual(len(set(names)), 1)
                self.assertEqual(len(set(names[0])), 3)

    def test_switch_evidence_is_independent_of_the_name_order(self):
        from backend.context_policy import category_pair

        def prior_intent():
            return {
                "action": {"recall": 2, "redirect": 3},
                "target": logits(review.TARGETS, "last", 2),
                "binding": {f"{r}_{a}": 0 for r in review.TARGETS for a in ("recall", "redirect")},
            }

        order = ("belts", "wallets", "watches")
        for action in ("recall", "redirect"):
            for role in review.TARGETS:
                intent = prior_intent()
                review.named(intent, proposal(action), logits(review.TARGETS, role), 3)
                operation, nouns = category_pair(intent, order, order)
                self.assertEqual((operation, ordinal.winner(nouns)[0]), (action, role))
                _, filtered = category_pair(intent, order, ("belts",))
                self.assertEqual(set(filtered), {"first"})
                self.assertEqual(filtered["first"], nouns["first"])
        for other in ("pair", "current", "history", "other"):
            intent = prior_intent()
            review.named(intent, proposal(other), logits(review.TARGETS, "first"), 3)
            self.assertEqual(intent, prior_intent())

    def test_three_names_have_a_balanced_target_independent_of_search_action(self):
        from collections import Counter

        from backend.context_policy import named_spans
        from eval.transition_examples import FOCUS, switches

        for slot, variants in enumerate(FOCUS[1:]):
            for pair in variants:
                for clause in pair:
                    self.assertEqual(
                        clause.index("{a}"), sorted(clause.index(k) for k in ("{a}", "{b}", "{c}"))[slot]
                    )
        counts = Counter()
        vocab = get_lexical_index().vocabulary
        for row in switches(24):
            self.assertEqual(len(named_spans(row.message, vocab)), 3 if row.target else 1)
            if row.target:
                counts[row.target, row.location] += 1
        self.assertEqual(set(counts), {(t, a) for t in review.TARGETS for a in ("recall", "redirect")})
        self.assertEqual(len(set(counts.values())), 1)

    def test_switch_needs_agreement_on_action_and_noun_to_override_uncertain_donor(self):
        import numpy as np

        from backend.context_policy import supports_binding

        scores = {"carry_filters": 6, "recall": 1}
        targets = logits(review.TARGETS, "middle")
        weak = np.zeros((3, 2))
        for action, role, gap, expected in (
            ("recall", "middle", 7, True),
            ("recall", "first", 7, False),
            ("redirect", "middle", 7, False),
            ("recall", "middle", 5.9, False),
        ):
            actual = supports_binding(
                scores,
                "recall",
                targets,
                weak,
                votes=proposal(action),
                nouns=logits(review.TARGETS, role, gap),
            )
            self.assertEqual(actual, expected)
        self.assertFalse(
            supports_binding(
                {**scores, "carry_filters": 12},
                "recall",
                targets,
                weak,
                votes=proposal("recall"),
                nouns=logits(review.TARGETS, "middle"),
            )
        )

    def test_conflicting_search_ordinal_stays_unresolved(self):
        # The number two is both a product and the search position.
        parent = {"history": logits(ordinal.HISTORY, "second")}
        for address in ("first", "last"):
            value = ordinal.Evidence(
                logits(ordinal.HISTORY, "second"),
                {},
                [(2, 1.0, 2.0, 0.0), (2, 1.0, 2.0, 0.0)],
                {},
            )
            result = review.ranked(parent, value, proposal("history", address=address), 3)
            self.assertEqual(
                [s > c for _, s, c, _ in result.roles],
                [address == "first", address == "last"],
            )
            self.assertEqual(value.roles, [(2, 1.0, 2.0, 0.0)] * 2)
            self.assertGreater(result.history["second"], value.history["second"])
        for roles in (
            [(1, 1.0, 2.0, 0.0), (2, 1.0, 2.0, 0.0)],
            [(2, 1.0, 2.0, 0.0), (2, 7.0, 2.0, 0.0)],
        ):
            value = ordinal.Evidence(logits(ordinal.HISTORY, "second"), {}, roles, {})
            result = review.ranked(parent, value, proposal("history", address="first"), 3)
            self.assertIs(result, value)

    def test_the_two_pages_share_the_same_request_for_the_same_cards(self):
        from eval.transition_examples import PAGES, pages

        sample = list(pages(16))
        self.assertEqual(len(sample), 16 * 5 * 2 * 2)
        for i in range(0, len(sample), 4):
            for j in (0, 1):
                a, b = sample[i + j], sample[i + j + 2]
                self.assertEqual((a.location, b.location), ("current", "next"))
                self.assertEqual((a.state, a.goal), (b.state, b.goal))
                self.assertTrue(
                    any(
                        a.message.startswith(x[j])
                        and b.message.startswith(y[j])
                        and a.message[len(x[j]) :] == b.message[len(y[j]) :]
                        for x, y in PAGES
                    )
                )


class FilterClauseTests(unittest.TestCase):
    def test_step_order_does_not_add_a_product_reference(self):
        for text, refs in (
            ("Turn the page first, then compare items #3 and #1.", [3, 1]),
            ("Go to the next page first and open item #2.", [2]),
            ("On this page compare the first with the third.", [1, 3]),
            ("Show me the first, then compare #3 and #1.", [1, 3, 1]),
        ):
            with self.subTest(text=text):
                req = Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)
                self.assertEqual(req.refs, refs)

    def test_subject_of_a_negation_and_explicit_new_budget(self):
        for message, stock in (
            (
                "From available stock, show backpacks. $43.25 is the most we can pay.",
                True,
            ),
            ("Let me see backpacks. I'm prepared to spend as much as $43.25.", False),
            ("Show backpacks, no filters except price up to $43.25.", False),
            ("看看双肩包，之前的条件全不用了，最高43.25美元。", False),
            ("这次双肩包的预算我们定为43.25美元，缺货的都不考虑。", True),
            ("双肩包预算可以调整到43.25美元。", False),
            ("看看双肩包，不要原来的设置，只设43.25美元的预算。", False),
        ):
            with self.subTest(message=message):
                req = Request.parse(message, get_lexical_index().vocabulary, 3, interpret=False)
                self.assertFalse(req.invalid_budget)
                self.assertEqual(req.changes.max_price, 43.25)
                self.assertTrue(req.changes.max_inclusive)
                self.assertIsNone(req.changes.min_price)
                self.assertEqual(req.changes.in_stock, stock)
                self.assertFalse(req.refs)

    def test_do_not_turn_a_denied_stock_filter_into_a_requirement(self):
        for text in (
            "不是没货的都不要，想看看双肩包。",
            "别误会，我没说缺货的就不要。",
            "I don't want anything from available stock.",
            "I never asked for backpacks from the available stock.",
        ):
            with self.subTest(message=text):
                req = Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)
                self.assertFalse(req.changes.in_stock)

    def test_rejecting_a_ceiling_is_not_permission_to_use_it(self):
        for text in (
            "We aren't willing to spend as much as $43.",
            "I never said $43 is the most I can pay.",
            "I'm willing to spend as much as $43 plus tax.",
            "预算不可以上调至43美元。",
            "预算我们定为43美元左右。",
            "没货的不要，预算不能定为43美元。",
        ):
            with self.subTest(text=text):
                req = Request.parse(text, get_lexical_index().vocabulary, 3, interpret=False)
                self.assertTrue(req.invalid_budget)
