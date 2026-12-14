"""Check first-turn ranking parity and two-turn edits from the existing text benchmark."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from backend.embeddings import load_catalog
from backend.retrieval import get_lexical_index, retrieve_products

from .build_queries import BENCHMARK
from .dataset import load_queries, validate_queries
from .eval_agent import agent_client

EDIT_TASKS = {"budget", "color", "exclude", "stock", "no-match"}


def split_request(text: str) -> tuple[str, str]:
    """Move the article to turn one. Only the query text is available here."""
    match = get_lexical_index().vocabulary.article_pattern.search(text.lower().replace("t-shirt", "t shirt"))
    if not match:
        raise ValueError(f"No article to split in {text}")
    return "Show me " + match[0], text[: match.start()] + "ones" + text[match.end() :]


def chat(client, user: str, message: str) -> tuple[str, list[str]]:
    response = client.post("/chat", headers={"X-Session-Id": user}, json={"message": message})
    response.raise_for_status()
    output = response.json()
    return output["agent"]["steps"][0]["name"], [p["id"] for p in output["products"]]


def run(profile: str) -> list[dict]:
    dataset = load_queries(BENCHMARK)
    validate_queries(dataset, {str(p["id"]): p for p in load_catalog()})
    strategy = "bm25-rules" if profile == "lexical" else "default"
    rows = []
    with agent_client(profile, personalize=False) as client:
        for n, case in enumerate(dataset):
            if case["mode"] != "text":
                continue
            text = case["query"]
            direct = [p["id"] for p in retrieve_products(query=text, strategy=strategy, top_k=3)]
            action, actual = chat(client, f"single-{n}", text)
            row = {
                "id": case["id"],
                "split": case["split"],
                "direct": direct,
                "chat": actual,
                "search": action == "search_products",
                "identical": actual == direct,
            }
            if case.get("expect_empty"):
                row["empty"] = not actual
            elif profile != "ltr-guarded" or case["split"] == "test":
                # The development articles were used for training. Check wiring only there.
                row["hit"] = bool(set(actual).intersection(case["relevance"]))
            if case["task"] in EDIT_TASKS:
                start, edit = split_request(text)
                initial, options = chat(client, f"pair-{n}", start)
                follow, updated = chat(client, f"pair-{n}", edit)
                valid = (
                    not updated
                    if case.get("expect_empty")
                    else bool(updated) and set(updated).issubset(case["relevance"])
                )
                row.update(
                    requests=[start, edit],
                    edited=updated,
                    passed=bool(
                        initial == "search_products" and options and follow == "refine_search" and valid
                    ),
                )
            rows.append(row)
    return rows


def fraction(rows, key):
    values = [r[key] for r in rows if key in r]
    return f"{sum(values)}/{len(values)}" if values else "n/a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=("lexical", "rules", "ltr-guarded"), default="rules")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = run(args.profile)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    for split in ("dev", "test"):
        group = [r for r in rows if r["split"] == split]
        print(
            args.profile,
            split,
            {
                "search tool": fraction(group, "search"),
                "identical top 3": fraction(group, "identical"),
                "Hit@3": fraction(group, "hit"),
                "no matches": fraction(group, "empty"),
                "two-turn edits": fraction(group, "passed"),
            },
        )
    differences = [
        r["id"] for r in rows if not r["identical"] or not r["search"] or not r.get("passed", True)
    ]
    if differences:
        raise SystemExit(f"Inspect {len(differences)} cases in {args.output} including {differences[:8]}")


if __name__ == "__main__":
    main()
