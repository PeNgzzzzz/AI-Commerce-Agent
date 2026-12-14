"""Extra training queries. Sample only development articles and exclude every benchmark photo."""

from __future__ import annotations

import csv
from collections import defaultdict

from backend.prepare_kaggle_catalog import (
    normalize_gender,
    normalize_label,
    title_or_none,
)

from .build_queries import stable_id
from .build_unseen import UNSEEN, pixel_digest
from .dataset import load_queries


def training_photos(catalog, development, dataset):
    if any(q["split"] != "dev" for q in development):
        raise ValueError("Training photos may only target development articles")
    articles = {q["expected_subcategories"][0] for q in development}
    held = load_queries(UNSEEN)
    forbidden = set(catalog) | {q["external_image_id"] for q in held}
    pixels = {q["pixels_sha256"] for q in held}
    products = defaultdict(list)
    for p in catalog.values():
        pixels.add(pixel_digest(dataset / p["image_path"]))
        products[p["subcategory"]].append(p)
    raw = defaultdict(list)
    with (dataset / "styles.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            sub = normalize_label(row["articleType"])
            if sub in articles and row["id"].isdigit() and row["id"] not in forbidden:
                raw[sub].append(row)
    cases = []
    for sub in sorted(articles):
        group = products[sub]
        count = 0
        for row in sorted(raw[sub], key=lambda r: stable_id("train:" + r["id"])):
            path = dataset / "images" / (row["id"] + ".jpg")
            if not path.is_file():
                continue
            digest = pixel_digest(path)
            if digest in pixels:
                continue
            pixels.add(digest)
            color = title_or_none(row["baseColour"])
            gender = normalize_gender(row["gender"])
            task = ("similar", "color", "similar", "budget")[count % 4]
            q = {
                "id": f"train.{sub}.{row['id']}",
                "split": "dev",
                "mode": "image" if task == "similar" else "multimodal",
                "task": "train-" + task,
                "external_image_id": row["id"],
                "pixels_sha256": digest,
                "expected_categories": [group[0]["category"]],
                "expected_subcategories": [sub],
            }
            if task == "similar":
                q["relevance"] = {
                    p["id"]: 1 + int(p["color"] == color and p["gender"] == gender) for p in group
                }
            elif task == "color":
                choices = {p["color"] for p in group} - {color, "Na"}
                if not choices:
                    continue
                target = min(choices, key=lambda c: stable_id(row["id"] + c))
                q["query"] = f"Something similar in {target.lower()} please."
                q["relevance"] = {p["id"]: 1 for p in group if p["color"] == target}
            else:
                prices = sorted(p["price"] for p in group)
                budget = prices[len(group) // 3]
                q["query"] = f"Find something similar for at most ${budget:g}."
                q["relevance"] = {p["id"]: 1 for p in group if p["price"] <= budget}
            cases.append(q)
            count += 1
            if count == 12:
                break
    return cases
