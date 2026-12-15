"""Replay a complete feedback and opt-in lifecycle through the FastAPI chat endpoint."""

from __future__ import annotations

import argparse
import json
import secrets
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from .build_queries import CATALOG
from .feedback_cases import partitions
from .personalization_metrics import dump_rows, load_rows, publish

MODES = ("tab", "profile", "negative", "visual")


def colors(catalog, article):
    counts = Counter(p["color"] for p in catalog.values() if p["subcategory"] == article)
    desired = min(counts, key=lambda c: (counts[c], c))
    other = max((c for c in counts if c != desired), key=lambda c: (counts[c], c))
    return desired, other


def dialogue(client, catalog, article, mode):
    from backend.config import get_settings

    key = secrets.token_hex(32)
    prefix = secrets.token_hex(8)
    turns = {}

    def chat(tab, text):
        headers = {"X-Session-Id": prefix + tab}
        if mode != "tab":
            headers["X-Memory-Key"] = key
        response = client.post(
            "/chat", headers=headers, json={"message": text, "expected_turn": turns.get(tab, 0)}
        )
        response.raise_for_status()
        data = response.json()
        if data["type"] == "context-sync" or key in response.text:
            raise ValueError("Unexpected stale state or key disclosure")
        turns[tab] = data["agent"]["turn"]
        return data

    def page(tab, text):
        answer = chat(tab, text)
        return [str(p["id"]) for p in answer["products"]]

    desired, other = colors(catalog, article)
    label = article.replace("_", " ")
    query = "Show me " + label
    policy = "profile" if mode == "tab" else mode
    with patch.object(get_settings(), "personalization_policy", policy):
        baseline = page("a", query)
        saved = chat("a", f"Remember I prefer {desired} {label}")
        if saved["agent"]["steps"][0]["name"] != "save_preference":
            raise ValueError(f"Unsupported preference for {article}")
        cross = page("b", query)
        why = chat("b", "Why #1")
        explicit = page("b", f"New search for {other} {label}")
        chat("b", "Gift mode")
        gift = page("b", query)
        chat("b", "Select #1")
        chat("b", "Shopping for myself")
        after = chat("b", "Show my preferences")
        chat("b", "Pause memory")
        paused = page("b", query)
        chat("b", "Resume memory")
        restored = page("b", query)
        chat("b", "Dislike #1")
        rejected = page("c", query)
        chat("c", "Forget my preferences")
        cleared = page("d", query)
    return {
        "article": article,
        "mode": mode,
        "turns": sum(turns.values()),
        "before": baseline,
        "cross": cross,
        "explicit": explicit,
        "gift": gift,
        "paused": paused,
        "resumed": restored,
        "disliked": rejected,
        "clear": cleared,
        "reason": ("saved color " + desired) in why["response"],
        "gift_learned": "More like" in after["response"],
    }


def replay(catalog):
    from backend.embeddings import ensure_indexes_loaded

    from .eval_agent import agent_client

    ensure_indexes_loaded(allow_build=False)
    with agent_client("ltr-guarded") as client:
        for article in partitions(catalog)["test"]:
            for mode in MODES:
                yield dialogue(client, catalog, article, mode)


def report(catalog, rows):
    articles = partitions(catalog)["test"]
    if [(r["article"], r["mode"]) for r in rows] != [(a, p) for a in articles for p in MODES]:
        raise ValueError("Missing lifecycle replays")
    results = {m: Counter() for m in MODES}
    for r in rows:
        mode = r["mode"]
        a = r["article"]
        wanted, override = colors(catalog, a)
        for key in ("before", "cross", "explicit", "gift", "paused", "resumed", "disliked", "clear"):
            page = r[key]
            if (
                not page
                or len(page) > 3
                or len(page) != len(set(page))
                or any(catalog[p]["subcategory"] != a for p in page)
            ):
                raise ValueError(f"Invalid {a} {mode} {key} page")
        checks = {
            "preferred": catalog[r["cross"][0]]["color"] == wanted,
            "reason": r["reason"],
            "override": all(catalog[p]["color"] == override for p in r["explicit"]),
            "gift": r["gift"] == r["before"] and not r["gift_learned"],
            "pause": r["paused"] == r["before"] and r["resumed"] == r["cross"],
            "rejection": r["resumed"][0] not in r["disliked"],
            "clear": r["clear"] == r["before"],
        }
        expected = set(checks) if mode != "tab" else {"override", "gift", "pause", "clear"}
        if (
            r["turns"] != 18
            or not all(checks[name] for name in expected)
            or (mode == "tab" and r["cross"] != r["before"])
        ):
            raise ValueError(f"Lifecycle regression in {mode}/{a}: {checks}")
        results[mode].update(checks)
    lines = [
        "# Agent memory · cross-session replay",
        "",
        (
            f"{len(rows)} scripted dialogues across {sum(r['turns'] for r in rows):,} FastAPI chat requests. "
            f"Each of {len(articles)} held-out article types uses four independent conversation IDs per policy. "
            "Tab-only profiles are separate. The other modes use a common random browser key and the same guarded base ranker. "
            "Only product IDs and checks are retained."
        ),
        "",
        (
            "Save the least frequent catalog color for the type, breaking ties alphabetically. Search again in another tab and ask why the first card appeared. "
            "Request a different common color, enter gift mode, select an item and return to personal shopping. Pause and resume. "
            "Dislike the first card, open a third tab, then erase preferences and repeat the original query in a fourth tab."
        ),
        "",
        "| Mode | Saved color first | Reason shown | Override honored | Gift isolated | Pause and resume | Disliked item absent | Clear restores baseline |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode, summary in results.items():
        scores = [
            summary[key]
            for key in ("preferred", "reason", "override", "gift", "pause", "rejection", "clear")
        ]
        lines.append(f"| {mode} | " + " | ".join(f"{n}/{len(articles)}" for n in scores) + " |")
    lines += [
        "",
        (
            "These are contract checks on controlled inputs. Explicit saved colors and recently disliked IDs use deterministic rules. "
            "Use the [ranking ablation](personalization.md) to evaluate inferred preferences on unseen items. "
            "A color can rank first by chance in tab-only mode. No personal data, live users or purchase outcomes enter this replay."
        ),
        "",
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("backend/.artifacts/eval"))
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = args.dir / "memory.jsonl"
    catalog = {str(p["id"]): p for p in json.loads(CATALOG.read_text(encoding="utf-8"))}
    if not args.verify:
        dump_rows(path, replay(catalog))
    publish(path.with_suffix(".md"), report(catalog, load_rows(path)), verify=args.verify)


if __name__ == "__main__":
    main()
