"""Does information entering Qwen affect the final decision? Replay paired sessions with two masks."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from backend import qwen_policy
from backend.embeddings import load_catalog

from . import transfer
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, paired, table
from .transfer_report import AUDIT, AUDIT_TASKS, FINAL, FINAL_TASKS, replay

MASKS = ("without-message", "without-state")
LABELS = {
    "qwen": "Full input",
    "without-message": "Hide final message",
    "without-state": "Reset state label",
}
PROMPT = qwen_policy.prompt
# The second suite predates support for selecting the task file. Its observed
# headers must retain the source digest from when those requests were made.
AUDIT_DIAGNOSTIC = "490991f288c3772ebc9ef1e1a8ccb62728df58f30f44ce7827e831c9727c703d"


def stimulus(state, text, mask):
    """Only the encoder input changes. The decoder still receives real state and explicit references."""
    return PROMPT("start" if mask == "without-state" else state, "" if mask == "without-message" else text)


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def run(directory, mask, tasks=AUDIT_TASKS):
    cases = expand(load_queries(tasks))
    probes = {c["id"]: c["turns"][-1] for c in cases}
    observed = []
    send = transfer.send_turn
    current = None

    def submit(client, user_id, turn, expected):
        nonlocal current
        current = {"mask": mask if turn is probes[user_id] else None}
        observed.append(current)
        return send(client, user_id, turn, expected)

    def prompt(state, text):
        if current is None or "state" in current:
            raise ValueError("Unpaired encoder input")
        value = stimulus(state, text, current["mask"])
        current.update(state=state, prompt_sha256=digest(value))
        return value

    directory.mkdir(parents=True, exist_ok=True)
    with (
        tempfile.TemporaryDirectory(dir=directory) as temporary,
        patch.object(transfer, "send_turn", submit),
        patch.object(qwen_policy, "prompt", prompt),
    ):
        transfer.record("qwen", Path(temporary), cases, sha(tasks))
        meta, *rows = load_queries(Path(temporary) / "qwen.jsonl")
    meta.update(intervention=mask, diagnostic_sha256=sha(Path(__file__)))
    path = directory / (mask + ".jsonl")
    partial = path.with_suffix(".partial")
    with partial.open("w", encoding="utf-8") as file:
        print(json.dumps(meta), file=file)
        for row, event in zip(rows, observed, strict=True):
            row["encoder"] = event if "state" in event else None
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=file)
    partial.replace(path)


def check_inputs(reference, changed, mask):
    for original, experiment in zip(reference, changed, strict=True):
        for i, (a, b, turn) in enumerate(
            zip(original.rows, experiment.rows, original.case["turns"], strict=True)
        ):
            final = i == len(original.rows) - 1
            if a["origin"] != b["origin"]:
                raise ValueError("Mask changed which turns used the model")
            if (a["origin"] != "qwen" or not final) and any(
                a[key] != b[key] for key in ("plan", "response")
            ):
                raise ValueError("Setup or non-model action changed")
            event = b["encoder"]
            if b["origin"] != "qwen":
                if event is not None:
                    raise ValueError("Unexpected encoder input for a non-model turn")
                continue
            intervention = mask if final else None
            if not event or event["mask"] != intervention:
                raise ValueError("Wrong intervention or turn")
            value = stimulus(event["state"], turn["say"], intervention)
            if digest(value) != event["prompt_sha256"]:
                raise ValueError("Encoder input disagrees with the task and mask")


def read(directory, tasks=AUDIT_TASKS):
    meta, *rows = load_queries(directory / "qwen.jsonl")
    if meta["task_sha256"] != sha(tasks) or meta["arm"] != "qwen" or "intervention" in meta:
        raise ValueError("Expected the unmodified suite as reference")
    cases = expand(load_queries(tasks))
    digest = AUDIT_DIAGNOSTIC if directory.resolve() == AUDIT.resolve() else sha(Path(__file__))
    catalog = {str(p["id"]): p for p in load_catalog()}
    runs = {"qwen": replay("qwen", cases, rows, catalog)}
    states = None
    for mask in MASKS:
        header, *records = load_queries(directory / (mask + ".jsonl"))
        if header != {
            **meta,
            "started": header["started"],
            "intervention": mask,
            "diagnostic_sha256": digest,
        }:
            raise ValueError("Mismatched diagnostic configuration")
        episodes = replay("qwen", cases, records, catalog)
        check_inputs(runs["qwen"], episodes, mask)
        scenes = [(r["encoder"] or {}).get("state") for r in records]
        if states is not None and states != scenes:
            raise ValueError("Unmatched initial states")
        states = scenes
        runs[mask] = episodes
    return runs


def render(runs, label="second suite"):
    full = runs["qwen"]
    results = []
    for key, episodes in runs.items():
        choices = [e for e in episodes if "priority" in e.case["turns"][-1]]
        asked = [e for e in episodes if e.case["turns"][-1].get("pending") == "priority"]
        following = [e for e in episodes if len(e.rows) > 1]
        ready = [e for e in episodes if e.setup_ok]
        results.append(
            [
                LABELS[key],
                fraction(episodes),
                fraction(ready),
                fraction(following),
                fraction(choices),
                fraction(asked),
            ]
        )
    comparisons = []
    for mask in MASKS:
        episodes = runs[mask]
        changes = sum(a.rows[-1]["plan"] != b.rows[-1]["plan"] for a, b in zip(episodes, full, strict=True))
        comparisons.append([LABELS[mask], changes, *paired(zip(episodes, full, strict=True))])
    masked = [e.rows[-1]["encoder"] for e in runs["without-state"] if e.rows[-1]["encoder"]]
    nonempty = sum(event["state"] != "start" for event in masked)
    return (
        "\n\n".join(
            [
                "# Which input does the shopping policy use?",
                (
                    f"Exploratory intervention on the published [{label}](scores.md). Each session starts "
                    "from scratch. Every setup plan, displayed slate and compact setup response must match the "
                    "original run. Only the text entering the frozen transformer on the final turn changes. "
                    "The HTTP request, validation, decoding constraints, retrieval and arithmetic still use the actual input."
                ),
                (
                    f"The model handled {len(masked)}/{len(full)} final turns. One run replaces the shopper's "
                    "message with the empty string. Another replaces the prior-state label with `start` "
                    f"({nonempty} effective changes). Explicit local controls remain in every denominator."
                ),
                table(
                    [
                        "Encoder input",
                        "Sessions",
                        "Given correct setup",
                        "Multi-turn",
                        "Choice",
                        "Ask criterion",
                    ],
                    results,
                ),
                "## Changes when restoring the original input",
                table(
                    [
                        "Intervention",
                        "Changed public plans",
                        "Both pass",
                        "Gained",
                        "Lost",
                        "Both fail",
                        "Δ pp",
                        "95% interval, pp",
                    ],
                    comparisons,
                ),
                (
                    "The last two columns compare the full input with each masked run, resampling shopping goals "
                    "10,000 times. The exposed plan omits the predicted type and monetary operator. Masked inputs "
                    "are artificial. This test measures dependence on the model's inputs within this system. "
                    "It cannot establish superiority to another encoder trained on the same labels."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--final", action="store_true", help="Use the new sample after expanded training")
    parser.add_argument("--verify", action="store_true", help="Check the archived traces without inference")
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    archive, tasks, label = (
        (FINAL, FINAL_TASKS, "final suite") if args.final else (AUDIT, AUDIT_TASKS, "second suite")
    )
    directory = archive if args.verify else (args.dir or transfer.ARTIFACT / archive.name)
    if not args.verify and not args.report_only:
        for mask in MASKS:
            run(directory, mask, tasks)
    report = render(read(directory, tasks), label)
    path = directory / "ablation.md"
    if args.verify:
        if path.read_text(encoding="utf-8") != report:
            raise ValueError("Diagnostic report mismatch")
    else:
        path.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
