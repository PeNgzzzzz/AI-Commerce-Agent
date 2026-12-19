"""State shared by the text, photo and catalog-click entry points."""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field, fields, replace
from typing import Annotated, Literal
from uuid import uuid4

import numpy as np
from pydantic import PlainSerializer, PlainValidator, StrictBool, TypeAdapter

from .bundle import Bundle
from .config import get_settings
from .constraints import TOPIC_GROUPS, Constraints, topic_key
from .decisions import Choice
from .personalization import clear_profile
from .retrieval import get_lexical_index
from .shared_session import (
    SessionUnavailable,
    device_profile,
    reset_shared,
    shared_turn,
)

settings = get_settings()
TOPIC_LIMIT = 4
Priority = Literal["price", "rating"]


def _parse_vector(values) -> np.ndarray:
    if not isinstance(values, list) or not 0 < len(values) <= 8192:
        raise ValueError("Invalid visual reference")
    vector = np.asarray(values, dtype=np.float32)
    if vector.ndim != 1 or not np.isfinite(vector).all():
        raise ValueError("Invalid visual reference")
    return vector


VisualVector = Annotated[
    np.ndarray, PlainValidator(_parse_vector), PlainSerializer(lambda vector: vector.tolist())
]


@dataclass(frozen=True)
class Search:
    query: str = ""
    topic: str = ""
    filters: Constraints = field(default_factory=Constraints)
    inferred_article: str | None = None
    mode: Literal["text", "image", "multimodal"] = "text"
    # A refinement can reuse the CLIP vector after the upload has been deleted.
    image_embedding: VisualVector | None = field(default=None, repr=False, compare=False)
    exclude_id: str | None = None
    rejected: frozenset[str] = frozenset()
    # Suggested types are hypotheses, never persistent filters until confirmed.
    options: tuple[str, ...] = ()
    asked: bool = False
    # An attempted price edit belongs to this search, even if the next
    # question or product inspection changes the dialogue's pending field.
    budget_pending: StrictBool = False
    # An explicit decision to show unavailable products differs from the
    # absence of an inventory instruction.
    stock_released: StrictBool = False

    def identified_filters(self, products: tuple[dict, ...]) -> Constraints:
        """Index a proposed type only after displaying a matching page."""
        name = self.inferred_article
        if (
            self.mode == "text"
            and name
            and name not in self.filters.excluded_subcategories
            and products
            and all(p.get("subcategory") == name for p in products)
        ):
            return self.retrieval_filters()
        return self.filters

    def retrieval_filters(self) -> Constraints:
        """Keep an inferred target out of the user's slots, but never fill its empty page with other types."""
        if self.inferred_article and not self.filters.subcategories:
            return replace(self.filters, subcategories=frozenset({self.inferred_article}))
        return self.filters


@dataclass(frozen=True)
class Continuation:
    """A requested inspection awaiting a valid search. No prior product IDs or raw messages."""

    goal: Literal["details", "compare", "price", "rating", "unsure"]
    scope: Literal["page", "first_two", "last_two", "outer", "first", "last", "middle", "positions"]
    positions: tuple[int | Literal["middle", "penultimate", "last"], ...] = ()
    review: Literal["none", "compare", "details", "both"] = "none"


@dataclass(frozen=True)
class Topic:
    """Session-only hard filters and criteria. Reopen by running a new catalog query."""

    filters: Constraints
    first_priority: Priority | None = None
    last_priority: Priority | None = None
    # Keep a slot in the history while preventing reuse of an unconfirmed price.
    budget_pending: StrictBool = False
    stock_released: StrictBool = False

    @property
    def article(self) -> str:
        article = topic_key(self.filters.subcategories)
        if article is None:
            raise ValueError("Ambiguous saved search")
        return article


@dataclass(frozen=True)
class Conversation:
    turn: int = 0
    search: Search | None = None
    bundle: Bundle | None = None
    visible: tuple[dict, ...] = ()
    seen: frozenset[str] = frozenset()
    has_more: bool = False
    focus: int | None = None
    compared: tuple[int, ...] = ()
    winner: int | None = None
    last_priority: Priority | None = None
    first_priority: Priority | None = None
    # Page-local positions, never copied to a different page or topic.
    opening: tuple[int, ...] = ()
    selection: tuple[int, ...] = ()
    topics: tuple[Topic, ...] = ()
    continuation: Continuation | None = None
    pending: str | None = None
    pending_choice: Choice | None = None
    # A failed lookup may have a price even when no search was opened.
    # This is a veto on an unrestricted retry, never a transferable value.
    unresolved_price_for: str = ""
    # An unrelated success closes the immediate question, not the price
    # obligation on the interrupted category. No amounts or ranks here.
    deferred_prices: tuple[str, ...] = ()
    episode: str = field(default_factory=lambda: uuid4().hex)
    memory_epoch: str = ""
    gift: bool = False
    pair: tuple[int, ...] = ()
    history: tuple[dict[str, str], ...] = ()
    updated: float = field(default_factory=time.monotonic)

    @property
    def filters(self) -> Constraints:
        return self.search.filters if self.search else Constraints()

    @property
    def topic_filters(self) -> Constraints:
        """A page can have a verified identity without a literal category filter."""
        return self.search.identified_filters(self.visible) if self.search else self.filters

    @property
    def budget_pending(self) -> bool:
        return bool(self.search and self.search.budget_pending)

    def changes_category(self, filters: Constraints) -> bool:
        """Compare the actual hard filters after replacement or correction."""
        old, new = self.topic_filters.subcategories, filters.subcategories
        return bool(old and new and old.isdisjoint(new))

    def suspend_price(self, article: str) -> Conversation:
        """Quarantine only the price of a failed, unambiguous edit.

        The visible cards are still the last confirmed page. A saved
        category retains its recency and both choice criteria, but a later
        lookup or transfer must not resurrect the superseded price.
        """
        if not article:
            return self
        if (
            self.search
            and self.search.mode == "text"
            and topic_key(self.topic_filters.subcategories) == article
        ):
            return replace(self, search=replace(self.search, budget_pending=True))
        if not any(topic.article == article for topic in self.topics):
            return self
        return replace(
            self,
            topics=tuple(
                replace(topic, filters=without(topic.filters, "budget"), budget_pending=True)
                if topic.article == article
                else topic
                for topic in self.topics
            ),
        )

    def active_topic(self) -> Topic | None:
        filters = self.topic_filters
        if (
            not self.search
            or self.search.mode != "text"
            # A budget correction can interrupt a return before the new
            # page exists. Keep its other fields on a second detour too.
            or (not self.visible and not self.budget_pending)
            or not topic_key(filters.subcategories)
            or self.search.rejected
        ):
            return None
        unresolved = self.budget_pending
        return Topic(
            without(filters, "budget") if unresolved else filters,
            self.first_priority or self.last_priority,
            self.last_priority,
            budget_pending=unresolved,
            stock_released=self.search.stock_released,
        )

    def defer_price(self, article: str) -> Conversation:
        """A failed transfer must not create a saved list or reorder actual searches."""
        others = tuple(name for name in self.deferred_prices if name != article)
        return replace(self, deferred_prices=(article, *others)[:TOPIC_LIMIT])

    def new_page(
        self, search: Search, *, fresh: bool, restore: bool = False, products: tuple[dict, ...] = ()
    ) -> Conversation:
        """Expire all positional anchors at once, including on empty pages and corrections."""
        topics = self.topics
        first, last = self.first_priority or self.last_priority, self.last_priority
        names = search.identified_filters(products).subcategories
        # Browsing a family such as bags must not overwrite each specific
        # search it happens to include, e.g. an earlier backpack shortlist.
        active = topic_key(names)
        if fresh:
            earlier = next((t for t in topics if t.article == active), None) if restore else None
            first = earlier.first_priority if earlier else None
            last = earlier.last_priority if earlier else None
        # Narrowing a family can retain the current criterion while keeping
        # the earlier, broader filters addressable by their own name.
        current = self.active_topic() if fresh or active else None
        if current and current.article != active:
            topics = (current, *topics)
        topics = tuple(t for t in topics if t.article != active)[:TOPIC_LIMIT]
        return replace(
            self,
            search=search,
            topics=topics if search.mode == "text" else (),
            first_priority=first,
            last_priority=last,
            visible=products,
            compared=(),
            selection=(),
            opening=(),
            focus=None,
            winner=None,
            pair=(),
            seen=frozenset(),
            has_more=False,
            continuation=None,
            pending=None,
            pending_choice=None,
            unresolved_price_for="",
            deferred_prices=tuple(name for name in self.deferred_prices if name != active)
            if search.mode == "text"
            else (),
        )

    def public_filters(self) -> dict:
        result = {}
        for slot in fields(Constraints):
            value = getattr(self.filters, slot.name)
            if slot.name.endswith("_inclusive"):
                if getattr(self.filters, slot.name.replace("_inclusive", "_price")) is None:
                    continue
            elif value == slot.default:
                continue
            result[slot.name] = sorted(value) if isinstance(value, frozenset) else value
        return result

    def shortlist(self) -> list[dict]:
        return [
            {
                "position": pos,
                **{k: product.get(k) for k in ("name", "price", "color", "rating", "inventory_status")},
            }
            for pos, product in enumerate(self.visible, 1)
        ]


_codec = TypeAdapter(Conversation)


def _pack(state: Conversation) -> dict:
    # Recover immutable product fields from the same catalog on every replica.
    compact = tuple(
        {k: product[k] for k in ("id", "match_debug") if k in product} for product in state.visible
    )
    data = _codec.dump_python(replace(state, visible=compact), mode="json", exclude={"updated"})
    # Keep the original search and topic fields unless a release needs to survive a detour.
    for item in (*data["topics"], data["search"]):
        if item and not item["stock_released"]:
            item.pop("stock_released")
    return data


def _unpack(payload: dict | None) -> Conversation:
    if payload is None:
        return Conversation()
    try:
        state = _codec.validate_python(payload)
        # Older sessions carried only the name of the clarification. Avoid
        # transferring a potentially superseded price until it is confirmed.
        if state.search and state.pending == "budget" and "budget_pending" not in payload["search"]:
            state = replace(state, search=replace(state.search, budget_pending=True))
        if state.unresolved_price_for and (
            state.pending != "topic"
            or (
                state.unresolved_price_for not in TOPIC_GROUPS
                and state.unresolved_price_for not in get_lexical_index().vocabulary.articles.values()
            )
        ):
            raise ValueError("Invalid unconfirmed topic")
        # Upgrade an in-flight return from the former single-address format.
        # A detour after a deploy must not silently lift the requested limit.
        if state.unresolved_price_for and "deferred_prices" not in payload:
            state = state.defer_price(state.unresolved_price_for)
        if state.unresolved_price_for and state.deferred_prices[:1] != (state.unresolved_price_for,):
            raise ValueError("Pending price target is missing or out of order")
        if state.deferred_prices and (
            len(state.deferred_prices) > TOPIC_LIMIT
            or len(set(state.deferred_prices)) != len(state.deferred_prices)
            or any(
                name not in TOPIC_GROUPS and name not in get_lexical_index().vocabulary.articles.values()
                for name in state.deferred_prices
            )
        ):
            raise ValueError("Invalid deferred price address")
        if state.search and state.search.stock_released and state.filters.in_stock:
            raise ValueError("Conflicting inventory settings")
        catalog = get_lexical_index().by_id
        page = []
        for ref in state.visible:
            product = catalog[str(ref["id"])]
            if "match_debug" in ref:
                product = {**product, "match_debug": ref["match_debug"]}
            page.append(product)
        positions = (
            *state.compared,
            *state.pair,
            *state.opening,
            *state.selection,
            *(i for i in (state.focus, state.winner) if i is not None),
        )
        for group in (state.opening, state.selection):
            if len(group) > 3 or len(group) != len(set(group)):
                raise ValueError("Invalid page reference")
        if state.selection and state.winner not in state.selection:
            raise ValueError("Winner is outside the selected group")
        if state.first_priority and not state.last_priority:
            raise ValueError("Missing latest priority")
        if state.topics and (
            len(state.topics) > TOPIC_LIMIT
            or state.bundle
            or not state.search
            or state.search.mode != "text"
        ):
            raise ValueError("Invalid topic history")
        used = {topic_key(state.filters.subcategories)}
        for topic in state.topics:
            types = topic.filters.subcategories
            if (
                topic.article in used
                or not types.isdisjoint(topic.filters.excluded_subcategories)
                or not types.issubset(get_lexical_index().vocabulary.articles.values())
                or bool(topic.first_priority) != bool(topic.last_priority)
                or (
                    topic.budget_pending
                    and (topic.filters.min_price is not None or topic.filters.max_price is not None)
                )
                or (topic.stock_released and topic.filters.in_stock)
                or conflict(topic.filters)
            ):
                raise ValueError("Invalid saved topic")
            used.add(topic.article)
        if state.winner is not None and not state.last_priority:
            raise ValueError("Missing prior choice criterion")
        if state.continuation:
            continuation = state.continuation
            refs = continuation.positions
            if (
                bool(refs) != (continuation.scope == "positions")
                or len(refs) > 3
                or len(set(refs)) != len(refs)
                or any(i not in (1, 2, 3, "last", "middle", "penultimate") for i in refs)
                or (continuation.review != "none" and continuation.goal not in {"price", "rating"})
                or state.pending
                not in {"budget", "product", "relax_budget", "relax_brand", "relax_color", "relax_stock"}
            ):
                raise ValueError("Invalid pending inspection")
        if state.pending == "preference" and (len(state.pair) != 2 or len(set(state.pair)) != 2):
            raise ValueError("Invalid preference comparison")
        if state.turn < 1 or any(pos < 1 or pos > len(page) for pos in positions):
            raise ValueError("Invalid conversation")
        if state.bundle:
            state.bundle.validate(catalog, page)
        state = replace(state, visible=tuple(page))
        if state.topics and state.search.inferred_article and not state.filters.subcategories:
            # Older workers did not reserve the active name for a page
            # identified by use. Never borrow an older copy over the live one.
            active = topic_key(state.topic_filters.subcategories)
            state = replace(state, topics=tuple(t for t in state.topics if t.article != active))
        return state
    except (ValueError, KeyError, TypeError, OverflowError) as exc:
        raise SessionUnavailable from exc


# Serialize local turns, including reset. Stripes bound the lock count even
# when every HTTP request has a new ID. Never hold the store lock over inference.
_LOCKS = tuple(threading.RLock() for _ in range(128))
_STORE_LOCK = threading.Lock()
CONVERSATION_MEMORY: OrderedDict[str, Conversation] = OrderedDict()


def session_lock(user_id: str):
    if settings.session_backend == "redis":
        return shared_turn(user_id)
    return _LOCKS[hash(device_profile.get() or user_id) % len(_LOCKS)]


def recall(user_id: str) -> Conversation:
    if settings.session_backend == "redis":
        with shared_turn(user_id) as record:
            return _unpack(record.conversation)
    with _STORE_LOCK:
        now = time.monotonic()
        while CONVERSATION_MEMORY:
            oldest = next(iter(CONVERSATION_MEMORY.values()))
            if now - oldest.updated < settings.agent_session_ttl_seconds:
                break
            CONVERSATION_MEMORY.popitem(last=False)
        return CONVERSATION_MEMORY.get(user_id, Conversation())


def remember(user_id: str, state: Conversation, message: str, answer: str, *, private: bool = False) -> int:
    history = state.history
    if not private:
        history = (
            *history,
            {"role": "user", "content": message},
            {"role": "assistant", "content": answer},
        )
    updated = replace(
        state,
        pending_choice=state.pending_choice if state.pending == "compare" else None,
        unresolved_price_for=state.unresolved_price_for if state.pending == "topic" else "",
        continuation=state.continuation
        if state.pending
        in {"budget", "product", "relax_budget", "relax_brand", "relax_color", "relax_stock"}
        else None,
        turn=state.turn + 1,
        history=history[-2 * settings.memory_turn_limit :],
    )
    if settings.session_backend == "redis":
        with shared_turn(user_id) as record:
            record.conversation = _pack(updated)
        return updated.turn
    with _STORE_LOCK:
        CONVERSATION_MEMORY[user_id] = replace(updated, updated=time.monotonic())
        CONVERSATION_MEMORY.move_to_end(user_id)
        while len(CONVERSATION_MEMORY) > settings.agent_max_sessions:
            CONVERSATION_MEMORY.popitem(last=False)
    return updated.turn


def reset_memory(user_id: str) -> None:
    if settings.session_backend == "redis":
        reset_shared(user_id)
        return
    with session_lock(user_id):
        clear_profile(user_id)
        with _STORE_LOCK:
            CONVERSATION_MEMORY.pop(user_id, None)


def without(filters: Constraints, slot: str) -> Constraints:
    if slot == "budget":
        return replace(filters, min_price=None, max_price=None, min_inclusive=True, max_inclusive=True)
    if slot == "color":
        return replace(filters, colors=frozenset(), excluded_colors=frozenset())
    if slot == "brand":
        return replace(filters, brands=frozenset(), excluded_brands=frozenset())
    if slot == "stock":
        return replace(filters, in_stock=False)
    raise ValueError(f"Unknown shopping filter {slot}")


def merge_filters(previous: Constraints, changes: Constraints, clear: set[str]) -> Constraints:
    """Replace positive slots, accumulate exclusions and keep independent price bounds."""
    for slot in clear:
        previous = without(previous, slot)

    def values(old, new, excluded, rejected):
        if new:
            return new, (excluded - new) | rejected
        return old - rejected, excluded | rejected

    colors, excluded_colors = values(
        previous.colors, changes.colors, previous.excluded_colors, changes.excluded_colors
    )
    brands, excluded_brands = values(
        previous.brands, changes.brands, previous.excluded_brands, changes.excluded_brands
    )
    articles, excluded_articles = values(
        previous.subcategories,
        changes.subcategories,
        previous.excluded_subcategories,
        changes.excluded_subcategories,
    )
    lower = changes if changes.min_price is not None else previous
    upper = changes if changes.max_price is not None else previous
    return Constraints(
        subcategories=articles,
        excluded_subcategories=excluded_articles,
        colors=colors,
        excluded_colors=excluded_colors,
        brands=brands,
        excluded_brands=excluded_brands,
        in_stock=previous.in_stock or changes.in_stock,
        min_price=lower.min_price,
        min_inclusive=lower.min_inclusive,
        max_price=upper.max_price,
        max_inclusive=upper.max_inclusive,
    )


def conflict(filters: Constraints) -> str | None:
    low, high = filters.min_price, filters.max_price
    if any(value is not None and not math.isfinite(value) for value in (low, high)):
        return "budget"
    if (
        low is not None
        and high is not None
        and (low > high or (low == high and not (filters.min_inclusive and filters.max_inclusive)))
    ):
        return "budget"
    if filters.colors & filters.excluded_colors:
        return "color"
    if filters.brands & filters.excluded_brands:
        return "brand"
    return None
