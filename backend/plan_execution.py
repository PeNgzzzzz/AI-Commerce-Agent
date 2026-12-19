"""Bind model-selected scopes to the live slate and validate permissions before execution."""

from __future__ import annotations

import re
from dataclasses import replace

from . import grounding, stock_intent
from .constraints import (
    TOPIC_GROUPS,
    CatalogVocabulary,
    Constraints,
    _article_names,
    topic_key,
)
from .decisions import Choice
from .dialogue import Continuation, Conversation, merge_filters, without
from .planning import REFERENCE_TOOLS, SEARCH_TOOLS, Action, ask
from .policy import (
    GROUP_SCOPES,
    SINGLE,
    SINGLE_SCOPES,
    TOPIC_OPERATIONS,
    Plan,
    saved_index,
)
from .prices import (
    PRICE_REFERENCE,
    price_subject,
    supports_operator,
    unresolved_exclusion,
    unsupported_amount,
)
from .shopping_language import (
    Alternative,
    Request,
    filter_reply,
    has_description,
    positions,
    vetoed_selection,
)


def different_topic(state: Conversation, req: Request) -> bool:
    """Only an explicit, disjoint product type is evidence of a topic change."""
    active = state.search.retrieval_filters().subcategories if state.search else frozenset()
    if not active:
        active = frozenset(p["subcategory"] for p in state.visible if p.get("subcategory"))
    requested = req.compatible_types(active)
    return bool(requested and requested.isdisjoint(active))


def bound_price(req: Request) -> bool:
    """Only an actual, validated source can satisfy an unresolved amount."""
    source = req.source_filters
    return (
        not req.missing_topic
        and not req.invalid_budget
        and "budget" in req.carry
        and source is not None
        and (source.min_price is not None or source.max_price is not None)
    )


def needs_budget(state: Conversation, req: Request, action: Action) -> bool:
    """An unresolved price must not turn into a search with no bound on the next turn."""
    if not (state.budget_pending or state.pending == "budget") or action.name in {
        "start_over",
        "read_only",
        "help",
    }:
        return False
    if req.invalid_budget:
        return True
    changes = req.changes
    if changes.min_price is not None or changes.max_price is not None:
        return False
    if "budget" in req.clear and filter_reply(req.raw, req.clear) not in {"decline", "uncertain"}:
        return False
    # The previous cards may still be inspected, but choosing one would
    # both endorse a possibly over-budget item and record a new priority
    # on a list whose updated price is unknown.
    if state.budget_pending and action.name == "choose_product":
        return True
    # bind_topic already vetoed missing and unconfirmed donors. A known
    # price on a different search is valid even if the active search has
    # no usable price. Neither bound is copied back to the active topic.
    if action.name == "search_products" and bound_price(req) and different_topic(state, req):
        return False
    if state.filters.min_price is not None or state.filters.max_price is not None:
        # Keep an existing card inspectable after an unsuccessful edit.
        # A new page on the same topic would use the superseded price.
        if not state.budget_pending or action.name not in SEARCH_TOOLS:
            return False
        return action.name != "search_products" or not (req.resets_session or different_topic(state, req))
    return not (
        action.name == "search_products"
        and state.topic_filters.subcategories
        and different_topic(state, req)
        and not req.carry
    )


def bind_amount(plan: Plan, req: Request) -> Request:
    return bind_literal(plan.bound, req)


def bind_literal(operator: str, req: Request) -> Request:
    """Only bind a predicted operator to a single explicit, supported monetary literal."""
    types = req.changes.subcategories
    if (
        not req.invalid_budget
        or operator == "none"
        or unsupported_amount(req.raw, req.text)
        or not supports_operator(req.raw, operator, _article_names(tuple(types)) if len(types) == 1 else ())
    ):
        return req
    values = re.findall(r"\d+(?:\.\d+)?", req.raw)
    if len(values) != 1 or not re.fullmatch(r"\d{1,8}(?:\.\d{1,2})?", values[0]):
        return req
    if not re.search(r"\$\s*\d|\d\s*(?:美元|美金)", req.raw):
        return req
    if re.fullmatch(r"\s*\$?\s*\d+(?:\.\d+)?\s*(?:美元|美金)?\s*", req.raw):
        return req
    if re.search(
        r"\b(?:roughly|around|approximately|about)\s*\$|(?:大约|大概|约)\s*\d|\d(?:美元|美金)?左右",
        req.raw,
        re.IGNORECASE,
    ):
        return req
    side = "max" if operator in {"le", "lt"} else "min"
    changes = replace(
        req.changes, **{f"{side}_price": float(values[0]), f"{side}_inclusive": operator.endswith("e")}
    )
    return replace(req, changes=changes, invalid_budget=False)


FILTER_SLOTS = {"budget", "color", "brand", "stock"}


def bind_topic(plan: Plan, req: Request, state: Conversation, vocabulary: CatalogVocabulary) -> Request:
    """Bind the predicted roles to known searches. Never use an unrelated fallback donor."""
    target, donor = req.topic_roles(vocabulary, plan.target, plan.treatment)
    missing = replace(req, missing_topic=True)
    if plan.source == "unknown" or (plan.target and not target):
        return missing
    saved = {t.article: t for t in state.topics}
    origin = None
    carry = set()
    if plan.treatment == "recall":
        if not req.changes.subcategories and not req.changes.excluded_subcategories:
            index = saved_index(plan.saved_rank, len(state.topics))
            if index is None:
                return missing
            if plan.history_ordinal:
                from .ordinal import bind_ordinal

                req = bind_ordinal(req, plan.saved_rank, plan.history_ordinal, vocabulary)
                if req.missing_topic:
                    return missing
            target = state.topics[index].article
        elif plan.saved_rank:
            # An ordinal address cannot override a name or an exclusion.
            return missing
        origin = saved.get(target)
        if origin is None:
            return missing
        carry = FILTER_SLOTS - req.clear
    elif plan.treatment.startswith("carry_"):
        # A saved, exact family name is more specific evidence than membership
        # of the current product type in that family.
        if plan.source in {"saved", "target"}:
            # The requested slots belong to the target's own older search.
            # Missing or evicted data cannot be replaced by the current page.
            origin = saved.get(target)
            if origin is None:
                return missing
        elif donor in saved:
            origin = saved[donor]
        elif not state.search or (
            donor and not req.names_active_topic(donor, state.topic_filters.subcategories)
        ):
            return missing
        slots = plan.treatment.removeprefix("carry_")
        carry = (FILTER_SLOTS if slots == "filters" else set(slots.split("_"))) - req.clear
        if not carry:
            # A proposal whose entire transfer was explicitly ruled out
            # cannot authorize starting an unrestricted search.
            return missing
    if plan.availability == "release" and grounding.prior_release(req):
        # "That included sold-out items" describes the earlier list.
        # Only the matching record can establish that this really happened.
        if not origin or origin.article != target or not origin.stock_released or "stock" in req.clear:
            return missing
        req = replace(req, changes=replace(req.changes, in_stock=False))
        carry.add("stock")
    # A released inventory filter is a known setting only on its own
    # list. Never infer permission to release another list's filter from it.
    saved_release = bool(origin and origin.article == target and origin.stock_released and "stock" in carry)
    source = origin.filters if origin else state.filters
    unresolved = origin.budget_pending if origin else state.budget_pending
    # A question about an attempted price change was never answered. Preserve
    # the topic's position and other fields but ask again before borrowing a cap.
    if unresolved and "budget" in carry:
        source = without(source, "budget")
        if req.changes.min_price is None and req.changes.max_price is None:
            req = replace(req, invalid_budget=True)
    if plan.treatment.startswith("carry_") and plan.treatment != "carry_filters":
        # Only a named constraint that exists can be borrowed. An
        # absent saved budget must not silently become an unlimited one.
        # Explicit new values can also fill slots named together with a
        # transfer. The executor applies those values after the copy.
        available = merge_filters(source, req.changes, req.clear)
        supplied = {
            "budget": unresolved or available.min_price is not None or available.max_price is not None,
            "color": bool(available.colors or available.excluded_colors),
            "brand": bool(available.brands or available.excluded_brands),
            "stock": available.in_stock or (saved_release and "budget" in carry),
        }
        if not all(supplied[s] for s in carry):
            return missing
    if not target or not (types := req.topic_types(target)):
        return missing
    if plan.treatment != "recall" and req.carry - req.clear - carry:
        return missing
    # Do not send the donor noun to lexical or semantic retrieval. Only
    # the selected slots, plus explicit edits, survive into the new search.
    topic = target.replace("_", " ")
    changes = replace(req.changes, subcategories=types)
    if plan.treatment in {"recall", "redirect"} and changes.excluded_subcategories:
        # Once the model has selected a single explicit category, a rejected
        # alternative outside that category is already impossible. Do not
        # retain it as a filter on the newly selected search. Keep exclusions
        # inside a broader family (e.g. bags except backpacks).
        family = TOPIC_GROUPS.get(target, types)
        changes = replace(changes, excluded_subcategories=changes.excluded_subcategories & family)
    return replace(
        req,
        changes=changes,
        query=topic,
        topic=topic,
        source_filters=source if carry else None,
        source_stock_released=saved_release,
        carry=carry,
    )


def bind_filters(plan: Plan, req: Request, state: Conversation, vocabulary: CatalogVocabulary) -> Request:
    """The model supplies slot semantics, never a new value, price or permission."""
    req = bind_amount(plan, req)
    if plan.treatment == "target_clause":
        named = grounding.target_clause(req, vocabulary)
        if named is None:
            return replace(req, missing_topic=True)
        req = named
    req = stock_intent.bind(plan, req)
    if plan.route != "new":
        req = req.on_page(state.filters)
    changes = req.changes
    # Never apply a negation twice. A rejected brand or product type does
    # not authorize the policy to invert a positive color as well.
    assigned = changes.excluded_colors or changes.excluded_brands or changes.excluded_subcategories
    priced = changes.min_price is not None or changes.max_price is not None
    if priced and not assigned and unresolved_exclusion(price_subject(req.raw, vocabulary.article_pattern)):
        return replace(req, invalid_budget=True)
    if (
        state.unresolved_price_for
        and plan.route == "new"
        and plan.treatment == "literal"
        and not req.resets_session
        and not changes.subcategories
        and not changes.excluded_subcategories
        and not plan.article
        and (priced or req.invalid_budget)
    ):
        # A number alone cannot identify the target of a failed return.
        # Retain the address until the shopper supplies the missing noun.
        return replace(req, missing_topic=True)
    if (
        state.pending == "topic"
        and plan.goal != "help"
        and plan.route != "new"
        and (
            not changes.subcategories
            or req.compatible_types(state.topic_filters.subcategories) != state.topic_filters.subcategories
        )
    ):
        # A failed return leaves the previous page visible. Its positions
        # and prices cannot be attributed to the unresolved conversation.
        # A named reference to that active page can disambiguate it.
        return replace(req, missing_topic=True)
    if plan.treatment in TOPIC_OPERATIONS:
        req = bind_topic(plan, req, state, vocabulary)
    address = topic_key(req.changes.subcategories) if req.changes.subcategories else plan.article
    # A failed binding never made a page. An unpriced retry cannot lift
    # its requested limit, even when the proposed route is a fresh search.
    if (
        plan.route == "new"
        and (
            (state.unresolved_price_for and address == state.unresolved_price_for)
            or address in state.deferred_prices
            or (
                plan.treatment == "literal"
                and any(
                    t.budget_pending and t.filters.subcategories == req.changes.subcategories
                    for t in state.topics
                )
            )
        )
        and not priced
        and not req.resets_session
        and "budget" not in req.clear
        and not req.invalid_budget
        and not bound_price(req)
    ):
        return replace(req, missing_topic=True)
    if plan.treatment in TOPIC_OPERATIONS:
        return req
    # A new price can replace the old one without losing decisions on this exact category.
    if plan.treatment == "criteria_only" and (
        not priced
        or req.resets_session
        or req.carry
        or not any(t.filters.subcategories == changes.subcategories for t in state.topics)
    ):
        return replace(req, missing_topic=True)
    if (
        plan.route == "new"
        and state.pending == "topic"
        and plan.treatment == "literal"
        and req.refs
        and "budget" not in req.clear
        and not req.text.startswith("new search")
        and not priced
        and any(
            topic.filters.subcategories == changes.subcategories
            and (
                topic.budget_pending
                or topic.filters.min_price is not None
                or topic.filters.max_price is not None
            )
            for topic in state.topics
        )
    ):
        # We just failed to identify the requested search. A card
        # reference alone cannot authorize dropping that category's
        # saved price limit. Leave the active page and old filters intact.
        return replace(req, missing_topic=True)
    if plan.route == "new" and req.carry:
        # Literal evidence may veto a proposed reset, never authorize a
        # transfer the model did not request (including backup searches).
        return replace(req, missing_topic=True)
    if plan.treatment == "description" and plan.article in vocabulary.articles.values():
        # A mentioned item may be context for the target. Never discard an exclusion,
        # override a bare type name, or replace the type of an existing filtered search.
        context = vocabulary.article_pattern.sub(" ", req.topic)
        if (
            plan.route == "new"
            and not state.search
            and plan.article not in changes.excluded_subcategories
            and plan.article not in changes.subcategories
            and (has_description(req.raw) or len(context.split()) >= 2)
        ):
            return replace(req, changes=replace(changes, subcategories=frozenset()))
    if plan.treatment == "backup":
        # An unordered disjunction does not authorize dropping either value.
        if re.search(r"\bor\b|或", req.raw, re.IGNORECASE) and not re.search(
            r"\b(?:if|first|otherwise|else|failing|instead|prefer|backup|fallback)\b|先|优先|没有|找不到|备选|否则",
            req.raw,
            re.IGNORECASE,
        ):
            return req
        for slot, pattern in (("colors", vocabulary.color_pattern), ("brands", vocabulary.brand_pattern)):
            allowed = getattr(changes, slot) - getattr(changes, "excluded_" + slot)
            ordered = list(dict.fromkeys(m[0] for m in pattern.finditer(req.text) if m[0] in allowed))
            if len(ordered) == 2 and len(getattr(changes, slot)) == 2:
                preferred, backup = ordered
                return replace(
                    req,
                    changes=replace(changes, **{slot: frozenset({preferred})}),
                    alternative=Alternative(slot, preferred, backup),
                )
    if (
        plan.treatment == "add_color"
        and plan.route == "edit"
        and state.filters.colors
        and changes.colors
        and not changes.excluded_colors
        and not changes.colors & state.filters.excluded_colors
        and "color" not in req.clear
        and not re.search(
            r"\b(?:only|instead|replace|rather than)\b|只要|仅限|改为|改成|换成", req.raw, re.IGNORECASE
        )
    ):
        return replace(req, changes=replace(changes, colors=state.filters.colors | changes.colors))
    if plan.treatment == "change_color" and len(changes.colors) == 2:
        new = changes.colors - state.filters.colors - changes.excluded_colors
        if len(new) == 1:
            return replace(req, changes=replace(changes, colors=new))
    if (
        plan.treatment == "exclude_color"
        and len(changes.colors) == 1
        and not assigned
        and re.search(
            r"\b(?:exclude|except|without|avoid|skip|omit|anything but|other than|not|no|out|dislike|hate|"
            r"rule out|leave out|pass on|anything apart from|never)\b|n['’]t\b|不|别|排除|剔除|换掉|去掉|拒绝|讨厌|除.{1,6}外",
            req.raw,
            re.IGNORECASE,
        )
        and not (
            priced
            and re.search(
                r"(?:排除|去掉|剔除|不要)(?:单价|售价|价格)?(?:高于|超过|低于|少于)|"
                r"\b(?:exclude|avoid|excluding|skip) (?:prices? )?(?:above|below|over|under)\b",
                req.raw,
                re.IGNORECASE,
            )
        )
    ):
        return replace(req, changes=replace(changes, colors=frozenset(), excluded_colors=changes.colors))
    if (
        plan.treatment == "all_colors"
        and state.filters.colors
        and not changes.excluded_colors
        and changes.colors <= state.filters.colors
        and re.search(r"\b(?:colou?rs?|shade|hue)\b|颜色|色", req.raw, re.IGNORECASE)
    ):
        return replace(req, clear=req.clear | {"color"}, changes=replace(changes, colors=frozenset()))
    return req


# Only price words that complete a relative comparison can be accounted
# for by a ranking action. A trailing "than ..." or an amount stays visible.
_COMPARATIVE = re.compile(
    r"\b(?:costs?(?: (?:me|us))? (?:less|least)|(?:lower|lowest) price)\b(?=\s*(?:[,.!?;]|$))"
    r"|\b(?:on|by) price(?=\s*[,;:]?\s*(?:choose |pick |go with )?(?:cheaper|cheapest|less expensive)\b)"
    r"|(?:按|看|比)?(?:价格|价钱)(?:(?:选|挑)(?:更|最|较)?便宜|(?:更|最|较)?(?:低|便宜))(?:的)?(?=\s*(?:[，。！？；,.!?;]|$))",
    re.IGNORECASE,
)


def unresolved_price_reference(plan: Plan, req: Request) -> bool:
    """Account for a model-selected ranking without granting a budget reset."""
    if not PRICE_REFERENCE.search(req.raw):
        return False
    if plan.goal != "price" or plan.treatment != "redirect" or plan.scope not in GROUP_SCOPES:
        return True
    literal = positions(req.text, 3)
    if len(literal) < 2 or not bind_positions(plan.scope, req.raw, None, literal, plan.positions):
        return True
    remaining = _COMPARATIVE.sub(" ", req.raw)
    # Any additional reference, including a limit without a monetary
    # noun, must still be accounted for before dropping the current cap.
    return bool(
        PRICE_REFERENCE.search(remaining)
        or re.search(
            r"\b(?:cap|limit|ceiling|allowance|maximum|threshold)\b|上限|限额|限价",
            remaining,
            re.IGNORECASE,
        )
    )


def valid_description(plan, req, state, vocabulary):
    """A soft category can start a different list but cannot replace the same user's filters."""
    active = state.topic_filters.subcategories
    return bool(
        state.search
        and state.search.mode == "text"
        and active
        and not (state.pending or state.continuation or state.budget_pending)
        and plan.route == "new"
        and plan.goal == "list"
        and plan.article in vocabulary.articles.values()
        and plan.article not in active
        and grounding.description_evidence(req)
        and (
            req.changes.min_price is not None
            or req.changes.max_price is not None
            or not unresolved_price_reference(plan, req)
        )
    )


def search_action(plan: Plan, req: Request, state: Conversation, vocabulary: CatalogVocabulary) -> Action:
    """Hard filters are always applied independently of a proposed soft product type."""
    fresh = plan.route == "new"
    if plan.route == "next":
        return page_action(req, state)
    if not fresh and not state.search:
        return ask("product")
    by_use = plan.treatment == "switch_by_use"
    if by_use and not valid_description(plan, req, state, vocabulary):
        return ask("product")
    # A page operation still needs a bound product when there is no
    # usable list. Do not fall through to a catalog-wide search after a
    # failed topic lookup, even if the model proposes "new".
    if (
        state.pending in {"topic", "product"}
        and not state.search
        and not req.changes.subcategories
        and (state.pending == "topic" or (not plan.article and (req.refs or not req.topic)))
    ):
        return Action("ask_clarification", {"field": state.pending})
    if (
        fresh
        and state.search
        and (state.filters.max_price is not None or state.filters.min_price is not None)
        and "budget" not in req.carry | req.clear
        and req.changes.min_price is None
        and req.changes.max_price is None
        and unresolved_price_reference(plan, req)
    ):
        # A price reference without a new value, explicit release or transfer
        # is insufficient evidence for dropping an active bound on a new topic.
        return ask("budget")
    if (
        fresh
        and state.search
        and state.filters != Constraints()
        and not req.text.startswith("new search")
        and (
            not req.carry
            or (
                (state.filters.min_price is not None or state.filters.max_price is not None)
                and "budget" not in req.carry | req.clear
            )
        )
        and not by_use
        and (state.pending == "product" or not different_topic(state, req))
    ):
        # A proposed reset cannot silently remove earlier hard constraints on the same request.
        return ask("product")
    terms = req.query or req.text
    if (fresh or state.pending == "product") and not req.changes.subcategories and plan.article:
        if (
            plan.article not in vocabulary.articles.values()
            or plan.article in req.changes.excluded_subcategories
        ):
            return ask("product")
        terms = plan.article.replace("_", " ")
    if not terms and fresh:
        return ask("product")
    return Action("search_products" if fresh else "refine_search", {"query": terms})


def page_action(req: Request, state: Conversation) -> Action:
    """Repeating a filter is compatible with paging, changing even one is not."""
    if not state.search or req.clear or merge_filters(state.filters, req.changes, set()) != state.filters:
        return ask("product")
    return Action.checked("show_more")


def defer_inspection(plan: Plan | None, req: Request) -> Continuation | None:
    """Store only a bounded inspection with positions relative to the future results."""
    if (
        not plan
        or plan.route not in {"new", "edit"}
        or plan.goal not in {"compare", "price", "rating", "details", "unsure"}
    ):
        return None
    scope = "page" if plan.scope == "previous" else plan.scope
    # A short previous page cannot tell us the index of "last" on a future
    # page. Check the proposed expression without using any previous cards.
    literal = positions(req.text, 3)
    if plan.anchors:
        if not grounding.accept(plan.anchors, req.raw, literal, 3):
            return None
        # The full page alone cannot distinguish "third" from "last".
        # Reject an expression that would silently substitute a product
        # after a budget correction yields a smaller result.
        for count in (1, 2):
            if grounding.coordinates(plan.anchors, count) and not grounding.accept(
                plan.anchors, req.raw, positions(req.text, count), count
            ):
                return None
        return Continuation(plan.goal, "positions", plan.anchors, plan.review)
    group = bind_positions(scope, req.raw, None, literal, plan.positions)
    if not group:
        return None
    if literal and scope != "except":
        shorter = positions(req.text, 2)
        if shorter == literal:
            scope = "positions"
        else:
            relative = {
                ((3,), (2,)): "last",
                ((2,), (0,)): "middle",
                ((2, 3), (1, 2)): "last_two",
                ((1, 3), (1, 2)): "outer",
            }
            scope = relative.get((tuple(literal), tuple(shorter)))
            if not scope and len(literal) == len(shorter):
                # Keep mixtures such as “the last one, then the second” in
                # user order. A short page must not turn a missing third into “last”.
                # Both the middle card and the one before the last are
                # number two on a full page. Only the latter exists on a pair.
                lookup = {(3, 2): "last", (2, 0): "middle", (2, 1): "penultimate"}
                selectors = []
                for full, short in zip(literal, shorter, strict=True):
                    if full == short:
                        selectors.append(full)
                    elif (full, short) in lookup:
                        selectors.append(lookup[full, short])
                    else:
                        return None
                return Continuation(plan.goal, "positions", tuple(selectors), plan.review)
    if scope not in {"first", "last", "middle", "first_two", "last_two", "outer", "page", "positions"}:
        return None
    refs = tuple(group) if scope == "positions" else ()
    return Continuation(plan.goal, scope, refs, plan.review)


def resume_inspection(waiting: Continuation, count: int) -> Plan | None:
    """Resolve stored ordinal expressions after a successful search, without retaining raw text."""
    relative = {"last": count, "penultimate": count - 1, "middle": count // 2 + 1 if count % 2 else 0}
    refs = [relative.get(i, i) for i in waiting.positions]
    if len(set(refs)) != len(refs) or any(i < 1 or i > count for i in refs):
        return None
    return Plan(
        route="edit",
        goal=waiting.goal,
        scope=waiting.scope,
        positions=refs,
        article="",
        bound="none",
        treatment="literal",
        ask_if_empty=[],
        review=waiting.review,
    )


def resolve_scope(plan: Plan, req: Request, state: Conversation) -> list[int]:
    """Expand a model-selected expression with one-based positions in the actual displayed order."""
    if plan.scope != "positions" and plan.scope not in (
        SINGLE_SCOPES if plan.goal in SINGLE else GROUP_SCOPES
    ):
        return []
    literal = positions(req.text, len(state.visible), state.compared)
    if plan.anchors:
        return grounding.accept(plan.anchors, req.raw, literal, len(state.visible), focus=state.focus)
    return bind_positions(plan.scope, req.raw, state, literal, plan.positions)


def bind_positions(
    scope: str, raw: str, state: Conversation | None, literal: list[int], explicit: list[int]
) -> list[int]:
    """Validate the entire group, including any cards implicit in the proposed scope."""
    group = _expand_positions(scope, raw, state, literal, explicit)
    count = len(state.visible) if state is not None else 3
    return [] if group and vetoed_selection(raw, group, count) else group


def _expand_positions(
    scope: str, raw: str, state: Conversation | None, literal: list[int], explicit: list[int]
) -> list[int]:
    """A missing state checks feasibility on a future three-card page, never an old page."""
    count = len(state.visible) if state is not None else 3
    page = list(range(1, count + 1))
    compared = list(state.compared) if state else []
    focus = state.focus if state else None
    winner = state.winner if state else None
    selected = list(state.selection) if state else []
    if scope in {"except", "with_focus", "before_focus"}:
        if len(literal) != 1 or literal[0] not in page:
            return []
        if scope == "except":
            return [i for i in page if i != literal[0]]
        if not focus or focus == literal[0]:
            return []
        return [focus, literal[0]] if scope == "with_focus" else [literal[0], focus]
    anchor = winner if winner in compared else focus
    group = {
        "mentioned": literal,
        "page": page,
        "previous": compared or page,
        "opening": list(state.opening) if state else [],
        "selection": selected,
        "passed": [i for i in selected if i != winner] if len(selected) == 2 and winner in selected else [],
        "pair": compared if len(compared) == 2 else page if count == 2 else [],
        "positions": explicit,
        "first": [1],
        "last": [count],
        "middle": [count // 2 + 1] if count % 2 else [],
        "first_two": [1, 2],
        "last_two": [count - 1, count],
        "outer": [1, count],
        "focus": [focus] if focus else [],
        "winner": [winner] if winner else [],
        "remaining": [i for i in page if i != winner] if winner else [],
        "unfocused": [i for i in page if i != focus] if focus else [],
        "previous_neighbor": [focus - 1] if focus else [],
        "next_neighbor": [focus + 1] if focus else [],
        "neighbor_before": [focus - 1, focus] if focus else [],
        "neighbor_after": [focus, focus + 1] if focus else [],
        "other": [i for i in compared if i != anchor] if len(compared) == 2 and anchor in compared else [],
        "former": compared[:1] if len(compared) == 2 else [],
        "latter": compared[1:] if len(compared) == 2 else [],
    }[scope]
    if len(set(group)) != len(group) or not all(1 <= idx <= count for idx in group):
        return []
    # The model selects the group. A demonstrative with an explicit count
    # cannot silently expand to the whole page when the group is absent.
    if not literal and scope in {"previous", "pair", "page"}:
        counts = re.findall(
            r"\b(?:these|those) (two|three|\d+)\b|[这那]([俩两二三四五六七八九十]|\d+)(?=[件个款双副条顶只块种样把枚]|里|中|之|$)",
            raw.casefold(),
        )
        numbers = {"two": 2, "three": 3, "俩": 2, "两": 2, "二": 2, "三": 3}
        for en, zh in counts:
            word = en or zh
            expected = int(word[:6]) if word.isdecimal() else numbers.get(word)
            if expected != len(group):
                return []
    # Never let a proposal substitute another item for an explicit ordinal. Relational
    # expressions such as "the first of that pair" refer to the comparison, not page #1.
    # An explicitly added item may complete the previous pair to the entire page.
    if (
        scope == "page"
        and len(literal) == 1
        and literal[0] in page
        and set(compared + literal) == set(page)
        and literal[0] not in compared
    ):
        return group
    if (
        literal
        and group != literal
        and (
            scope not in {"former", "latter"}
            or len(literal) > 1
            or re.search(r"#\s*\d|\b(?:option|item|number|product) \d+", raw, re.IGNORECASE)
            or re.search(r"\b(?:first|second|third|last) (?:pair|set) of \w+", raw, re.IGNORECASE)
            or (scope != "page" and re.search(r"第[一二三四五六七八九十\d]", raw))
            or not all(1 <= i <= count for i in literal)
        )
    ):
        return []
    return group


def inspect_action(plan: Plan, req: Request, state: Conversation) -> tuple[Action, Request]:
    if plan.goal == "list":
        return Action.checked("finish"), req
    if plan.goal == "product":
        return ask("product"), req
    if plan.goal == "help":
        return Action.checked("help"), req
    if plan.goal == "photo":
        search = state.search
        if not search or search.image_embedding is None or search.exclude_id is not None:
            return ask("photo"), req
        return Action.checked("refine_search", query=req.query or req.text or "photo"), req
    if plan.goal in {"decline", "confirm"}:
        if not (state.pending or "").startswith("relax_"):
            return ask("product"), req
        if plan.goal == "decline":
            return Action("decline", {}), req
        return Action("ask_clarification", {"field": state.pending}), req
    if plan.goal == "more":
        return page_action(req, state), req
    if not state.visible:
        return ask("product"), req

    group = resolve_scope(plan, req, state)
    if (
        plan.route == "current"
        and plan.goal not in {"cheaper", "similar"}
        and any(not req.changes.matches(state.visible[pos - 1]) for pos in group)
    ):
        return ask("product"), req
    if plan.goal in SINGLE:
        if len(group) != 1:
            return ask(plan.goal), req
        return Action.checked(REFERENCE_TOOLS[plan.goal], position=group[0]), req
    if plan.goal == "compare":
        if len(group) not in (2, 3):
            return ask("compare"), req
        return Action.checked("compare_products", positions=group), req

    if plan.goal == "repeat":
        if state.pending != "compare" or not state.pending_choice:
            return ask("compare"), req
        priority = state.pending_choice.priority
    else:
        priority = plan.goal if plan.goal in {"price", "rating"} else None
    req = replace(req, refs=group, choice=Choice(priority, "listed"))
    if not group or (
        len(group) == 1 and (plan.scope not in {"page", "previous"} or plan.review in {"compare", "both"})
    ):
        return ask("compare"), req
    if not priority:
        return ask("priority"), req
    return Action("choose_product", {"priority": priority, "positions": group}), req
