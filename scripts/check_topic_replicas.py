"""Check whether two Qwen workers reproduce the longest archived dialogues with a one-turn transcript."""

import argparse
import json
import os
from uuid import uuid4

from backend import dialogue
from backend.agent import before_planning
from backend.context_policy import Context
from backend.retrieval import get_lexical_index
from backend.shopping_language import Request
from eval import binding_protocol as study
from eval import reopen_protocol as latest
from eval.branch_replay import unfold
from eval.context_protocol import RETENTION
from eval.context_study import context_digest, read, session_snapshot
from eval.dataset import load_queries
from eval.generalization import expand, sha
from eval.interruption_protocol import PROTOCOL
from eval.planner_benchmark import compact, planner_digest
from eval.revisits import PROTOCOL as REVISIT_PROTOCOL
from eval.service import local_api


def long_sessions(
    *, novel=False, interruptions=False, returns=False, revisits=False, bindings=False, reopens=False
):
    protocol = json.loads(latest.PROTOCOL.read_text())
    parent = json.loads(PROTOCOL.read_text())
    if (
        protocol["parent"] != sha(PROTOCOL)
        or protocol["revisit"] != sha(REVISIT_PROTOCOL)
        or protocol["bindings"] != sha(study.PROTOCOL)
    ):
        raise ValueError("Incorrect earlier studies")
    earlier = json.loads(RETENTION.protocol.read_text())
    counts = {
        "main": earlier["topic_goals"]["12+ turns"] * 4,
        "pairs": 68,
        "targets": 48,
        "sources": 32,
        "filters": 192,
    }
    if novel:
        counts = {"triples": 192}
    elif interruptions:
        counts = {"interruptions": 192, "budgets": 192}
    elif returns:
        counts = {
            "returns": parent["episodes"] // 2,
            "prices": parent["price_episodes"],
            "ranks": parent["rank_episodes"],
            "distance": parent["distance_episodes"],
        }
    elif revisits:
        counts = {"revisits": json.loads(REVISIT_PROTOCOL.read_text())["episodes"]}
    samples = [
        (latest.ARCHIVE / "replay" / key, study.REPLAYS[key][0], protocol["replays"][key], count)
        for key, count in counts.items()
    ]
    if bindings:
        size = json.loads(study.PROTOCOL.read_text())["episodes"] // 2
        samples = [(latest.ARCHIVE / "replay/bindings", study.TASKS, protocol["replays"]["bindings"], size)]
    if reopens:
        samples = [(latest.ARCHIVE, latest.TASKS, protocol["task_sha256"], protocol["episodes"] // 2)]
    digest = planner_digest()
    for folder, path, key, count in samples:
        meta, *rows = read(folder, "context")
        if (
            sha(path) != key
            or meta["task_sha256"] != key
            or meta["planner_sha256"] != protocol["planner_sha256"]
            or meta["planner_sha256"] != digest
            or meta["context_sha256"] != protocol["context_sha256"]
            or meta["variant"] != "context"
        ):
            raise ValueError(f"Expected the published requests and planner for {path.name}")
        all_cases = expand(load_queries(path))
        if bindings or reopens:
            rows = list(unfold(all_cases, rows))
        cases = [c for c in all_cases if len(c["turns"]) >= 12]
        if len(cases) != count:
            raise ValueError(f"Missing long dialogues for {path.name}")
        yield from interleave(cases, rows)


def interleave(cases, rows):
    expected = {(row["episode"], row["turn"]): row for row in rows}
    if len(expected) != len(rows):
        raise ValueError("Duplicate archived turns")
    # Reverse session order and interleave all shoppers, keeping each one's turns in order.
    sessions = [(case, uuid4().hex) for case in reversed(cases)]
    for index in range(max(len(c["turns"]) for c in cases)):
        for offset, (case, session) in enumerate(sessions):
            if index < len(case["turns"]):
                turn = case["turns"][index]
                yield session, (offset + index) % 2, turn["say"], expected[case["id"], index + 1]


def check_turn(client, session, text, expected):
    n = expected["turn"]
    key = f"{expected['episode']}, turn {n}"
    before = dialogue.recall(session)
    if before.turn != n - 1 or len(before.history) > 2:
        raise AssertionError(f"{key} has a stale turn or an oversized transcript")
    # The archive observes the model boundary after an explicit reset or gift
    # transition, whereas recall() observes the session before the user spoke.
    req = Request.parse(
        text,
        get_lexical_index().vocabulary,
        len(before.visible),
        before.pending,
        before.compared,
        interpret=False,
    )
    before = before_planning(before, req, model_led=True)
    if (history := expected["history"]) and (
        history["actual"] != context_digest(Context.observe(before))
        or history["session"] != session_snapshot(before)
    ):
        raise AssertionError(f"{key} has different decision state")
    response = client.post(
        "/chat",
        headers={dialogue.settings.session_header_key: session},
        json={"message": text, "expected_turn": n - 1},
    )
    response.raise_for_status()
    result = response.json()
    agent = result["agent"]
    if (
        agent["turn"] != n
        or agent["planner"] != expected["origin"]
        or agent.get("plan") != expected["plan"]
        or compact(result) != expected["response"]
    ):
        raise AssertionError(f"{key} differs from the archived decision or its execution")


def replay(clients, turns):
    # Later cohorts can take longer than the normal idle timeout. Verify each
    # final commit while that shopper is still active, without extending TTL.
    last = {session: i for i, (session, *_) in enumerate(turns, 1)}
    for index, (session, worker, text, expected) in enumerate(turns, 1):
        check_turn(clients[worker], session, text, expected)
        if index == last[session]:
            state = dialogue.recall(session)
            agent = expected["response"]["agent"]
            if (
                state.turn != expected["turn"]
                or len(state.history) > 2
                or state.public_filters() != agent["filters"]
                or [str(p["id"]) for p in state.visible] != agent["visible_ids"]
                or state.pending != agent["pending"]
                or state.focus != agent["focus"]
                or list(state.compared) != agent["compared"]
            ):
                raise AssertionError(f"Final Redis state mismatch in {expected['episode']}")
        if index % 100 == 0:
            print(f"Checked {index}/{len(turns)} turns", flush=True)
    print(f"Matched {len(turns)} archived turns across {len(last)} interleaved sessions")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--interruptions", action="store_true", help="Replay the earlier 13- and 15-turn dialogues"
    )
    mode.add_argument("--returns", action="store_true", help="Replay the revised 16- and 40-turn dialogues")
    mode.add_argument(
        "--revisits", action="store_true", help="Replay the 22-turn return and eviction tests"
    )
    mode.add_argument("--triples", action="store_true", help="Replay only the held-out triples")
    mode.add_argument("--bindings", action="store_true", help="Replay the 22-turn swapped histories")
    mode.add_argument("--reopens", action="store_true", help="Replay the 29-turn reopening histories")
    args = parser.parse_args()
    url = os.getenv("TEST_REDIS_URL", "")
    if (
        not url.startswith("unix://")
        or dialogue.settings.session_backend != "redis"
        or dialogue.settings.redis_url.get_secret_value() != url
    ):
        raise RuntimeError("Use make check-topic-replicas with a private test socket")
    os.environ.update(
        LOCAL_PLANNER="qwen", PLANNER_ROUTING="model", MEMORY_TURN_LIMIT="1", CLARIFICATION_POLICY="off"
    )
    turns = list(
        long_sessions(
            novel=args.triples,
            interruptions=args.interruptions,
            returns=args.returns,
            revisits=args.revisits,
            bindings=args.bindings,
            reopens=args.reopens,
        )
    )
    with (
        local_api(ranker="ltr-guarded", shared=True, cache_size=0) as first,
        local_api(ranker="ltr-guarded", shared=True, cache_size=0) as second,
    ):
        replay((first, second), turns)


if __name__ == "__main__":
    main()
