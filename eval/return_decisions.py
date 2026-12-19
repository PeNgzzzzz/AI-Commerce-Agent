"""Post-freeze diagnostic. Only the final turn uses the previous decision layers."""

import argparse
import inspect
import json
import tempfile
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from backend import qwen_policy
from backend.context_policy import CHECKPOINT

from . import context_study, distant_edits, revised_budgets, saved_ranks, transfer
from .context_policy_report import ProgramExpected, grouped_delta
from .context_protocol import INTERRUPTIONS
from .context_study import instrument, packed, previous_module, read, write
from .dataset import load_queries
from .generalization import expand, sha
from .generalization_report import fraction, table
from .interruption_protocol import ARCHIVE, PROTOCOL, TASKS
from .planner_benchmark import planner_digest
from .role_study import grade
from .transfer_snapshot import snapshot

ARM = "earlier-ending"
SAMPLES = {
    "main": (TASKS, "task_sha256"),
    "prices": (revised_budgets.TASKS, "price_sha256"),
    "ranks": (saved_ranks.TASKS, "rank_sha256"),
    "distance": (distant_edits.TASKS, "distance_sha256"),
}


def intervention(protocol):
    earlier = json.loads(INTERRUPTIONS.protocol.read_text())
    if (
        sha(INTERRUPTIONS.protocol) != protocol["previous_protocol"]
        or earlier["readout_sha256"] != protocol["readout_sha256"]
    ):
        raise ValueError("Different starting model")
    return {
        "variant": ARM,
        "study_sha256": sha(Path(context_study.__file__)),
        "context_sha256": protocol["context_sha256"],
        "ending_sha256": earlier["context_sha256"],
        "decoder_sha256": earlier["code_sha256"]["backend/qwen_policy.py"],
        "diagnostic_sha256": sha(Path(__file__)),
    }


def collect(directory, cases, key, protocol):
    if sha(CHECKPOINT) != protocol["context_sha256"] or planner_digest() != protocol["planner_sha256"]:
        raise ValueError("Expected the frozen planner")
    if packed(directory, ARM).exists():
        raise FileExistsError("Choose a fresh directory for new recordings")
    directory.mkdir(exist_ok=True, parents=True)
    with ExitStack() as stack:
        target = Path(stack.enter_context(tempfile.TemporaryDirectory(dir=directory)))
        base = stack.enter_context(snapshot(INTERRUPTIONS.name))
        earlier = previous_module(stack, base, "context_policy")
        policy = previous_module(stack, base, "qwen_policy")
        # Both releases use the same encoder, features and first readout. Keep
        # the serving predict() method so the regular state and call hooks run.
        for current, old in (
            (qwen_policy.QwenPolicy.predict, policy.QwenPolicy.predict),
            (qwen_policy.encode, policy.encode),
            (qwen_policy.features, policy.features),
            (qwen_policy.prompt, policy.prompt),
            (qwen_policy.Readout, policy.Readout),
        ):
            if inspect.getsource(current) != inspect.getsource(old):
                raise ValueError("Encoder or shared readout changed")
        previous = earlier.ContextReadout(protocol["readout_sha256"])
        decide = qwen_policy.QwenPolicy.decide
        events = instrument(stack, cases, "context")

        def swap(model, state, text):
            if not events[-1]["final"]:
                return decide(model, state, text)
            events[-1]["swapped"] = True
            with patch.object(model, "context", previous):
                scores = model.predict(earlier.Context.observe(state), text)
            return policy.decode(scores, state, text)

        stack.enter_context(patch.object(qwen_policy.QwenPolicy, "decide", swap))
        transfer.record("qwen", target, cases, key)
        meta, *rows = load_queries(target / "qwen.jsonl")
    for row, event in zip(rows, events, strict=True):
        row["swapped"] = event.pop("swapped", False)
        if ("actual" in event) != bool(row["calls"]):
            raise ValueError("Forward missing from trace")
        row["history"] = event if row["calls"] else None
    write(directory, ARM, [{**meta, **intervention(protocol)}, *rows])


def check_swap(full, alternate):
    for a, b in zip(full, alternate, strict=True):
        if a.case != b.case:
            raise ValueError("Different shopper inputs")
        for i, (x, y) in enumerate(zip(a.rows, b.rows, strict=True), 1):
            final = i == len(a.case["turns"])
            if y["swapped"] != (final and bool(x["calls"])):
                raise ValueError("Unexpected decision layer")
            if (
                x["history"] != y["history"]
                or x["origin"] != y["origin"]
                or len(x["calls"]) != len(y["calls"])
            ):
                raise ValueError("Different observations or routing")
            if x["calls"] and (
                not x["history"]
                or x["history"]["final"] != final
                or x["history"]["actual"] != x["history"]["used"]
            ):
                raise ValueError("Missing or masked state")
            if not y["swapped"] and any(x[k] != y[k] for k in ("plan", "response")):
                raise ValueError("Different setup or direct action")


def destinations(episodes):
    """Separate getting to the right category from restoring all requested filters."""
    eligible = category = exact = 0
    for episode in episodes:
        goal = episode.case["turns"][-1]
        if not episode.setup_ok or "filters" not in goal:
            continue
        eligible += 1
        actual = episode.rows[-1]["response"]["agent"]
        if not actual["steps"] or actual["steps"][0]["name"] != "search_products":
            continue
        category += actual["filters"].get("subcategories") == goal["filters"]["subcategories"]
        exact += actual["filters"] == goal["filters"]
    return [f"{category}/{eligible}", f"{exact}/{eligible}"]


def compare(directory, tasks, protocol):
    meta = read(directory, ARM)[0]
    if any(meta.get(k) != v for k, v in intervention(protocol).items()):
        raise ValueError("Unexpected diagnostic code or weights")
    common = {}
    current, previous = [
        grade(directory, arm, tasks, ProgramExpected, protocol, protocol["sealed"], common)
        for arm in ("context", ARM)
    ]
    check_swap(current, previous)
    d = grouped_delta(previous, current, tasks)
    summary = [
        sum(e.setup_ok for e in current),
        sum(e.rows[-1]["swapped"] for e in previous),
        fraction(previous),
        fraction(current),
        d[1],
        d[2],
        d[-2],
        d[-1],
    ]
    return summary, [*destinations(previous), *destinations(current)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=ARCHIVE)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", choices=(*SAMPLES, "all"))
    mode.add_argument("--report", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    root = args.dir.resolve()
    if root.is_relative_to(ARCHIVE.parent.resolve()) and root != ARCHIVE.resolve():
        parser.error("Keep recordings separate from other studies")
    protocol = json.loads(PROTOCOL.read_text())
    rows, filters = [], []
    for name, (tasks, label) in SAMPLES.items():
        if args.run and args.run not in (name, "all"):
            continue
        if sha(tasks) != protocol[label]:
            raise ValueError("Changed shopper scripts")
        directory = root if name == "main" else root / name
        if args.run:
            collect(directory, expand(load_queries(tasks)), protocol[label], protocol)
        else:
            summary, targets = compare(directory, tasks, protocol)
            rows.append([name, *summary])
            filters.append([name, *targets])
    if args.run:
        return
    content = (
        "\n\n".join(
            [
                "# How much changed on the last request alone?",
                (
                    "This extra analysis uses the [same four samples](README.md). The full agent starts each session. "
                    "In the comparison run only the final decision uses the earlier context weights and decoder. "
                    "The Qwen encoder, catalog, parser, execution and scoring stay fixed. The code verifies the public plans "
                    "and compact responses through the preceding turn, then checks the observation and saved-search digests "
                    "and the number of Qwen calls on every turn."
                ),
                table(
                    [
                        "Sample",
                        "Valid setups",
                        "Swaps",
                        "Earlier ending",
                        "Current",
                        "Gained",
                        "Lost",
                        "Change (pp)",
                        "95% interval (pp)",
                    ],
                    rows,
                ),
                (
                    "The completion columns include all sessions. An earlier error fails both versions. "
                    "Gains and losses therefore measure only the last decision and its consequences. "
                    "The intervals resample each whole group of related requests. The 40-turn test reuses the price pairs. "
                    "This diagnostic was added after the original protocol. It uses no additional shopper examples."
                ),
                "## Which categories and filters did the agent use?",
                (
                    "These columns include only correct setups followed by a request to search. They exclude unavailable "
                    "positions that require a question. A category match requires an actual search in the right category. "
                    "An exact match also requires every filter, including price and stock, with no unwanted constraints. "
                    "A later comparison or choice can still fail."
                ),
                table(
                    ["Sample", "Earlier category", "Earlier exact", "Current category", "Current exact"],
                    filters,
                ),
            ]
        )
        + "\n"
    )
    output = root / "last-turn.md"
    if args.verify:
        if output.read_text() != content:
            raise ValueError("Different last-turn report")
    else:
        output.write_text(content)
    print(content)


if __name__ == "__main__":
    main()
