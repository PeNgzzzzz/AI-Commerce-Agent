"""Score distinct shopping conversations, without shared prefixes or translated copies."""

from __future__ import annotations

import argparse
import ast
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime
from itertools import chain
from pathlib import Path

from backend.constraints import CatalogVocabulary
from backend.embeddings import load_catalog
from eval import reopen_protocol as study
from eval.context_policy_report import ProgramExpected
from eval.context_protocol import normalized, topic_groups
from eval.context_study import packed, read, write
from eval.dataset import load_queries
from eval.eval_agent import eligible
from eval.generalization import expand, sha
from eval.interruption_protocol import check_script, wording_mask
from eval.transfer_report import replay
from eval.transfer_snapshot import replay_module

DETOURS = Path(__file__).resolve().with_name("detour_tasks.jsonl")
TASKS = DETOURS.with_name("navigation_tasks.jsonl")
ARCHIVE = TASKS.parent / "results" / "navigation"
PARSERS = {"parser": "boundaries", "positions": "switches"}
VERSIONS = ("boundaries", "switches", *PARSERS, "navigation")
LANGUAGES = {"en": 6, "zh": 6, "mixed": 4}
LENGTHS = ((5, 8), (10, 15), (23, 31))
FIELDS = (
    "profile",
    "revision",
    "planner_sha256",
    "runner_sha256",
    "scorer_sha256",
    "readout_sha256",
    "catalog_sha256",
)


def protocol(version):
    path = study.ARCHIVE.parent / version / "protocol.json"
    return json.loads(path.read_bytes())


def inventory_step(turn):
    """Expose the comparison positions to the stock check only, including after a search."""
    actions = turn["tools"].split()
    if "choose_product" in actions:
        if "select" in turn:
            raise ValueError(
                "Use among for the comparison candidates and let the catalog decide the winner"
            )
        if "compare_products" in actions:
            if actions.index("compare_products") > actions.index("choose_product") or not turn.get("among"):
                raise ValueError("A comparison must precede the choice and specify candidates in among")
            return {**turn, "select": turn["among"]}
    return turn


def validate(cases, products):
    total = len(LENGTHS) * sum(LANGUAGES.values())
    if len(cases) != total or len({c["id"] for c in cases}) != total:
        raise ValueError(f"Expected {total} independent conversations")
    inventory = {}
    for case in cases:
        if not case["id"].isascii() or not case["id"].replace("-", "").isalnum():
            raise ValueError("Invalid HTTP session ID")
        inventory[case["id"]] = [inventory_step(t) for t in case["turns"]]
    for lo, hi in LENGTHS:
        if Counter(c["language"] for c in cases if lo <= len(c["turns"]) <= hi) != LANGUAGES:
            raise ValueError(f"Wrong language mix in sessions of length {lo} to {hi}")
    for case in cases:
        turns = case["turns"]
        if "Return to a category" not in topic_groups(turns):
            raise ValueError("Missing return to a category")
        # The inventory check needs both compared positions, not the computed winner.
        if not turns or "filters" not in turns[0]:
            raise ValueError("Missing first search")
        steps = inventory[case["id"]]
        check_script({"setup": steps[:-1], "probe": steps[-1]}, products)
        for i, t in enumerate(turns):
            if "filters" in t:
                active = t["filters"]
                needed = 3
            if t["tools"].split()[0] == "show_more":
                needed += 3
                if sum(eligible(p, active) for p in products) < needed:
                    raise ValueError(f"Insufficient inventory for page at {case['id']}/{i + 1}")


def novelty(cases, products, *, extra=()):
    """Use the main study's exclusion set, plus every request in that study."""
    from eval import (
        direction_examples,
        followup_contrasts,
        reference_contrasts,
        request_examples,
        source_examples,
        switch_examples,
        transition_examples,
    )
    from eval.ordinal_examples import training_data
    from eval.review_examples import contrasts, prior_comparisons, step_pairs

    labels = {k: (en, zh) for k, en, zh, *_ in study.catalog()}
    mask = wording_mask(CatalogVocabulary(products), labels)
    past, forms = study.previous.prior_text(mask)
    texts = {
        t["say"]
        for src in [study.TASKS, *(s for s, _ in study.BRANCHED.values())]
        for c in expand(load_queries(src))
        for t in c["turns"]
    }
    for path in study.DEVELOPMENT:
        texts.update(chain.from_iterable(json.loads(path.read_bytes())))
    texts.update(row.message for _, batch in transition_examples.transition_batches() for row, _ in batch)
    texts.update(chain.from_iterable(study.reserved_chats()))
    texts.update(t["say"] for c in load_queries(DETOURS) for t in c["turns"])
    texts.update(t["say"] for c in load_queries(TASKS) for t in c["turns"])
    for name in ("journey_tasks.jsonl", "renewal_tasks.jsonl", "reference_tasks.jsonl"):
        texts.update(t["say"] for c in load_queries(TASKS.with_name(name)) for t in c["turns"])
    texts.update(message for _, message, _ in followup_contrasts.contrasts())
    texts.update(message for _, message, _ in reference_contrasts.contrasts())
    texts.update(row.message for row in direction_examples.examples())
    texts.update(row.message for row in request_examples.examples())
    for name in (
        "test_switches.py",
        "test_journeys.py",
        "test_renewals.py",
        "test_references.py",
        "test_itineraries.py",
    ):
        tests = ast.parse((study.SOURCE.parent / "tests" / name).read_text())
        texts.update(
            n.value
            for n in ast.walk(tests)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) > 8
        )
    texts.update(row.message for row in switch_examples.examples())
    texts.update(row.message for row in source_examples.contrasts())
    texts.update(
        row.message for row in chain(training_data(), contrasts(), step_pairs(), prior_comparisons())
    )
    texts.update(extra)
    past.update(map(normalized, texts))
    forms.update(map(mask, texts))
    prompts = [t["say"] for c in cases for t in c["turns"]]
    if clashes := [s for s in prompts if normalized(s) in past or mask(s) in forms]:
        raise ValueError(f"Earlier wording in {len(clashes)} requests: {clashes[:10]}")
    for canonical in (mask, normalized):
        duplicates = Counter(map(canonical, prompts))
        if len(duplicates) < len(prompts):
            raise ValueError([s for s in prompts if duplicates[canonical(s)] != 1])
    return len(past)


# A replay can restore a service with an earlier Python import tree.
# Check the live setting in that process and save it with its observations.
RECORD_WORKER = """
import sys
from pathlib import Path

from backend.config import get_settings
from eval.transfer import load_queries, record, sha

source, output = map(Path, sys.argv[1:3])
limit = get_settings().memory_turn_limit
if limit != 1:
    raise ValueError("Expected only the preceding exchange in raw history")
cases=load_queries(source)
capture=sys.argv[4]=="category"
if capture:
    import json
    from backend.qwen_policy import QwenPolicy
    decide=QwenPolicy.decide
    proposed=[]
    def track(self, state, text):
        plan=decide(self,state,text)
        proposed.append((text,plan.article))
        return plan
    QwenPolicy.decide=track
record(sys.argv[3], output, cases, sha(source))
if capture:
    raw=load_queries(output/"qwen.jsonl")[1:]
    turns=[t["say"] for c in cases for t in c["turns"]]
    if [t for t,r in zip(turns,raw,strict=True) if r["plan"]] != [text for text,_ in proposed]:
        raise ValueError("Category observation missing or out of order")
    it=iter(proposed)
    labels=[next(it)[1] if r["plan"] else None for r in raw]
    (output / "observed-categories").write_text(json.dumps(labels))
(output / "history-limit").write_text(str(limit))
"""


def record(folder, versions, tasks, service, *, capture_categories=False):
    """Release each model before restoring the next one. Never write into a recorded study."""
    folder = folder.resolve()
    if (
        folder.is_relative_to(study.ARCHIVE.parent)
        or folder.is_relative_to(ARCHIVE)
        or (folder / "README.md").exists()
    ):
        raise ValueError("Choose a new output folder")
    folder.mkdir(parents=True, exist_ok=True)
    for version in versions:
        if packed(folder, version).exists():
            raise FileExistsError(packed(folder, version))
    for version in versions:
        with service(version) as root, tempfile.TemporaryDirectory(dir=folder) as working:
            print(f"Running {version}", flush=True)
            arm = "rules" if version == "rules" else "qwen"
            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    "-c",
                    RECORD_WORKER,
                    str(tasks),
                    working,
                    arm,
                    "category" if capture_categories else "",
                ],
                cwd=root,
                env=dict(
                    os.environ,
                    PYTHONPATH=".",
                    HF_HUB_OFFLINE="1",
                    USE_MOCK_OPENAI="true",
                    MEMORY_TURN_LIMIT="1",
                    OMP_NUM_THREADS="1",
                    VECLIB_MAXIMUM_THREADS="1",
                    MKL_NUM_THREADS="1",
                    OPENBLAS_NUM_THREADS="1",
                    AUTO_BUILD_INDEXES="false",
                ),
                check=True,
            )
            observations = load_queries(Path(working) / f"{arm}.jsonl")
            observations[0]["memory_turn_limit"] = int((Path(working) / "history-limit").read_text())
            if capture_categories:
                labels = json.loads((Path(working) / "observed-categories").read_bytes())
                for row, label in zip(observations[1:], labels, strict=True):
                    row["article"] = label
            write(folder, version, observations)


def grade(folder, manifest, *, versions=VERSIONS, tasks=TASKS):
    cases = load_queries(tasks)
    if sha(tasks) != manifest["task_sha256"]:
        raise ValueError("Wrong session labels for this recording")
    catalog = {str(p["id"]): p for p in load_catalog()}
    expected = protocol("continuity")
    runs = {}
    for version in versions:
        meta, *rows = read(folder, version)
        source = (
            {**protocol("switches"), "planner_sha256": manifest["versions"][version]}
            if "versions" in manifest
            else protocol(version)
        )
        arm = "rules" if version == "rules" else "qwen"
        fields = [k for k in FIELDS if arm == "qwen" or k not in {"readout_sha256", "revision"}]
        if (
            (arm == "qwen" and meta["threads"] != 1)
            or (
                "memory_turn_limit" in manifest
                and meta.get("memory_turn_limit") != manifest["memory_turn_limit"]
            )
            or meta["arm"] != arm
            or meta["task_sha256"] != manifest["task_sha256"]
            or any(meta[key] != source[key] for key in fields)
            or any(meta[key] != expected[key] for key in ("ranker_sha256", "engine", "clip"))
        ):
            raise ValueError(f"Unmatched version or input in {version}")
        if datetime.fromisoformat(meta["started"]) <= datetime.fromisoformat(manifest["sealed"]):
            raise ValueError("Observed calls before freezing tasks")
        runs[version] = replay(arm, cases, rows, catalog, expectation=ProgramExpected)
    return runs


def replicas(folder, tasks, version):
    from backend import dialogue
    from scripts.check_topic_replicas import interleave
    from scripts.check_topic_replicas import replay as replay_sessions

    from .service import local_api

    url = os.getenv("TEST_REDIS_URL", "")
    if (
        not url.startswith("unix://")
        or dialogue.settings.session_backend != "redis"
        or dialogue.settings.redis_url.get_secret_value() != url
    ):
        raise RuntimeError("Use the replica check target with a private Redis socket")
    os.environ.update(
        LOCAL_PLANNER="qwen", PLANNER_ROUTING="model", MEMORY_TURN_LIMIT="1", CLARIFICATION_POLICY="off"
    )
    _, *rows = read(folder, version)
    expected = [dict(r, history=None) for r in rows]
    turns = list(interleave(load_queries(tasks), expected))
    with (
        local_api(ranker="ltr-guarded", shared=True, cache_size=0) as first,
        local_api(ranker="ltr-guarded", shared=True, cache_size=0) as second,
    ):
        replay_sessions((first, second), turns)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    study_choice = parser.add_mutually_exclusive_group()
    study_choice.add_argument("--detours", action="store_true", help="Replay the second independent sample")
    study_choice.add_argument("--navigation", action="store_true", help="Use the latest independent sample")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--replicas", action="store_true")
    mode.add_argument("--run", type=Path)
    args = parser.parse_args()
    if args.replicas and not args.navigation:
        parser.error("Choose --navigation for the replica test")
    if args.run and args.run.resolve().is_relative_to(ARCHIVE.parent):
        parser.error("Choose an output path outside eval/results")
    cmd = (
        ["--run", str(args.run.resolve())] if args.run else ["--replicas" if args.replicas else "--verify"]
    )
    if args.navigation:
        replay_module("navigation", "eval.chat_sessions", "--navigation", *cmd)
    elif args.detours:
        replay_module("switches", "eval.chat_sessions", "--detours", *cmd)
    else:
        replay_module("boundaries", "eval.chat_sessions", *cmd)


if __name__ == "__main__":
    main()
