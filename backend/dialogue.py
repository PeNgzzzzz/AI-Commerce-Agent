"""State shared by the text, photo and catalog-click entry points."""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field, fields, replace
from typing import Literal

import numpy as np

from .config import get_settings
from .constraints import Constraints
from .personalization import clear_profile

settings = get_settings()


@dataclass(frozen=True)
class Search:
    query: str = ""
    topic: str = ""
    filters: Constraints = field(default_factory=Constraints)
    mode: Literal["text", "image", "multimodal"] = "text"
    # A refinement can reuse the CLIP vector after the upload has been deleted.
    image_embedding: np.ndarray | None = field(default=None, repr=False, compare=False)
    exclude_id: str | None = None


@dataclass(frozen=True)
class Conversation:
    turn: int = 0
    search: Search | None = None
    visible: tuple[dict, ...] = ()
    seen: frozenset[str] = frozenset()
    has_more: bool = False
    focus: int | None = None
    compared: tuple[int, ...] = ()
    pending: str | None = None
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


# Serialize local turns, including reset. Stripes bound the lock count even
# when every HTTP request has a new ID. Never hold the store lock over inference.
_LOCKS = tuple(threading.RLock() for _ in range(128))
_STORE_LOCK = threading.Lock()
CONVERSATION_MEMORY: OrderedDict[str, Conversation] = OrderedDict()


def session_lock(user_id: str):
    return _LOCKS[hash(user_id) % len(_LOCKS)]


def recall(user_id: str) -> Conversation:
    with _STORE_LOCK:
        now = time.monotonic()
        while CONVERSATION_MEMORY:
            oldest = next(iter(CONVERSATION_MEMORY.values()))
            if now - oldest.updated < settings.agent_session_ttl_seconds:
                break
            CONVERSATION_MEMORY.popitem(last=False)
        return CONVERSATION_MEMORY.get(user_id, Conversation())


def remember(user_id: str, state: Conversation, message: str, answer: str) -> int:
    history = (*state.history, {"role": "user", "content": message}, {"role": "assistant", "content": answer})
    updated = replace(
        state,
        turn=state.turn + 1,
        history=history[-2 * settings.memory_turn_limit :],
    )
    with _STORE_LOCK:
        CONVERSATION_MEMORY[user_id] = replace(updated, updated=time.monotonic())
        CONVERSATION_MEMORY.move_to_end(user_id)
        while len(CONVERSATION_MEMORY) > settings.agent_max_sessions:
            CONVERSATION_MEMORY.popitem(last=False)
    return updated.turn


def reset_memory(user_id: str) -> None:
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
    lower = changes if changes.min_price is not None else previous
    upper = changes if changes.max_price is not None else previous
    return Constraints(
        subcategories=changes.subcategories or previous.subcategories,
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
