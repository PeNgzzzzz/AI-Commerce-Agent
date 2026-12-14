"""Pair picture + edit in one HTTP request with the same edit after an upload."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from backend.config import get_settings
from backend.embeddings import load_catalog

from .build_queries import BENCHMARK, CATALOG, matches_constraints
from .build_unseen import UNSEEN
from .dataset import load_queries, validate_queries
from .eval_agent import agent_client
from .metrics import relevance

RESULTS = Path(__file__).parent / "results"
RANKERS = ("rules", "ltr-guarded")
BASELINE = RESULTS / "agent-photos-before.jsonl"


def cases():
    catalog = {str(p["id"]): p for p in load_catalog()}
    queries = [q for path in (BENCHMARK, UNSEEN) for q in load_queries(path)]
    validate_queries(queries, catalog)
    return catalog, {q["id"]: q for q in queries if q["split"] == "test" and q["mode"] == "multimodal"}


def prompts(q):
    target = q["constraints"]
    edits = {"joint": q["query"], "follow": q["query"]}
    if "max_price" in target:
        amount = target["max_price"]
        edits["short"] = f"At most ${amount}"
        edits["explicit"] = f"Find something similar to the photo I just uploaded for at most ${amount}."
    else:
        edits["short"] = "Try " + target["color"].lower() + " instead"
    return edits


def fingerprint(queries):
    inputs = [(q, prompts(q)) for q in queries.values()]
    digest = hashlib.sha256(CATALOG.read_bytes())
    digest.update(json.dumps(inputs, sort_keys=True).encode())
    return digest.hexdigest()


def compact(response):
    meta = response["agent"]
    return {
        "tool": meta["steps"][0]["name"],
        "visual": meta["visual"],
        "ids": [str(p["id"]) for p in response["products"]],
    }


def run_case(client, q):
    ref = q.get("image_product_id") or q["external_image_id"]
    photo = (get_settings().images_dir / f"{ref}.jpg").read_bytes()
    result = {}
    for variant, text in prompts(q).items():
        headers = {"X-Session-Id": f"{q['id']}-{variant}"}
        response = client.post(
            "/chat-multimodal",
            headers=headers,
            files={"file": ("sample.jpg", photo, "image/jpeg")},
            data={"message": text if variant == "joint" else ""},
        )
        response.raise_for_status()
        if variant != "joint":
            initial = response.json()["agent"]
            if not initial["visual"] or initial["turn"] != 1:
                raise ValueError("Upload did not establish a new photo session")
            response = client.post("/chat", headers=headers, json={"message": text, "expected_turn": 1})
            response.raise_for_status()
        result[variant] = compact(response.json())
    return result


def write_records(path, queries, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial")
    with partial.open("w", encoding="utf-8") as out:
        print(json.dumps({"inputs_sha256": fingerprint(queries)}), file=out)
        for row in records:
            print(json.dumps(row, separators=(",", ":")), file=out)
    partial.replace(path)


def collect(queries, *, category_policy="legacy"):
    for ranker in RANKERS:
        # This planner comparison predates the adaptive visual reranker.
        with (
            patch.object(get_settings(), "visual_category_policy", category_policy),
            agent_client(ranker) as client,
        ):
            for q in queries.values():
                yield {"ranker": ranker, "id": q["id"], **run_case(client, q)}


def read_records(path, queries):
    header, *rows = load_queries(path)
    if header.get("inputs_sha256") != fingerprint(queries):
        raise ValueError("Catalog, photo queries or edits changed")
    expected = [(r, qid) for r in RANKERS for qid in queries]
    if [(row["ranker"], row["id"]) for row in rows] != expected:
        raise ValueError("Expected one ordered record per ranker and photo case")
    for row in rows:
        q = queries[row["id"]]
        if set(row) != {"ranker", "id", *prompts(q)}:
            raise ValueError(f"Unpaired edits: {q['id']}")
    return rows


def score(rows, catalog, queries, *, baseline=None):
    totals = {}
    for index, row in enumerate(rows):
        q = queries[row["id"]]
        truth = set(relevance(q))
        explicit = {k: v for k, v in q["constraints"].items() if k != "subcategory"}
        for variant in prompts(q):
            output = row[variant]
            ids = output["ids"]
            if len(ids) > 3 or len(ids) != len(set(ids)) or set(ids) - catalog.keys():
                raise ValueError(f"Invalid cards: {q['id']}")
            c = totals.setdefault((row["ranker"], variant), Counter())
            c["n"] += 1
            hit = bool(truth.intersection(ids))
            c["hit"] += hit
            c["first"] += bool(ids) and ids[0] in truth
            c["strict"] += bool(ids) and set(ids) <= truth
            c["clarify"] += output["tool"] == "ask_clarification"
            c["route"] += output["visual"] and output["tool"] == (
                "search_multimodal" if variant == "joint" else "refine_search"
            )
            c["same"] += ids == row["joint"]["ids"]
            c["cards"] += len(ids)
            c["other"] += sum(catalog[i]["subcategory"] != q["constraints"]["subcategory"] for i in ids)
            c["violations"] += sum(not matches_constraints(catalog[i], explicit) for i in ids)
            if baseline is not None:
                old = baseline[index][variant]
                old_hit = bool(truth.intersection(old["ids"]))
                c["unchanged"] += output == old
                c["gained"] += hit and not old_hit
                c["lost"] += old_hit and not hit
                if q.get("external_image_id"):
                    c["external"] += 1
                    c["external_before"] += old_hit
                    c["external_after"] += hit
    return totals


def followup_groups(rows, catalog, queries):
    groups = {}
    for row in rows:
        q = queries[row["id"]]
        source = "out of index" if q.get("external_image_id") else "catalog"
        edit = "price" if "max_price" in q["constraints"] else "color"
        for group in (source, edit):
            groups.setdefault(group, []).append(row)
    return {name: score(group, catalog, queries) for name, group in groups.items()}


def report(before, after, groups, baseline_url):
    lines = [
        "# Photo editing through the shopping API",
        "",
        (
            "Each cell compares commit `4177e89` with the revised local planner. The same CLIP indexes, "
            "ranker and image files were used. Each variant starts a fresh session."
        ),
        "",
        "| Ranker | Edit | Cases | Expected route | Asked again | Hit@3 | All returned cards relevant | Wrong type / cards |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for (ranker, variant), current in after.items():
        old = before[ranker, variant]
        changes = [f"{old[k]} → {current[k]}" for k in ("route", "clarify", "hit", "strict")]
        lines.append(
            f"| {ranker} | {variant} | {current['n']} | "
            + " | ".join(changes)
            + f" | {old['other']}/{old['cards']} → {current['other']}/{current['cards']} |"
        )
    lines += [
        "",
        (
            "Joint sends the photo and the original query together. Follow sends the identical words "
            "after an image-only upload. Short uses only the requested color or price. Explicit names "
            "the uploaded photo in a single budget template. The explicit rows reuse the 21 budget cases."
        ),
        "",
        (
            "A hit needs one relevant card. The stricter metric needs at least one card and no irrelevant cards. "
            "A clarification scores zero for immediate retrieval. The expected route retains a visual reference "
            "and runs search_multimodal (joint) or refine_search (other variants)."
        ),
        "",
        (
            "The evaluation uses 63 existing test edits as regression cases, including 21 out-of-index photos. "
            "Uploads carry no catalog ID. The offline ranker comparison excludes known references. "
            "Metadata judgments and simulated prices do not measure shopper outcomes."
        ),
        "",
    ]
    lines += [
        "## Paired follow-up results",
        "",
        "| Ranker | Gained hits | Lost hits | Out-of-index Hit@3 | Same joint/follow order | Explicit color or price violations |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for ranker in RANKERS:
        follow = after[ranker, "follow"]
        lines.append(
            f"| {ranker} | {follow['gained']} | {follow['lost']} | "
            f"{follow['external_before']}/{follow['external']} → {follow['external_after']}/{follow['external']} | "
            f"{follow['same']}/{follow['n']} | {follow['violations']}/{follow['cards']} |"
        )
    lines.append("")
    for ranker in RANKERS:
        joint, short = after[ranker, "joint"], after[ranker, "short"]
        lines.append(
            f"- {ranker} retained the original route and ordered cards on {joint['unchanged']}/{joint['n']} "
            f"joint requests and {short['unchanged']}/{short['n']} short edits."
        )
    lines += [
        "",
        "## Revised follow-ups by photo source and edit",
        "",
        "Each edit contributes to one source row and one edit row per ranker.",
        "",
        "| Ranker | Group | Hit@1 | Hit@3 | All returned cards relevant | Wrong type / cards |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for ranker in RANKERS:
        for name in ("catalog", "out of index", "color", "price"):
            c = groups[name][ranker, "follow"]
            lines.append(
                f"| {ranker} | {name} | {c['first']}/{c['n']} | {c['hit']}/{c['n']} | "
                f"{c['strict']}/{c['n']} | {c['other']}/{c['cards']} |"
            )
    lines += [
        "",
        f"[Original responses]({baseline_url}) · [Revised responses](agent-photos.jsonl)",
    ]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    catalog, queries = cases()
    path, summary = args.dir / "agent-photos.jsonl", args.dir / "agent-photos.md"
    if not args.verify:
        write_records(path, queries, collect(queries))
    baseline = read_records(BASELINE, queries)
    before = score(baseline, catalog, queries)
    rows = read_records(path, queries)
    after = score(rows, catalog, queries, baseline=baseline)
    groups = followup_groups(rows, catalog, queries)
    content = report(before, after, groups, Path(os.path.relpath(BASELINE, args.dir)).as_posix())
    if args.verify:
        if summary.read_text(encoding="utf-8") != content:
            raise SystemExit("Photo report does not match saved responses")
    else:
        summary.write_text(content, encoding="utf-8")
    print(content)
    if any(
        c["route"] != c["n"]
        or c["violations"]
        or (variant == "follow" and c["same"] != c["n"])
        or (variant in {"joint", "short"} and c["unchanged"] != c["n"])
        for (_, variant), c in after.items()
    ):
        raise SystemExit("Inspect photo routing, filters, parity or changes to joint and short requests")


if __name__ == "__main__":
    main()
