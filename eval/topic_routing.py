"""Audit target recognition against a shopping list with the same history."""

import argparse
import json
from datetime import datetime
from pathlib import Path

from backend.embeddings import load_catalog

from .context_policy_report import ProgramExpected, contrasts, grouped_delta
from .context_protocol import (
    ARTIFACT,
    BASELINES,
    RETENTION,
    STUDIES,
    TOPICS,
    signatures,
)
from .context_study import packed, read, run
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .transfer_report import replay


class RoutingExpected(ProgramExpected):
    def score(self, case, result, catalog):
        if "items" not in case:
            return super().score(case, result, catalog)
        # As for any fresh search, the displayed IDs must match the returned cards.
        self.visible = [str(p["id"]) for p in result["products"]]
        observed = super().score(case, result, catalog)
        products = [catalog[pid] for pid in self.visible if pid in catalog]
        observed["checks"]["basket"] = (
            [p["subcategory"] for p in products] == case["items"]
            and all(p["inventory_status"] == "in_stock" for p in products)
            and sum(p["price"] for p in products) <= case["total_cap"]
            and all(s["status"] == "ok" for s in result["agent"]["steps"])
        )
        return observed


def report(directory, protocol, current=TOPICS):
    cases = expand(load_queries(current.routing))
    catalog = {str(p["id"]): p for p in load_catalog()}
    scores = []
    rows = []
    shared = {}
    if current.retention:
        title = "# One product or three?"
        intro = (
            "Both endings mention the same three categories in the same order. One asks for a single new or saved "
            "search. The other asks for one item of each type within a total budget. Every target position has "
            "two new searches and two returns, each with four bilingual variants. These 96 sessions are separate "
            "from the [main evaluation](scores.md)."
        )
        families = ("first", "middle", "last", "bundle")
        columns = ["First", "Middle", "Last", "All three"]
        types, count = "three", "twelve"
        note = "The column for each position measures all steps through the requested search."
    else:
        title = "# One product or two?"
        intro = (
            "Each pair starts with the same search. The follow-up names both categories either to transfer "
            "a filter to one new category or to request both items within a shared budget. These 64 sessions "
            "are separate from the [main evaluation](scores.md)."
        )
        families = ("transfer", "bundle")
        columns = ["Transfer", "Two items"]
        types, count = "two", "eight"
        note = "The previous service could invoke its list solver before Qwen."
    baseline = current.arms[1]
    for arm, study in ((baseline, BASELINES[baseline]), ("context", current)):
        meta, *records = read(directory, arm)
        if (
            meta["arm"] != "qwen"
            or meta["variant"] != arm
            or meta["task_sha256"] != protocol["routing_sha256"]
        ):
            raise ValueError("Changed routing input or arm")
        if directory.resolve() == (current.archive / "routing").resolve():
            frozen = json.loads(study.protocol.read_text())
            if (
                meta["planner_sha256"] != frozen["planner_sha256"]
                or meta["study_sha256"] != protocol["study_sha256"]["context_study.py"]
                or datetime.fromisoformat(meta["started"])
                <= datetime.fromisoformat(protocol["tasks_frozen_utc"])
            ):
                raise ValueError("Unexpected version or start time for routing controls")
        for field in (
            "ranker_sha256",
            "catalog_sha256",
            "model",
            "revision",
            "engine",
            "profile",
            "clip",
            "runner_sha256",
            "scorer_sha256",
            "readout_sha256",
            "python",
            "threads",
            "torch",
            "transformers",
        ):
            if shared.setdefault(field, meta[field]) != meta[field]:
                raise ValueError(f"Unmatched routing control {field}")
        episodes = replay("qwen", cases, records, catalog, expectation=RoutingExpected)
        scores.append(episodes)
        pairs = contrasts(episodes, current.routing)
        if current.retention:
            for a, b in pairs:
                if [r["response"] for r in a.rows[:-1]] != [r["response"] for r in b.rows[:-1]]:
                    raise ValueError("Expected identical responses before the two endings")
        counts = [fraction([e for e in episodes if e.case["family"] == family]) for family in families]
        rows.append(
            [
                study.name,
                *counts,
                f"{sum(all(e.passed for e in pair) for pair in pairs)}/{len(pairs)}",
                f"{sum(bool(e.rows[-1]['calls']) for e in episodes)}/{len(episodes)}",
            ]
        )
    changes = grouped_delta(*scores, current.routing)
    failures = [
        [
            e.case["id"],
            e.case["task"],
            e.case["language"],
            e.case["wording"],
            next(r["turn"] for r in e.rows if not r["passed"]),
            " ".join(s["name"] for s in e.rows[-1]["response"]["agent"]["steps"]),
        ]
        for e in scores[1]
        if not e.passed
    ]
    return (
        "\n\n".join(
            [
                title,
                intro,
                table(["Version", *columns, "Both correct", "Final Qwen calls"], rows),
                (
                    "A pass requires the full setup, exact tools, visible IDs, filters and catalog facts. For a list "
                    f"we also check the {types} types in order, stock and total cost against the stated cap. The count of "
                    f"pairs keeps language and wording fixed. {note}"
                ),
                (
                    f"The current service gained {changes[1]} sessions and lost {changes[2]}. The paired change was "
                    f"{changes[-2]} pp (95% interval {changes[-1]} pp, resampling {count} pairs of goals)."
                ),
                "## Missed sessions on the current version",
                table(["Session", "Goal", "Language", "Wording", "First miss", "Final actions"], failures)
                if failures
                else "All sessions passed.",
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--retention", action="store_true")
    args = parser.parse_args()
    study = RETENTION if args.retention else TOPICS
    root = args.dir or (study.archive if args.verify else ARTIFACT.with_name(study.name))
    target = root / "routing"
    archive = root.resolve() == study.archive.resolve()
    protocol = json.loads(study.protocol.read_text())
    if sha(study.routing) != protocol["routing_sha256"]:
        raise ValueError("Changed routing sample")
    if not archive and any(root.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES):
        raise ValueError("Write replays outside published studies")
    if not args.verify:
        if archive and any(protocol[k] != v for k, v in signatures(study).items()):
            raise ValueError("Published results require the frozen version")
        for arm in (study.arms[1], "context"):
            if archive and packed(target, arm).exists():
                raise ValueError("Published routing records cannot be overwritten")
            run(target, arm, study.routing)
    result = report(target, protocol, study)
    path = root / "routing.md"
    if args.verify:
        if path.read_text() != result:
            raise ValueError("Routing report disagrees with the recorded sessions")
    else:
        path.write_text(result)
    print(result)


if __name__ == "__main__":
    main()
