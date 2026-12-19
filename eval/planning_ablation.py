"""Exploratory text intervention on the frozen planning study, separate from the main comparison."""

from __future__ import annotations

import argparse
import json
import tempfile
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from backend import qwen_policy
from backend.context_policy import CHECKPOINT
from backend.embeddings import load_catalog

from . import context_study, policy_ablation, transfer
from .context_policy_report import ProgramExpected, grouped_delta
from .context_protocol import ARTIFACT, HANDOFF, PLANNING, STUDIES, signatures
from .context_study import instrument, packed, read, write
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .policy_ablation import check_inputs, digest, stimulus
from .transfer_report import replay

MASK = "without-message"


def collect(directory, cases, study):
    """Mask the text inside the transformer prompt. Slot features still use the real text."""
    with ExitStack() as stack:
        target = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=directory)))
        events = instrument(stack, cases, "context")

        def prompt(state, text):
            event = events[-1]
            mask = MASK if event["final"] else None
            value = stimulus(state, text, mask)
            event["encoder"] = {"state": state, "mask": mask, "prompt_sha256": digest(value)}
            return value

        stack.enter_context(patch.object(qwen_policy, "prompt", prompt))
        transfer.record("qwen", target, cases, sha(study.tasks))
        meta, *rows = load_queries(target / "qwen.jsonl")
    for row, event in zip(rows, events, strict=True):
        row["encoder"] = event.pop("encoder", None)
        row["history"] = event if row["calls"] else None
    meta.update(
        variant=MASK,
        study_sha256=sha(Path(context_study.__file__)),
        context_sha256=sha(CHECKPOINT),
        diagnostic_sha256=sha(Path(__file__)),
        intervention_sha256=sha(Path(policy_ablation.__file__)),
    )
    return [meta, *rows]


def validate_mask(original, masked):
    check_inputs(original, masked, MASK)
    for base, experiment in zip(original, masked, strict=True):
        for a, b in zip(base.rows, experiment.rows, strict=True):
            history = a["history"]
            if history != b["history"] or len(a["calls"]) != len(b["calls"]):
                raise ValueError("Changed session state or model routing")
            if history and (
                history["actual"] != history["used"] or history["mode"] != b["encoder"]["state"]
            ):
                raise ValueError("Unexpected history intervention")


def examine(directory, study, *, verify=False):
    reference, *original = read(directory, "context")
    if reference["variant"] != "context" or reference["task_sha256"] != sha(study.tasks):
        raise ValueError("Run the full planning policy on the current study first")
    cases = expand(load_queries(study.tasks))
    if verify:
        data = read(directory, MASK)
    else:
        if directory.resolve() == study.archive.resolve():
            protocol = json.loads(study.protocol.read_text())
            if packed(directory, MASK).exists() or any(
                protocol[k] != v for k, v in signatures(study).items()
            ):
                raise ValueError("Cannot overwrite an archive or use a different model")
        elif any(directory.resolve().is_relative_to(s.archive.resolve()) for s in STUDIES):
            raise ValueError("Choose a directory outside the published studies")
        data = collect(directory, cases, study)
    header, *records = data
    diagnostic = sha(Path(__file__))
    if verify and directory.resolve() == study.archive.resolve():
        # The first message intervention was exploratory. The following
        # study pinned the same source before running its own intervention.
        manifest = HANDOFF if study == PLANNING else study
        diagnostic = json.loads(manifest.protocol.read_text())["study_sha256"]["planning_ablation.py"]
    if header != {
        **reference,
        "started": header["started"],
        "variant": MASK,
        "diagnostic_sha256": diagnostic,
        "intervention_sha256": sha(Path(policy_ablation.__file__)),
    } or datetime.fromisoformat(header["started"]) <= datetime.fromisoformat(reference["started"]):
        raise ValueError("Different backend, model or test configuration")
    catalog = {str(p["id"]): p for p in load_catalog()}
    full, masked = [
        replay("qwen", cases, rows, catalog, expectation=ProgramExpected) for rows in (original, records)
    ]
    validate_mask(full, masked)
    if not verify:
        write(directory, MASK, data)
    return full, masked


def report(full, masked, study):
    forwarded = sum(bool(e.rows[-1]["calls"]) for e in masked)
    changed = sum(a.rows[-1]["plan"] != b.rows[-1]["plan"] for a, b in zip(full, masked, strict=True))
    groups = (
        ("All sessions", lambda e: True),
        ("Multi-turn", lambda e: len(e.rows) > 1),
        ("Two or more final tools", lambda e: len(e.case["turns"][-1]["tools"].split()) >= 2),
        ("Three or more final tools", lambda e: e.case["family"] == "chain"),
        ("Final choice", lambda e: "priority" in e.case["turns"][-1]),
    )
    rows = []
    for name, keep in groups:
        a, b = ([e for e in run if keep(e)] for run in (masked, full))
        delta = grouped_delta(a, b, study.tasks)
        rows.append([name, fraction(a), fraction(b), *delta[1:3], *delta[-2:]])
    return (
        "\n\n".join(
            [
                "# Does Qwen use the final request?",
                (
                    "This exploratory replay is separate from the [planned conditions](scores.md). Only the "
                    "last shopper message in the Qwen prompt becomes an empty string. The scene label, structured "
                    "state, features derived from literal slots, decoder, validation and retrieval keep their actual "
                    "inputs. The setup plans, compact responses, history digests and model routing must match exactly."
                ),
                (
                    f"Qwen processed {forwarded}/{len(full)} final turns. Restoring the message changed {changed} "
                    "public plans. The public plan omits the inferred product type and proposed price operator. "
                    "All sessions count, including direct actions and failed setup turns."
                ),
                table(
                    [
                        "Group",
                        "Blank message",
                        "Full message",
                        "Gained",
                        "Lost",
                        "Δ pp",
                        "95% interval, pp",
                    ],
                    rows,
                ),
                (
                    "The intervals use 10,000 paired draws over shopping goals, grouping both histories of each contrast. "
                    "The blank prompt is artificial. This measures sensitivity to the text entering the transformer "
                    "within this particular trained system. It does not compare Qwen to a different encoder."
                ),
            ]
        )
        + "\n"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path)
    parser.add_argument("--study", choices=[s.name for s in STUDIES if s.planning], default=PLANNING.name)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    study = next(s for s in STUDIES if s.name == args.study)
    directory = study.archive if args.verify else args.dir or ARTIFACT.with_name(study.name)
    text = report(*examine(directory, study, verify=args.verify), study)
    path = directory / "ablation.md"
    if args.verify:
        if path.read_text() != text:
            raise ValueError("Text intervention report changed")
    else:
        path.write_text(text)
    print(text)


if __name__ == "__main__":
    main()
