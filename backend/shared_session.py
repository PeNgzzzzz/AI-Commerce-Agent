"""One optimistic Redis transaction per shopping turn, including nested tool calls."""

from __future__ import annotations

import hashlib
from contextlib import contextmanager
from contextvars import ContextVar
from functools import lru_cache
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationError,
    model_validator,
)
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError, WatchError
from redis.retry import Retry

from .config import get_settings

settings = get_settings()


class SessionConflict(Exception):
    """A different worker committed, cleared or expired this session."""


class SessionUnavailable(Exception):
    """Session storage cannot safely read or commit this turn."""


class Event(BaseModel):
    """Positions index the ordered page at the time of the action, starting at one."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    kind: Literal[
        "impression",
        "click",
        "compare",
        "reference",
        "like",
        "dislike",
        "hide",
        "select",
        "correction",
        "pair",
        "skip",
    ]
    at: float = Field(ge=0)
    episode: str
    turn: int = Field(ge=1)
    query_hash: str = Field(pattern="^[0-9a-f]{64}$")
    slate: list[str]
    positions: list[int]
    presented: list[int] = Field(default_factory=list)
    policy: str
    ranker: str
    version: int = 1

    @model_validator(mode="after")
    def check_positions(self):
        for indices in (self.positions, self.presented):
            if len(set(indices)) != len(indices) or any(not 1 <= i <= len(self.slate) for i in indices):
                raise ValueError("Feedback outside the displayed page")
        if self.kind in {"impression", "correction"}:
            if self.positions:
                raise ValueError("Page event cannot identify a winner")
        elif self.kind in {"pair", "skip"}:
            if len(self.positions) != 2 or set(self.positions) != set(self.presented):
                raise ValueError("Comparison must match the displayed pair")
        elif len(self.positions) != 1 and not (self.kind == "compare" and len(self.positions) >= 2):
            raise ValueError("Missing or ambiguous feedback target")
        return self


class Preference(BaseModel):
    model_config = ConfigDict(extra="forbid")
    color: str | None = None
    brand: str | None = None
    budget: float | None = Field(default=None, ge=0, allow_inf_nan=False)


MAX_EVENTS = 128


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    preferred_categories: dict[str, int] = {}
    preferred_tags: dict[str, int] = {}
    preferred_use_cases: dict[str, int] = {}
    price_band: Literal["low", "high"] | None = None
    last_query: str | None = None
    events: list[Event] = Field(default_factory=list, max_length=MAX_EVENTS)
    saved: dict[str, Preference] = Field(default_factory=dict)
    paused: bool = False
    epoch: str = ""


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")
    version: Literal[1]
    catalog: str
    clip: str
    conversation: dict | None = None
    profile: Profile = Field(default_factory=Profile)


# FastAPI runs the complete synchronous handler on one worker. A catalog click
# invokes the image tool and learns from the selection in that same transaction.
_current: ContextVar[tuple[str, Record] | None] = ContextVar("redis_turn", default=None)
# A browser opts in with a separate random key. Only its digest reaches storage.
device_profile: ContextVar[str | None] = ContextVar("device_profile", default=None)


@lru_cache(maxsize=1)
def _catalog_hash(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@lru_cache(maxsize=1)
def _client(url: SecretStr, timeout: float) -> Redis:
    return Redis.from_url(
        url.get_secret_value(),
        socket_connect_timeout=timeout,
        socket_timeout=timeout,
        retry=Retry(NoBackoff(), 0),
    )


def client() -> Redis:
    try:
        return _client(settings.redis_url, settings.redis_timeout_seconds)
    except (ValueError, RedisError) as exc:
        raise SessionUnavailable from exc


def check_session_store() -> None:
    if settings.session_backend == "redis":
        try:
            if not client().ping():
                raise SessionUnavailable
        except RedisError as exc:
            raise SessionUnavailable from exc


def session_key(user_id: str) -> str:
    return "commerce:session:" + hashlib.sha256(user_id.encode()).hexdigest()


def read_record(raw: bytes | None) -> Record:
    catalog = _catalog_hash(settings.catalog_path)
    if raw is None or raw == b"{}":
        return Record(version=1, catalog=catalog, clip=settings.clip_model_name)
    try:
        record = Record.model_validate_json(raw)
    except ValidationError as exc:
        raise SessionUnavailable from exc
    if record.catalog != catalog or record.clip != settings.clip_model_name:
        raise SessionUnavailable
    return record


@contextmanager
def shared_turn(user_id: str):
    active = _current.get()
    if active is not None:
        if active[0] != user_id:
            raise RuntimeError("Cannot mix sessions in one shopping turn.")
        yield active[1]
        return

    key = session_key(user_id)
    durable = device_profile.get()
    try:
        with client().pipeline() as pipeline:
            pipeline.watch(key)
            if durable:
                pipeline.watch(durable)
            record = read_record(pipeline.get(key))
            if durable:
                raw = pipeline.get(durable)
                try:
                    record.profile = Profile.model_validate_json(raw) if raw else Profile()
                except ValidationError as exc:
                    raise SessionUnavailable from exc
            previous_turn = record.conversation
            previous_profile = record.profile
            token = _current.set((user_id, record))
            try:
                yield record
            finally:
                _current.reset(token)
            # A stale expected_turn only reads state. Do not prolong its TTL.
            if record.conversation is previous_turn and record.profile is previous_profile:
                return
            pipeline.multi()
            if durable and record.profile is not previous_profile:
                pipeline.set(
                    durable, record.profile.model_dump_json(), ex=settings.device_memory_ttl_seconds
                )
            payload = record.model_dump_json(exclude={"profile"} if durable else None)
            pipeline.set(key, payload, ex=settings.agent_session_ttl_seconds)
            pipeline.execute()
    except WatchError as exc:
        raise SessionConflict from exc
    except RedisError as exc:
        raise SessionUnavailable from exc


def reset_shared(user_id: str) -> None:
    # DEL of an absent key would not invalidate WATCH on a still-running first turn.
    # The empty marker carries no history or preferences and expires automatically.
    try:
        with client().pipeline() as pipeline:
            pipeline.set(session_key(user_id), b"{}", ex=settings.agent_session_ttl_seconds)
            if durable := device_profile.get():
                pipeline.set(durable, b"{}", ex=settings.device_memory_ttl_seconds)
            pipeline.execute()
    except RedisError as exc:
        raise SessionUnavailable from exc
