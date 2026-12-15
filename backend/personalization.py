from __future__ import annotations

import hashlib
import re
import sqlite3
import time
from collections import Counter
from contextlib import contextmanager
from typing import Any

from .config import get_settings
from .shared_session import MAX_EVENTS, Event, Profile, device_profile, shared_turn

settings = get_settings()

PRICE_HINTS = {
    "cheap": "low",
    "budget": "low",
    "affordable": "low",
    "inexpensive": "low",
    "premium": "high",
    "expensive": "high",
    "luxury": "high",
}


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


@contextmanager
def _connect():
    connection = sqlite3.connect(settings.profile_db_path)
    try:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS session_profiles (
                user_id TEXT PRIMARY KEY,
                profile_json TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        yield connection
        connection.commit()
    finally:
        connection.close()


def default_profile() -> dict[str, Any]:
    return Profile().model_dump()


def load_profile(user_id: str) -> dict[str, Any]:
    if not settings.enable_personalization:
        return default_profile()
    if settings.session_backend == "redis":
        with shared_turn(user_id) as record:
            return record.profile.model_dump()

    with _connect() as connection:
        durable = device_profile.get()
        row = connection.execute(
            "SELECT profile_json FROM session_profiles WHERE user_id = ? "
            "AND updated_at > datetime('now', ?)",
            (durable or user_id, f"-{profile_ttl()} seconds"),
        ).fetchone()
    if not row:
        return default_profile()
    return Profile.model_validate_json(row[0]).model_dump()


def profile_ttl() -> int:
    return (
        settings.device_memory_ttl_seconds if device_profile.get() else settings.agent_session_ttl_seconds
    )


def clear_profile(user_id: str) -> None:
    if settings.session_backend == "redis":
        with shared_turn(user_id) as record:
            record.profile = Profile()
        return
    with _connect() as connection:
        connection.execute(
            "DELETE FROM session_profiles WHERE user_id = ?", (device_profile.get() or user_id,)
        )


def save_profile(user_id: str, profile: dict[str, Any]) -> None:
    if not settings.enable_personalization:
        return
    if settings.session_backend == "redis":
        with shared_turn(user_id) as record:
            record.profile = Profile.model_validate(profile)
        return

    with _connect() as connection:
        # Drop expired tab and device records on writes. The prefix cannot be a public session ID.
        for kind, ttl in (
            ("LIKE", settings.device_memory_ttl_seconds),
            ("NOT LIKE", settings.agent_session_ttl_seconds),
        ):
            connection.execute(
                f"DELETE FROM session_profiles WHERE user_id {kind} 'commerce:profile/%' "
                "AND updated_at <= datetime('now', ?)",
                (f"-{ttl} seconds",),
            )
        connection.execute(
            """
            INSERT INTO session_profiles (user_id, profile_json, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                profile_json = excluded.profile_json,
                updated_at = CURRENT_TIMESTAMP
            """,
            (device_profile.get() or user_id, Profile.model_validate(profile).model_dump_json()),
        )


def _bump(counter_map: dict[str, int], values: list[str], amount: int = 1) -> dict[str, int]:
    counter = Counter(counter_map)
    counter.update({value: amount for value in values})
    return dict(counter)


def _extract_price_band(query: str) -> str | None:
    query_tokens = set(_tokenize(query))
    for token, band in PRICE_HINTS.items():
        if token in query_tokens:
            return band
    return None


def profile_for_query(
    user_id: str, query: str, *, remove_budget: bool = False, profile=None
) -> dict[str, Any]:
    """Prepare a prospective profile. The agent commits it only after successful retrieval."""
    profile = load_profile(user_id) if profile is None else dict(profile)
    if not settings.enable_personalization or profile.get("paused"):
        return profile
    price_band = None if remove_budget else _extract_price_band(query)
    if price_band or remove_budget:
        profile["price_band"] = price_band
    profile["last_query"] = None
    return profile


def add_positive(profile: dict, products: list[dict]) -> None:
    categories = [product.get("category") for product in products if product.get("category")]
    tags = [tag for product in products for tag in product.get("tags", [])]
    use_cases = [use_case for product in products for use_case in product.get("use_cases", [])]

    if categories:
        profile["preferred_categories"] = _bump(profile.get("preferred_categories", {}), categories)
    if tags:
        profile["preferred_tags"] = _bump(profile.get("preferred_tags", {}), tags)
    if use_cases:
        profile["preferred_use_cases"] = _bump(profile.get("preferred_use_cases", {}), use_cases)


def log_event(profile, state, kind, positions=(), *, turn=None, slate=None, at=None):
    """Record only IDs, provenance and query digest. A display is not a positive label."""
    if not settings.enable_personalization or profile.get("paused") or state.gift:
        return
    query = state.search.query if state.search else ""
    cards = state.visible if slate is None else slate
    if any(not 1 <= i <= len(cards) for i in positions):
        raise ValueError("Feedback must refer to the displayed page")
    event = Event(
        kind=kind,
        episode=state.episode,
        at=time.time() if at is None else at,
        turn=state.turn + 1 if turn is None else turn,
        query_hash=hashlib.sha256(query.encode()).hexdigest(),
        slate=[str(p["id"]) for p in cards],
        positions=list(positions),
        presented=list(state.pair) if kind in {"pair", "skip"} else [],
        policy=settings.personalization_policy,
        ranker=settings.local_ranker,
    )
    profile["events"] = [*profile.get("events", []), event.model_dump()][-MAX_EVENTS:]
    if kind in {"reference", "like", "select", "pair"} and positions:
        add_positive(profile, [cards[positions[0] - 1]])
