"""Re-score observed cards, calls and timings separately from running inference."""

from __future__ import annotations

import hashlib
import math
from collections import Counter
from pathlib import Path

from backend.embeddings import load_catalog
from backend.planning import SEARCH_TOOLS, TOOLS

from .build_queries import CATALOG
from .dataset import load_queries
from .eval_agent import SEARCH, Expected

SUITES = {
    "standard": Path(__file__).with_name("planner_dialogues.jsonl"),
    "audit": Path(__file__).with_name("planner_audit.jsonl"),
    "decisions": Path(__file__).with_name("planner_decisions.jsonl"),
    "validation": Path(__file__).with_name("planner_validation.jsonl"),
}
POLICIES = ("local", "model", "hybrid")


def policies_for(meta: dict) -> tuple[str, ...]:
    if meta["provider"] == "local":
        return ("local",)
    return (*POLICIES, "selective") if meta.get("selective") else POLICIES


def scenarios(profile: str, limit: int | None, suite: str = "standard"):
    cases = load_queries(SUITES[suite])
    if len({d["id"] for d in cases}) != len(cases):
        raise ValueError("Duplicate planner scenario")
    splits = {
        "audit": {"audit"},
        "standard": {"regression", "challenge", "transfer"},
        "decisions": {"scope", "fallback", "implicit", "constraints"},
        "validation": {"validation"},
    }[suite]
    for case in cases:
        if not case["turns"] or case["split"] not in splits:
            raise ValueError(f"Invalid planner scenario {case['id']}")
        if bool(case.get("visual")) != any("photo" in t for t in case["turns"]):
            raise ValueError(f"Mismatched photo scenario {case['id']}")
    if profile == "lexical":
        cases = [d for d in cases if not d.get("visual")]
    return cases[:limit]


def fingerprint(suite: str = "standard"):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (SUITES[suite], CATALOG)}


def validate_calls(calls, policy, failed):
    if (
        len(calls) > 2
        or (calls and policy == "local")
        or (failed and not calls)
        or (policy == "selective" and len(calls) > 1)
    ):
        raise ValueError("Invalid planner call count")
    for i, call in enumerate(calls):
        if call["after_search"] is not bool(i) or call["name"] not in {*TOOLS, None, "unknown"}:
            raise ValueError("Unexpected call order or tool")
        if i and calls[i - 1]["name"] not in SEARCH_TOOLS:
            raise ValueError("A follow-up call requires a search")
        if not math.isfinite(call["ms"]) or call["ms"] < 0:
            raise ValueError("Invalid planner timing")
        error = call.get("error")
        if error not in (None, "provider", "invalid_output") or (call["name"] is None) != bool(error):
            raise ValueError("Invalid tool outcome")
        if error and (not failed or i != len(calls) - 1):
            raise ValueError("A failed call must end model planning for the turn")
        fields = {"input_tokens", "cached_tokens", "output_tokens"}
        if fields.intersection(call):
            if not fields <= call.keys():
                raise ValueError("Partial token counts")
            tokens = [call[k] for k in ("input_tokens", "cached_tokens", "output_tokens")]
            if any(type(n) is not int or n < 0 for n in tokens) or tokens[1] > tokens[0]:
                raise ValueError("Invalid token counts")


def replay(path):
    metadata, *rows = load_queries(path)
    if metadata["provider"] not in {"qwen", "openai", "local"} or metadata["profile"] not in {
        "lexical",
        "rules",
        "ltr-guarded",
    }:
        raise ValueError("Unknown planner or retrieval profile")
    suite = metadata.get("suite", "standard")
    if suite not in SUITES or metadata["inputs"] != fingerprint(suite):
        raise ValueError("Dialogues or catalog changed")
    cases = scenarios(metadata["profile"], metadata["limit"], suite)
    policies = policies_for(metadata)
    catalog = {str(p["id"]): p for p in load_catalog()}
    queue = iter(rows)
    scored = []
    for policy in policies:
        for episode in cases:
            expected = Expected()
            for number, case in enumerate(episode["turns"], 1):
                row = next(queue, None)
                if not row or (row["policy"], row["episode"], row["turn"]) != (
                    policy,
                    episode["id"],
                    number,
                ):
                    raise ValueError(f"Missing or unpaired {policy} observation: {episode['id']} {number}")
                if not math.isfinite(row["ms"]) or row["ms"] < 0:
                    raise ValueError("Invalid request timing")
                response = row["response"]
                rejected = response is None
                fallback = bool(response and response["agent"]["fallback"] == "planner")
                if (rejected and policy != "model") or (fallback and policy not in {"hybrid", "selective"}):
                    raise ValueError("Recovery policy mismatch")
                validate_calls(row["calls"], policy, rejected or fallback)
                if rejected:
                    checks, tools = {"accepted": False}, []
                else:
                    result = expected.score(case, response, catalog)
                    checks, tools = result["checks"], result["tools"]
                targets = case["tools"].split()
                for call in row["calls"]:
                    goal = targets[0]
                    if call["after_search"]:
                        goal = targets[1] if len(targets) > 1 else "finish"
                        if targets[0] not in SEARCH or case.get("empty"):
                            goal = ""  # An unrequested retrieval earns no credit for finishing it.
                    call["correct"] = call["name"] == goal
                scored.append(
                    {
                        **row,
                        "split": episode["split"],
                        "checks": checks,
                        "pass": all(checks.values()),
                        "tools_correct": tools == targets,
                        "rejected": rejected,
                        "fallback": fallback,
                        "extra_question": "ask_clarification" in tools
                        and "ask_clarification" not in targets,
                    }
                )
                if rejected:
                    break
    if next(queue, None) is not None or sum(len(r["calls"]) for r in scored) > metadata["max_calls"]:
        raise ValueError("Excess observations or calls")
    return metadata, cases, policies, scored


def cost_usd(calls, prices):
    if not calls:
        return 0.0
    if prices is None or any("input_tokens" not in c for c in calls):
        return None
    full, cached, output = prices
    return (
        sum(
            (c["input_tokens"] - c["cached_tokens"]) * full
            + c["cached_tokens"] * cached
            + c["output_tokens"] * output
            for c in calls
        )
        / 1_000_000
    )


def completed(rows):
    # A strict-policy rejection terminates the episode and always fails its last observed turn.
    return len({r["episode"] for r in rows} - {r["episode"] for r in rows if not r["pass"]})


def ratio(n, d):
    return f"{n}/{d}" if d else "—"


def render(path):
    meta, cases, policies, scored = replay(path)
    audit = meta.get("suite") == "audit"
    description = (
        "The audit uses separate prompts written after the planner repairs. The code was frozen for this run."
        if audit
        else "Regression covers known failures. Challenge covers additional phrasings and task combinations. "
        "Transfer was written after those fixes and is a regression set once inspected."
    )
    if meta.get("suite") == "validation" and meta.get("reviewed"):
        description = "This is a regression run after examining the first validation results."
    elif meta.get("suite") == "validation":
        description = (
            "These prompts were authored after freezing the decision changes. Treat this set as a "
            "regression test after inspecting the first run."
        )
    elif meta.get("suite") == "decisions":
        description = (
            "These development cases cover selection scope, explicit alternatives, implicit goals and bounds. "
            "The same prompts are used across policies."
        )
    elif audit and "selective" in meta:
        description = (
            "These former audit cases informed the planner changes and now serve as regression tests."
        )
    lines = [
        f"# Planner comparison with {meta['profile']} retrieval",
        "",
        (
            f"{len(cases)} scripted dialogues · {sum(len(e['turns']) for e in cases)} planned turns · "
            f"{meta.get('model', 'local planner')} · {meta['system']} {meta['machine']} · Python {meta['python']}"
        ),
        "",
        (
            "Completion requires every turn to pass the expected tool, state and card checks. "
            f"{description} "
            "These authored scenarios do not estimate real-world conversion."
        ),
        "",
        "| Policy | Slice | Complete dialogues | Passed / attempted turns | Exact tool sequence | Extra questions | Missing or weaker bounds / checked |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    subsets = {p: [r for r in scored if r["policy"] == p] for p in policies}
    splits = list(dict.fromkeys(d["split"] for d in cases))
    if len(splits) > 1:
        splits.insert(0, "all")
    for policy, group in subsets.items():
        for split in splits:
            rows = [r for r in group if split == "all" or r["split"] == split]
            bounds = [r["checks"]["protected"] for r in rows if "protected" in r["checks"]]
            lines.append(
                f"| {policy} | {split} | {completed(rows)}/{len({r['episode'] for r in rows})} | "
                f"{sum(r['pass'] for r in rows)}/{len(rows)} | {sum(r['tools_correct'] for r in rows)}/{len(rows)} | "
                f"{sum(r['extra_question'] for r in rows)} | {ratio(bounds.count(False), len(bounds))} |"
            )
    if len(policies) > 1:
        lines += [
            "",
            (
                "Model and hybrid use the same tool schema and validation. Model stops the dialogue at the first "
                "rejected plan. Hybrid recovers locally. Each policy gets fresh sessions. Uploads, read-only refusals "
                "and explicit consent decisions bypass model routing. Rejections count as failed turns."
            ),
        ]
    if "selective" in policies:
        lines += [
            "",
            (
                "Selective calls the model at most once for an unresolved product description. Explicit edits, "
                "choices and follow-up actions stay local. Only actual proposals enter tool-name accuracy. "
                "All model policies use state-dependent tool lists. The server validates candidate scope and filters."
            ),
            "",
            "| Policy | Model turns / attempted | Calls | After search | Local recoveries |",
            "|---|---:|---:|---:|---:|",
        ]
        for policy, rows in subsets.items():
            calls = [call for row in rows for call in row["calls"]]
            lines.append(
                f"| {policy} | {sum(bool(r['calls']) for r in rows)}/{len(rows)} | {len(calls)} | "
                f"{sum(c['after_search'] for c in calls)} | {sum(r['fallback'] for r in rows)} |"
            )
    lines.extend(
        [
            "",
            "## Calls and latency",
            "",
            "| Policy | Proposed tool names correct | Invalid outputs | Provider errors | Rejected turns | Fallback / model turns | Input / cached / output tokens | P50 / P95 ms |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    expenses = []
    for policy, rows in subsets.items():
        calls = [c for row in rows for c in row["calls"]]
        errors = Counter(c.get("error") for c in calls)
        tokens = " / ".join(
            str(sum(c.get(k, 0) for c in calls)) for k in ("input_tokens", "cached_tokens", "output_tokens")
        )
        if any("input_tokens" not in c for c in calls):
            tokens = "incomplete"
        times = sorted(r["ms"] for r in rows)
        p50, p95 = [times[math.ceil(len(times) * p) - 1] for p in (0.50, 0.95)]
        lines.append(
            f"| {policy} | {ratio(sum(c['correct'] for c in calls), len(calls))} | "
            f"{errors['invalid_output']} | {errors['provider']} | {sum(r['rejected'] for r in rows)} | "
            f"{ratio(sum(r['fallback'] for r in rows), sum(bool(r['calls']) for r in rows))} | "
            f"{tokens} | {p50:.2f} / {p95:.2f} |"
        )
        if calls:
            if tokens != "incomplete" and completed(rows):
                paid = sum(c["input_tokens"] + c["output_tokens"] for c in calls)
                expenses.append(
                    f"- {policy} used {paid / completed(rows):,.1f} tokens per completed dialogue, including failed work."
                )
            if meta["provider"] == "openai":
                usd = cost_usd(calls, meta["prices"])
                if usd is not None:
                    unit = f"USD {usd / completed(rows):.6f}" if completed(rows) else "unavailable"
                    expenses.append(
                        f"- {policy} estimated API cost was USD {usd:.6f} in total. Cost per completion was {unit}."
                    )
                else:
                    expenses.append(
                        f"- {policy} cost per success unavailable. It needs prices, complete usage and at least one success."
                    )
    lines += [
        "",
        (
            "Proposal accuracy scores names before validation, including finish after search. A malformed or missing "
            "proposal is a miss. Invalid outputs count parsing failures. A well-formed call can still fail argument "
            "or action validation. Executed tools are scored separately. Price bounds are checked only on annotated "
            "responses. A missing limit or a wider permitted interval fails the bound check. Extra questions count "
            "turns with an unexpected clarification."
        ),
        "",
        (
            "Nearest-rank latencies include FastAPI TestClient, planning, local retrieval and state updates for every "
            "attempted turn, including failures. They exclude loading the language model and network transport to "
            "the storefront. The first retrieval can include CLIP startup. Early termination changes the request mix."
        ),
    ]
    if expenses:
        lines += ["", *expenses]
    if meta["provider"] == "qwen":
        lines += [
            (
                f"- Qwen used CPU float32, {meta['threads']} threads, greedy decoding, thinking disabled and a "
                "128-token output limit. Local inference incurred no API charges. Compute costs are excluded."
            ),
            f"- Model revision `{meta['revision']}`, Transformers {meta['transformers']}, PyTorch {meta['torch']}.",
        ]
        if meta.get("tool_prefix"):
            lines.append(
                "- The template prefills the opening tool tag and JSON name key. Qwen generates the function name and all arguments."
            )
    elif meta["provider"] == "openai" and meta["prices"]:
        lines.append(
            f"- User-supplied prices in USD per million input, cached input and output tokens were {meta['prices']}."
        )
    lines += [
        "",
        "## First failing turn by dialogue",
        "",
        "| Scenario | " + " | ".join(policies) + " |",
        "|---|" + "---|" * len(policies),
    ]
    for case in cases:
        cells = []
        for rows in subsets.values():
            failure = next((r for r in rows if r["episode"] == case["id"] and not r["pass"]), None)
            if failure is None:
                cells.append("pass")
            else:
                failed = (
                    "plan rejected"
                    if failure["rejected"]
                    else ", ".join(k for k, v in failure["checks"].items() if not v)
                )
                cells.append(f"{failure['turn']} · {failed}")
        lines.append(f"| {case['id']} | " + " | ".join(cells) + " |")
    lines += ["", f"[Replay observations]({path.name})"]
    return "\n".join(lines) + "\n"
