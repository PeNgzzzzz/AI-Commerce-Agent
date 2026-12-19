"""Model cues may disambiguate two references but never supply a missing item or amount."""

import unittest
from copy import deepcopy

from backend import ordinal
from backend.constraints import CatalogVocabulary
from backend.context_policy import named_spans, role_names
from backend.embeddings import load_catalog
from backend.ordinal import (
    GOALS,
    HISTORY,
    OPERATIONS,
    SOURCES,
    Evidence,
    bind_ordinal,
    combine,
)
from backend.qwen_policy import transfer_source
from backend.shopping_language import Request, positions


def scores(names, choice, lead=8.0):
    return {name: lead if name == choice else 0.0 for name in names}


def prediction(*roles, rank="second", goal="details", source="other"):
    return Evidence(scores(HISTORY, rank), scores(OPERATIONS, goal), list(roles), scores(SOURCES, source))


def intent(rank="unknown"):
    return {
        "history": scores(HISTORY, rank, 2.0),
        "reference": {"search": 5.0, "page": 0.0},
        "operation": scores(GOALS, "list", 2.0),
    }


class OrdinalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vocab = CatalogVocabulary(load_catalog())

    def parse(self, text):
        return Request.parse(text, self.vocab, 3, interpret=False)

    def test_same_digits_can_assign_the_search_to_either_clause(self):
        for i in range(2):
            roles = [(2, 0, 9, 0)] * 2
            roles[i] = (2, 8, 0, 0)
            signals = intent()
            self.assertEqual(combine(signals, prediction(*roles), "recall", 3), i + 1)
            self.assertEqual(max(signals["history"], key=signals["history"].get), "second")
            self.assertGreater(signals["operation"]["details"], signals["operation"]["list"])
        raw = "Pull up the second one. After that, open the second item."
        request = self.parse(raw)
        self.assertEqual(positions(bind_ordinal(request, "second", 1, self.vocab).text, 3), [2])
        self.assertTrue(bind_ordinal(request, "second", 2, self.vocab).missing_topic)

    def test_numbers_do_not_force_a_change_of_context(self):
        signals = intent("page")
        before = deepcopy(signals)
        explicit = (2, 10, 0, 0)
        self.assertEqual(combine(signals, prediction(explicit), "literal", 3), 0)
        self.assertEqual(before, signals)
        for vote in (prediction(explicit, explicit), prediction((5, 12, 0, 1)), prediction((3, 9, 1, 0))):
            self.assertIsNone(combine(intent(), vote, "recall", 3))
        self.assertEqual(combine(intent(), prediction((2, 5, 4, 0)), "recall", 3), 0)
        self.assertEqual(combine(intent(), None, "recall", 3), 0)

    def test_oracle_annotations_preserve_all_product_numbers(self):
        from eval.ordinal_examples import examples

        checked = set()
        for row in examples(size=30):
            if row.rank not in ordinal.RANKS[:4] or ordinal.ROLES.index("search") not in row.roles:
                continue
            index = row.roles.index(ordinal.ROLES.index("search")) + 1
            cards = [
                number
                for (_, _, number), role in zip(ordinal.mentions(row.message), row.roles, strict=True)
                if ordinal.ROLES[role] == "card"
            ]
            request = self.parse(row.message)
            bound = bind_ordinal(request, row.rank, index, self.vocab)
            self.assertFalse(bound.missing_topic, row.message)
            self.assertEqual(positions(bound.text, 3), cards, row.message)
            self.assertEqual(request.changes, bound.changes)
            checked.add((row.rank, row.goal))
        self.assertEqual(len(checked), len(ordinal.RANKS[:4]) * len(GOALS))

    def test_card_references_keep_their_order_and_out_of_range_values(self):
        for ask, rank, n, expected in (
            (
                "Get the second one back from the searches I closed, then compare #3 and #1.",
                "second",
                1,
                [3, 1],
            ),
            ("请按日期倒排我存的查询，调出第二条。然后对比第3件和第1件。", "second", 1, [3, 1]),
            ("Show the details of #4 after retrieving the third one from history.", "third", 2, [4]),
            ("Return to the first one and compare #2 with #2.", "previous", 1, [2, 2]),
        ):
            with self.subTest(ask=ask):
                request = self.parse(ask)
                after = bind_ordinal(request, rank, n, self.vocab)
                self.assertFalse(after.missing_topic)
                self.assertEqual(after.changes, request.changes)
                self.assertEqual(positions(after.text, 3), expected)

    def test_temporal_modifiers_are_not_extra_products(self):
        for text, cards in (
            ("Keep my last revision and compare #1 with the last item.", [1, 3]),
            ("As we last edited it, show the second product.", [2]),
            ("Use the filters I last left in place. Open #1.", [1]),
            ("Return to the last one I closed. Choose #3 or #1.", [3, 1]),
            ("Compare the last one I saw and the first one.", [3, 1]),
            ("Compare the last with the first.", [3, 1]),
        ):
            with self.subTest(text=text):
                self.assertEqual(positions(self.parse(text).text, 3), cards)

    def test_named_source_cannot_transfer_an_implicit_price_as_a_literal(self):
        vote = prediction(source="literal")
        for message, outcome in (
            ("List socks in stock, my price ceiling is $49.", "literal"),
            ("Give me socks with that same budget and stock setting.", "carry_budget_stock"),
            ("Socks for at most $49.", "carry_budget_stock"),
            ("Socks in stock. Keep the same budget up to $49.", "carry_budget_stock"),
            ("袜子只要现货，沿用之前的预算最多49美元。", "carry_budget_stock"),
            ("Socks in stock under 49 euros.", "carry_budget_stock"),
        ):
            result = {"treatment": {"carry_budget_stock": 7.0}, "source": {"current": 0, "saved": 0}}
            with self.subTest(message=message):
                after = ordinal.refine_transfer(result, "carry_budget_stock", vote, self.parse(message), 3)
                self.assertEqual(after, outcome)
                self.assertEqual(result["treatment"], {outcome: 7.0})

    def test_score_changes_owner_but_cannot_invent_the_winning_price(self):
        for source, want in (("current", ""), ("saved", "saved"), ("other", "unknown")):
            evidence = prediction(source=source, goal="sequence")
            model = {"source": {"current": 0.0, "saved": 0.0}, "treatment": {"carry_budget": 1}}
            before = deepcopy(model["treatment"])
            ordinal.refine_transfer(
                model, "carry_budget", evidence, self.parse("Find ties with that limit."), 3
            )
            self.assertEqual(transfer_source(model, "carry_budget", ""), want)
            self.assertEqual(model["treatment"], before)
            self.assertNotIn("goal", model)

    def test_literal_amount_blocks_borrowing_and_inferred_clearance(self):
        for message, allow in (
            ("Look for wallets with that same price limit.", True),
            ("Look for wallets with a price limit of $51.", False),
            ("Show wallets up to 51 euros.", False),
            ("New wallets, any price.", False),
            ("Find wallets.", False),
        ):
            req = self.parse(message)
            model = {"treatment": {"literal": 2.0}, "goal": {"list": 9, "details": 1}}
            with self.subTest(message=message):
                ordinal.refine_literal(model, prediction(source="saved"), req, 3)
                self.assertEqual("carry_budget" in model["treatment"], allow)
                self.assertEqual("source" in model, allow)
                self.assertEqual(model["treatment"]["literal"], 2.0)

    def test_only_agreeing_action_heads_can_boost_a_target_independent_vote(self):
        for source, decision in (("recall", "no"), ("redirect", "yes")):
            vote = prediction(source=source)
            for independent in ("yes", "no"):
                model = {
                    "independent": scores(("yes", "no"), independent),
                    "action": {"recall": 0, "redirect": 0},
                    "target": {"last": 2, "middle": 5, "first": 1},
                }
                before = deepcopy(model)
                ordinal.adjust_action(model, vote, 3)
                self.assertEqual(model["action"][source] > 0, independent == decision)
                self.assertEqual(model["target"], before["target"])
                if independent != decision:
                    self.assertEqual(model, before)

    def test_a_budget_can_support_a_list_without_forcing_a_price_choice(self):
        for text, goal, source, reinforce in (
            ("Find watches with a budget of $47.", "list", "literal", True),
            ("Find watches with a budget of $47.", "price", "literal", False),
            ("Find watches with a budget of $47.", "list", "saved", False),
            ("Find watches using my earlier budget.", "list", "literal", False),
            ("Find watches with a budget of 47 euros.", "list", "literal", False),
        ):
            cues = intent()
            prior = deepcopy(cues)
            result = {"goal": scores(GOALS, "list")}
            vote = prediction(source=source, goal=goal)
            ordinal.reinforce_operation(result, cues, vote, self.parse(text), 3)
            if reinforce:
                prior["operation"]["list"] += 8
            self.assertEqual(cues, prior)

    def test_uncertain_source_can_corroborate_but_cannot_force_a_new_search(self):
        for action, independent, other in (("recall", "no", "redirect"), ("redirect", "yes", "recall")):
            for support, gap, transfer, boost in (
                (1, 6, 2, 12),
                (1, 5, 2, 0),
                (0, 9, 2, 0),
                (-1, 9, 2, 0),
                (1, 9, 5, 0),
            ):
                vote = prediction(source="saved")
                vote.sources.update({"saved": transfer, action: support, other: 0})
                model = {
                    "independent": scores(("yes", "no"), independent, gap),
                    "action": {"recall": 0, "redirect": 0},
                }
                ordinal.adjust_action(model, vote, 3)
                self.assertEqual(model["action"], {action: boost, other: 0})

    def test_ambiguous_reset_can_decline_the_target_without_losing_an_explicit_name(self):
        req = self.parse("The list mentioned shirts, socks and wallets.")
        model = {"independent": {"yes": 2.0, "no": 1.0}}
        local = [(0, 1), (2, -1), (8, 7)]
        vote = prediction(source="recall")
        self.assertFalse(ordinal.uncertain_reset(model, vote, local, 3))
        vote.sources["redirect"] = 8.5
        self.assertTrue(ordinal.uncertain_reset(model, vote, local, 3))
        self.assertEqual(req.target_role(self.vocab, "redirect", {}), "")
        self.assertEqual(req.topic_roles(self.vocab, "", "redirect"), ("", ""))
        self.assertEqual(req.target_role(self.vocab, "redirect", {"middle": 7}), "middle")
        self.assertFalse(ordinal.uncertain_reset(model, None, local, 3))
        self.assertFalse(ordinal.uncertain_reset(model, vote, [(0, 1), (2, -1), (8, 12)], 3))
        model["independent"]["yes"] = 9
        self.assertFalse(ordinal.uncertain_reset(model, vote, local, 3))

    def test_marker_agreement_can_distinguish_a_return_from_inspecting_the_page(self):
        signals = intent("second")
        signals["reference"]["page"] = 7
        self.assertEqual(combine(signals, prediction((2, 9, 0, 0)), "recall", 3), 1)
        self.assertGreater(signals["reference"]["search"], signals["reference"]["page"])
        signals = intent("page")
        self.assertEqual(combine(signals, prediction((2, 0, 9, 0), rank="page"), "recall", 3), 0)
        self.assertEqual(signals["reference"], intent("page")["reference"])

    def test_price_phrases_and_product_names_share_the_same_offsets(self):
        for text, names in (
            ("Socks please, with the same spending cap.", ["socks"]),
            ("I'd like wallets at the top price we discussed.", ["wallets"]),
            ("Show me a cap using the price cap on this page.", ["caps"]),
            ("For caps, use the cap on spending from this page.", ["caps"]),
            ("I need a baseball cap and a top.", ["caps", "tops"]),
        ):
            with self.subTest(text=text):
                spans = named_spans(text, self.vocab)
                self.assertEqual([item[-1] for item in spans], names)
                self.assertEqual(list(role_names(self.parse(text), self.vocab, "carry_budget")[0]), names)
        raw = "I want a cap with that price cap."
        a, b, _ = named_spans(raw, self.vocab)[0]
        self.assertEqual(a, raw.index("cap"))
        self.assertEqual(raw[a:b], "cap")


if __name__ == "__main__":
    unittest.main()
