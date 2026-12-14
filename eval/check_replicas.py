"""Alternate real API processes within each scripted dialogue and check every response."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from uuid import uuid4

from backend.embeddings import load_catalog

from .eval_agent import CASES, Expected, post_turn, summarize
from .service import local_api


def replay(clients, *, include_visual: bool = True) -> list[dict]:
    catalog = {str(p["id"]): p for p in load_catalog()}
    rows = []
    for line in CASES.read_text(encoding="utf-8").splitlines():
        episode = json.loads(line)
        if episode.get("visual") and not include_visual:
            continue
        contexts = defaultdict(Expected)
        sessions = defaultdict(lambda: uuid4().hex)
        turns = defaultdict(int)
        for number, case in enumerate(episode["turns"], 1):
            user = sessions[case.get("user", "a")]
            replica = turns[user] % len(clients)
            row = post_turn(clients[replica], user, case, contexts[user], catalog)
            turns[user] += 1
            rows.append({"episode": episode["id"], "turn": number, "replica": replica, **row})
        for user, turn in turns.items():
            headers = {"X-Session-Id": user}
            clients[turn % 2].post("/reset-memory", headers=headers).raise_for_status()
            # Ask the other process with the previous turn. Clearing must be observable immediately.
            sync = clients[(turn + 1) % 2].post(
                "/chat", headers=headers, json={"message": "the first one", "expected_turn": turn}
            )
            sync.raise_for_status()
            data = sync.json()
            if data["type"] != "context-sync" or data["agent"]["turn"] or data["products"]:
                raise AssertionError(f"Failed to clear {episode['id']} across replicas")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranker", choices=("rules", "ltr-guarded"), default="rules")
    parser.add_argument("--output", required=True, type=Path)
    options = parser.parse_args()
    with (
        local_api(ranker=options.ranker, shared=True) as first,
        local_api(ranker=options.ranker, shared=True) as second,
    ):
        rows = replay((first, second))
    summary = summarize(rows)
    print(options.ranker, summary)
    result = {"ranker": options.ranker, "summary": summary, "rows": rows}
    options.output.parent.mkdir(parents=True, exist_ok=True)
    options.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    if not rows or not all(all(row["checks"].values()) for row in rows):
        raise SystemExit("Cross-replica dialogue checks failed.")


if __name__ == "__main__":
    main()
