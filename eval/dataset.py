"""Fail early on stale judgments, split leakage or invalid reference products."""

from __future__ import annotations

import json
from pathlib import Path

from .build_queries import matches_constraints
from .metrics import excluded_id, relevance


def load_queries(path: Path) -> list[dict]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{number}: {exc}") from exc
    if not rows:
        raise ValueError(f"No queries in {path}")
    return rows


def validate_queries(queries: list[dict], catalog: dict[str, dict]) -> None:
    seen_ids = set()
    seen_external = set()
    ownership = {}
    articles = {}
    for q in queries:
        name = q.get("id")
        if not name or name in seen_ids:
            raise ValueError(f"Missing or duplicate query ID: {name}")
        seen_ids.add(name)
        mode = q.get("mode")
        split = q.get("split", "legacy")
        if mode not in {"text", "image", "multimodal"} or split not in {"dev", "test", "legacy"}:
            raise ValueError(f"{name}: unknown mode or split")
        if mode != "image" and not q.get("query", "").strip():
            raise ValueError(f"{name}: missing query")
        ref = q.get("image_product_id")
        external = q.get("external_image_id")
        if external is not None:
            if (
                not isinstance(external, str)
                or not external.isdigit()
                or ref is not None
                or external in catalog
                or external in seen_external
                or not q.get("pixels_sha256")
            ):
                raise ValueError(f"{name}: invalid or repeated external photo")
            seen_external.add(external)
        if (ref is None and external is None) != (mode == "text"):
            raise ValueError(f"{name}: wrong reference for {mode}")
        if q.get("task") == "exact" and (mode != "image" or set(relevance(q)) != {str(ref)}):
            raise ValueError(f"{name}: exact lookup must have only the source as a positive")
        if excluded_id(q) in q.get("relevance", {}):
            raise ValueError(f"{name}: reference cannot be a positive for alternatives")
        grades = relevance(q)
        if bool(grades) == bool(q.get("expect_empty")):
            raise ValueError(f"{name}: mismatch between grades and no-match annotation")
        if any(type(g) is not int or not 1 <= g <= 3 for g in grades.values()):
            raise ValueError(f"{name}: relevance grades must be integers from 1 to 3")
        negatives = set(q.get("negative_product_ids", []))
        if negatives & grades.keys() or excluded_id(q) in negatives:
            raise ValueError(f"{name}: invalid hard negatives")
        products = set(grades) | negatives
        if ref is not None:
            products.add(str(ref))
        if products - catalog.keys():
            raise ValueError(f"{name}: products not in catalog: {sorted(products - catalog.keys())[:5]}")
        if q.get("constraints"):
            expected = {
                pid
                for pid, product in catalog.items()
                if pid != excluded_id(q) and matches_constraints(product, q["constraints"])
            }
            if set(grades) != expected:
                raise ValueError(f"{name}: annotations do not match catalog constraints")
        if split != "legacy":
            for pid in products:
                if ownership.setdefault(pid, split) != split:
                    raise ValueError(f"{name}: product {pid} occurs in both splits")
            for article in q.get("expected_subcategories", []):
                if articles.setdefault(article, split) != split:
                    raise ValueError(f"{name}: subcategory {article} occurs in both splits")
