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
from pydantic import PlainSerializer, PlainValidator, TypeAdapter

from .bundle import Bundle
from .config import get_settings
from .constraints import Constraints
from .personalization import clear_profile
from .retrieval import get_lexical_index
from .shared_session import (
    SessionUnavailable,
    device_profile,
    reset_shared,
    shared_turn,
)

settings = get_settings()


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
    mode: Literal["text", "image", "multimodal"] = "text"
    # A refinement can reuse the CLIP vector after the upload has been deleted.
    image_embedding: VisualVector | None = field(default=None, repr=False, compare=False)
    exclude_id: str | None = None
    rejected: frozenset[str] = frozenset()
    # Suggested types are hypotheses, never persistent filters until confirmed.
    options: tuple[str, ...] = ()
    asked: bool = False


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
    pending: str | None = None
    episode: str = field(default_factory=lambda: uuid4().hex)
    memory_epoch: str = ""
    gift: bool = False
    pair: tuple[int, ...] = ()
    history: tuple[dict[str, str], ...] = ()
    updated: float = field(default_factory=time.monotonic)

    @property
    def filters(self) -> Constraints:
        return self.search.filters if self.search else Constraints()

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
    return _codec.dump_python(replace(state, visible=compact), mode="json", exclude={"updated"})


def _unpack(payload: dict | None) -> Conversation:
    if payload is None:
        return Conversation()
    try:
        state = _codec.validate_python(payload)
        catalog = get_lexical_index().by_id
        page = []
        for ref in state.visible:
            product = catalog[str(ref["id"])]
            if "match_debug" in ref:
                product = {**product, "match_debug": ref["match_debug"]}
            page.append(product)
        positions = (*state.compared, *state.pair, *((state.focus,) if state.focus is not None else ()))
        if state.pending == "preference" and (len(state.pair) != 2 or len(set(state.pair)) != 2):
            raise ValueError("Invalid preference comparison")
        if state.turn < 1 or any(pos < 1 or pos > len(page) for pos in positions):
            raise ValueError("Invalid conversation")
        if state.bundle:
            state.bundle.validate(catalog, page)
        return replace(state, visible=tuple(page))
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
