"""Post-hoc diagnostic. Supply the labelled priority to the real planner validation path."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

from backend import agent
from backend.planning import Planner, ToolCall
from backend.shopping_language import Request

from .dataset import load_queries
from .eval_agent import Expected, agent_client, send_turn
from .generalization import PROFILE, TASKS, expand, sha
from .planner_benchmark import compact, planner_digest


def choice_cases(cases):
    return [case for case in cases if case["family"] == "decisions" and "priority" in case["turns"][-1]]


def probe(client, case, recorded):
    # Populate an isolated session locally, then replace only the provider for the last request.
    expected = Expected()
    *setup, target = case["turns"]
    for i, turn in enumerate(setup, 1):
        actual = compact(send_turn(client, case["id"], turn, expected))
        if actual != recorded[case["id"], i]:
            raise ValueError(f"Setup differs from local control in {case['id']}")

    offers = []

    def correct_priority(messages, schemas):
        offers.append([s["function"]["name"] for s in schemas])
        if target["tools"].startswith("search_products ") and messages[-1]["role"] != "tool":
            # First-turn search plus choice. Keep the local query and check its resulting slate.
            request = Request.parse(target["say"], agent.get_lexical_index().vocabulary, 0)
            arguments = {"query": request.query or request.text}
            return ToolCall("search_products", json.dumps(arguments), "search")
        # Deliberately attempt the labelled priority even if the tool wasn't offered.
        return ToolCall("choose_product", json.dumps({"priority": target["priority"]}), "choice")

    planner = Planner("diagnostic", correct_priority, fallback=True)
    with patch.object(agent, "get_planner", return_value=planner):
        result = compact(send_turn(client, case["id"], target, expected))
    if not setup and result["agent"]["visible_ids"] != recorded[case["id"], 1]["agent"]["visible_ids"]:
        raise ValueError(f"First search changed the candidates in {case['id']}")
    return {"episode": case["id"], "offers": offers, "response": result}


def record(directory):
    local = directory / "local.jsonl"
    header, *rows = load_queries(local)
    if header["planner_sha256"] != planner_digest() or header["task_sha256"] != sha(TASKS):
        raise ValueError("Run the local control on the same code and task set first")
    recorded = {(r["episode"], r["turn"]): r["response"] for r in rows}
    cases = choice_cases(expand(load_queries(TASKS)))
    destination = directory / "choice-probe.jsonl"
    tmp = destination.with_suffix(".partial")
    with tmp.open("w", encoding="utf-8") as stream, agent_client(PROFILE) as client:
        print(json.dumps({"provider": "labelled_priority", "local_sha256": sha(local)}), file=stream)
        for case in cases:
            row = probe(client, case, recorded)
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=stream)
    tmp.replace(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, default=Path("backend/.artifacts/eval/generalization"))
    record(parser.parse_args().dir)
