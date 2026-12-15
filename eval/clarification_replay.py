"""Collect paired photo conversations through FastAPI. No gold input on the first turn."""

from __future__ import annotations

import argparse
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from backend import agent, clarification
from backend.config import get_settings

from .agent_photos import compact
from .build_category_edits import AUDIT, EDITS
from .build_queries import CATALOG, ROOT
from .category_benchmark import digest, metadata, write
from .category_report import load_suite
from .eval_agent import agent_client

POLICIES = ("off", "confidence", "margin", "entropy", "learned", "gain", "always")


def inputs(split):
    values = {"split": split, "catalog": digest(CATALOG), "edits": digest(EDITS)}
    if split == "audit":
        values.update(audit=digest(AUDIT), model=digest(get_settings().clarification_model_path))
    return values


def observation(response, turn):
    response.raise_for_status()
    data = response.json()
    meta = data["agent"]
    if meta["turn"] != turn or meta["pending"] or meta["fallback"] or len(meta["steps"]) != 1:
        raise ValueError(f"Inspect turn {turn}: {meta}")
    return {**compact(data), "filters": meta["filters"]}


def correction(first_type, correct):
    return f"Not {first_type.replace('_', ' ')}, {correct.replace('_', ' ')} instead."


def replay(client, q, catalog, split):
    """Branch only on observed errors and simulated replies, never in retrieval or routing."""
    settings = get_settings()
    file = settings.images_dir / (q["external_image_id"] + ".jpg")
    photo = file.read_bytes()

    def start(branch, policy):
        headers = {"X-Session-Id": f"photo-{q['external_image_id']}-{branch}"}
        with patch.object(settings, "clarification_policy", policy):
            response = client.post(
                "/chat-multimodal",
                headers=headers,
                files={"file": ("photo.jpg", photo, "image/jpeg")},
                data={"message": q["query"]},
            )
        response.raise_for_status()
        return headers, response

    def follow(headers, message, turn):
        response = client.post(
            "/chat", headers=headers, json={"message": message, "expected_turn": turn - 1}
        )
        response.raise_for_status()
        return response

    def resolve(headers, body, turn, *, skip=False):
        meta = body["agent"]
        expected = (["search_multimodal"] if turn == 1 else []) + ["ask_clarification"]
        if (
            meta["turn"] != turn
            or meta["pending"] != "category"
            or meta["filters"] != direct["filters"]
            or not meta["visual"]
            or meta["visible_ids"]
            or body["products"]
            or meta["category_options"] != list(evidence.options)
            or [s["name"] for s in meta["steps"]] != expected
        ):
            raise ValueError(f"{q['id']}: invalid clarification state")
        # Recognition among offered options only. Never inject the target as free text.
        answer = (
            f"#{evidence.options.index(correct) + 1}"
            if not skip and correct in evidence.options
            else "Show results anyway"
        )
        return observation(follow(headers, answer, turn + 1), turn + 1)

    with patch.object(clarification, "should_ask", wraps=clarification.should_ask) as decisions:
        headers, initial = start("direct", "off")
    decisions.assert_called_once()
    evidence = decisions.call_args.args[0]
    direct = observation(initial, 1)
    row = {"id": q["id"], "evidence": asdict(evidence), "direct": direct}
    correct = q["constraints"]["subcategory"]
    first = catalog[direct["ids"][0]]["subcategory"]
    if first != correct:
        # Repeat the original request with only the explicit feedback handler removed.
        # Use identical utterances and independent sessions for both responses.
        message = correction(first, correct)
        old_headers, fresh = start("previous", "off")
        if observation(fresh, 1) != direct:
            raise ValueError("The two recovery branches started from different results")
        with patch.object(agent, "feedback_action", return_value=None):
            row["legacy"] = observation(follow(old_headers, message, 2), 2)
        row["recovery"] = observation(follow(headers, message, 2), 2)
    if split != "audit":
        return row

    if first != correct:
        headers, initial = start("negative", "off")
        if observation(initial, 1) != direct:
            raise ValueError("Different initial cards before negative feedback")
        negative = "Wrong category" if int(q["external_image_id"]) % 2 else "品类不对"
        row["negative"] = resolve(headers, follow(headers, negative, 2).json(), 2)

    asked = []
    for policy in POLICIES[1:]:
        headers, result = start(policy, policy)
        body = result.json()
        meta = body["agent"]
        if meta["pending"] != "category":
            if observation(result, 1) != direct:
                raise ValueError(f"{policy}: changed the direct result")
            continue
        asked.append(policy)
        outcome = resolve(headers, body, 1)
        if outcome != row.setdefault("answer", outcome):
            raise ValueError("Same question and answer produced different results across policies")
        if policy == "always":
            # A shopper may decline even a useful question. Verify the alternative
            # on its own session before using it in response-rate sensitivity runs.
            if correct in evidence.options:
                other, prompt = start("skip", policy)
                row["skip"] = resolve(other, prompt.json(), 1, skip=True)
            else:
                row["skip"] = outcome
    row["asked"] = asked
    return row


def collect(queries, catalog, split):
    with (
        agent_client("ltr-guarded") as client,
        patch.object(get_settings(), "visual_category_policy", "adaptive"),
    ):
        for i, query in enumerate(queries, 1):
            yield replay(client, query, catalog, split)
            if i % 50 == 0:
                print(f"{split} {i}/{len(queries)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test", "audit"), required=True)
    parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args()
    catalog, queries = load_suite(args.split)
    header = metadata(args.split, catalog, queries)
    header["inputs"] = inputs(args.split)
    header["source"].update(
        {
            name: digest(ROOT / "backend" / name)
            for name in (
                "agent.py",
                "clarification.py",
                "dialogue.py",
                "feedback.py",
                "planning.py",
                "shopping_language.py",
                "shopping_responses.py",
            )
        }
    )
    path = args.dir / f"clarification-{args.split}.jsonl"
    write(path, header, collect(queries, catalog, args.split))
    print(f"Wrote {len(queries)} paired runs to {path}")


if __name__ == "__main__":
    main()
