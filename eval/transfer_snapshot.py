"""Reproduce an archived policy in a temporary copy. The working tree stays on the release version."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from .context_protocol import FILTERS, INTERRUPTIONS, ROLES, STUDIES
from .generalization import sha
from .transfer import ARMS, ARTIFACT, SAVED
from .transfer_protocol import ROOT
from .transfer_report import FINAL, SUITES

VERSIONS = SAVED / "versions"
CONTEXTS = {study.name: study.archive for study in (*STUDIES, ROLES, FILTERS, INTERRUPTIONS)}
CONTEXTS["returns"] = ROOT / "eval/results/returns"
CONTEXTS["bindings"] = ROOT / "eval/results/bindings"
CONTEXTS["reopens"] = ROOT / "eval/results/reopens"
CONTEXTS["ordinals"] = ROOT / "eval/results/ordinals"
CONTEXTS["limits"] = ROOT / "eval/results/limits"
CONTEXTS["intervals"] = ROOT / "eval/results/intervals"
CONTEXTS["reviews"] = ROOT / "eval/results/reviews"
CONTEXTS["transitions"] = ROOT / "eval/results/transitions"
CONTEXTS["boundaries"] = ROOT / "eval/results/boundaries"
CONTEXTS["switches"] = ROOT / "eval/results/switches"
SESSION_PARENTS = {
    "navigation": "switches",
    "journeys": "navigation",
    "renewals": "journeys",
    "references": "renewals",
    "itineraries": "references",
    "pointers": "itineraries",
    "discourse": "pointers",
    "conditions": "discourse",
    "clauses": "conditions",
    "evidence": "clauses",
    "inventory": "evidence",
}
for study in SESSION_PARENTS:
    CONTEXTS[study] = ROOT / "eval/results" / study
# The seventh release also changed the private socket startup helper.
# It predates including that file in each study's own manifest.
SUPPORT = {
    # The session release moved the preceding branching study behind an
    # archived command. Its tests now import this dispatcher too.
    "navigation": {
        "eval/reopen_study.py": "aee7d5019a9df172263f337fc83b0421a74369360b67379cefd74e3d7c0f9286"
    },
    "topics": {"eval/service.py": "87a8aa89c55f5a1aa108eca4974fd075143af42ff646053161207ef8795e94bc"},
}


def manifest(version):
    if version in CONTEXTS:
        meta = json.loads((CONTEXTS[version] / "protocol.json").read_bytes())
        if version in SESSION_PARENTS:
            return {
                **manifest(SESSION_PARENTS[version]),
                **SUPPORT.get(version, {}),
                **meta["code_sha256"],
                **(
                    {"backend/data/review_policy.npz": meta["review_sha256"]}
                    if "review_sha256" in meta
                    else {}
                ),
                **{
                    "eval/" + p: value
                    for p, value in meta["measurements"].items()
                    if not p.startswith("../")
                },
            }
        return {
            **manifest("original"),
            **SUPPORT.get(version, {}),
            **meta["code_sha256"],
            **{"eval/" + p: digest for p, digest in meta["study_sha256"].items()},
            "backend/data/policy.npz": meta["readout_sha256"],
            "backend/data/context_policy.npz": meta["context_sha256"],
            **(
                {"backend/data/review_policy.npz": meta["review_sha256"]} if "review_sha256" in meta else {}
            ),
            **(
                {"backend/data/ordinal_policy.npz": meta["ordinal_sha256"]}
                if "ordinal_sha256" in meta
                else {}
            ),
        }
    if version == "original":
        path = VERSIONS / "original.json"
        meta = json.loads((SAVED / "protocol.json").read_bytes())
        if sha(path) != meta["original_snapshot_manifest_sha256"]:
            raise ValueError("Original snapshot manifest changed")
        return {
            p: value
            for p, value in json.loads(path.read_bytes())["files"].items()
            if p.startswith(("backend/", "eval/")) and p.endswith(".py")
        }
    meta = json.loads((SUITES[version][1] / "protocol.json").read_bytes())
    # Unmodified runner imports (the catalog reader, dataset and historical
    # scorer) are covered by the earlier manifest.
    return {
        **manifest("original"),
        **meta["code_sha256"],
        "backend/data/policy.npz": meta["readout_sha256"],
    }


@contextmanager
def snapshot(version, *, initial_heads=False):
    """Restore only runtime and evaluation sources. Models, indexes and images are shared read-only."""
    expected = manifest(version)
    release = json.loads((FINAL / "protocol.json").read_bytes())
    if initial_heads:
        if version != "final":
            raise ValueError("The head comparison requires the final executor")
        expected["backend/data/policy.npz"] = release["readout_control_sha256"]
    root = ROOT / ARTIFACT
    root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root, prefix="snapshot-") as folder:
        destination = Path(folder)
        for name in sorted(
            set().union(*(manifest(name) for name in CONTEXTS))
            | set(manifest("final"))
            | set(expected)
            | {"eval/transfer.py", "eval/eval_agent.py"}
        ):
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, target)
        # Walk backward through the context releases to the requested service.
        # The latest versions share the context checkpoint. The
        # ordinal readout has its own digest and loads only where declared.
        if version in {
            "reviews",
            "transitions",
            "boundaries",
            "switches",
            "navigation",
            "journeys",
            "renewals",
            "references",
            "itineraries",
            "pointers",
            "discourse",
            "conditions",
            "clauses",
            "evidence",
        }:
            checkpoint = "navigation" if version == "switches" else version
            shutil.copyfile(
                CONTEXTS[checkpoint] / "versions/review_policy.npz",
                destination / "backend/data/review_policy.npz",
            )
        if version not in {
            "bindings",
            "reopens",
            "ordinals",
            "limits",
            "intervals",
            "reviews",
            "transitions",
            "boundaries",
            "switches",
            *SESSION_PARENTS,
        }:
            weights = CONTEXTS.get(version, CONTEXTS["context"])
            shutil.copyfile(
                weights / "versions" / "context_policy.npz", destination / "backend/data/context_policy.npz"
            )
        patches = []
        for name, source in reversed(CONTEXTS.items()):
            patches.append(source / "versions" / (name + ".patch"))
            if name == version:
                break
        if version not in CONTEXTS:
            patches.append(VERSIONS / "final.patch")
        if initial_heads or version not in {"original", "final", *CONTEXTS}:
            shutil.copyfile(VERSIONS / "initial-policy.npz", destination / "backend/data/policy.npz")
        if version not in {"original", "final", *CONTEXTS}:
            patches.append(VERSIONS / "guard.patch")
        if version not in {"guard", "final", *CONTEXTS}:
            patches.append(VERSIONS / f"{version}.patch")
        for patch in patches:
            subprocess.run(
                [
                    "git",
                    "apply",
                    "--no-index",
                    "--unidiff-zero",
                    "--directory=" + str(destination.relative_to(ROOT)),
                    str(patch),
                ],
                cwd=ROOT,
                check=True,
            )
        expected.update(
            {"eval/transfer.py": release["runner_sha256"], "eval/eval_agent.py": release["scorer_sha256"]}
        )
        for name, checksum in expected.items():
            if sha(destination / name) != checksum:
                raise ValueError(f"Failed to restore {name} for {version}")
        for name in (
            "dataset",
            "backend/data/catalog",
            "backend/data/clarification.json",
            "backend/.artifacts/indexes",
            "backend/.artifacts/ltr",
            "backend/.artifacts/personalization",
        ):
            path = destination / name
            path.parent.mkdir(exist_ok=True, parents=True)
            path.symlink_to(ROOT / name, target_is_directory=(ROOT / name).is_dir())
        yield destination


def replay_module(version, module, *args):
    """Run a frozen study with the associated service and a fresh temporary import root."""
    from scripts.replay_filter_release import supply_inputs

    with snapshot(version) as root:
        supply_inputs(ROOT / "eval", root / "eval")
        # A study can seal a diagnostic script as well as the serving code.
        # Apply its reverse diff only to private copies inside the snapshot.
        patch = CONTEXTS[version] / "versions/scripts.patch" if version in SESSION_PARENTS else None
        # A paired audit records the previous *service* on the new tasks.
        # It uses the caller's measurement script for both runs.
        capture = module == "scripts.audit_renewal_memory" and "--previous" in args
        if patch and patch.is_file() and not capture:
            shutil.copytree(
                ROOT / "scripts", root / "scripts", ignore=shutil.ignore_patterns("__pycache__")
            )
            subprocess.run(
                [
                    "git",
                    "apply",
                    "--no-index",
                    "--unidiff-zero",
                    "--directory=" + str(root.relative_to(ROOT)),
                    str(patch),
                ],
                cwd=ROOT,
                check=True,
            )
        else:
            (root / "scripts").symlink_to(ROOT / "scripts", target_is_directory=True)
        if version in SESSION_PARENTS:
            (root / "tests").symlink_to(ROOT / "tests", target_is_directory=True)
        subprocess.run(
            [sys.executable, "-m", module, *args],
            cwd=root,
            check=True,
            env=dict(os.environ, PYTHONPATH=".", PYTHONDONTWRITEBYTECODE="1"),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=SUITES, default="final")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Restore all versions and verify source hashes")
    mode.add_argument("--arm", choices=(*ARMS, "initial-heads"))
    parser.add_argument("--dir", type=Path, default=ARTIFACT / "reproduction")
    args = parser.parse_args()
    if args.check:
        for name in ["original", *SUITES, "initial-heads", *CONTEXTS]:
            initial = name == "initial-heads"
            version = "final" if initial else name
            with snapshot(version, initial_heads=initial) as folder:
                metadata = (
                    CONTEXTS[version]
                    if version in CONTEXTS
                    else SAVED
                    if version == "original"
                    else SUITES[version][1]
                )
                key = "original_planner_sha256" if version == "original" else "planner_sha256"
                meta = json.loads((metadata / "protocol.json").read_bytes())
                expected = meta["versions"][version] if version in SESSION_PARENTS else meta[key]
                if initial:
                    with (FINAL / "initial-heads" / "qwen.jsonl").open() as file:
                        expected = json.loads(next(file))["planner_sha256"]
                digest = subprocess.check_output(
                    [
                        sys.executable,
                        "-c",
                        "from eval.transfer import planner_digest; print(planner_digest())",
                    ],
                    cwd=folder,
                    env=dict(os.environ, PYTHONPATH=".", USE_MOCK_OPENAI="true"),
                    text=True,
                ).strip()
                if digest != expected:
                    raise ValueError(f"Unmatched planner revision for {name}")
                print(name, "verified")
        return
    source, archive, arms, _ = SUITES[args.suite]
    initial = args.arm == "initial-heads" and args.suite == "final"
    if not initial and args.arm not in arms:
        parser.error("No such arm in this suite")
    target = (args.dir / args.suite).resolve()
    if initial:
        target /= "initial-heads"
    if target.is_relative_to(SAVED.resolve()):
        parser.error("Reproduction output must be separate from the original study")
    protocol = json.loads((archive / "protocol.json").read_bytes())
    if sha(source) != protocol["task_sha256"]:
        raise ValueError("Changed evaluation tasks")
    original = args.arm.startswith("original-")
    policy = "qwen" if initial else args.arm
    with snapshot("original" if original else args.suite, initial_heads=initial) as folder:
        env = dict(
            os.environ,
            PYTHONPATH=".",
            USE_MOCK_OPENAI="true",
            HF_HUB_OFFLINE="1",
            AUTO_BUILD_INDEXES="false",
        )
        subprocess.run(
            [
                sys.executable,
                "-m",
                "eval.transfer",
                "--arm",
                policy,
                "--tasks",
                str(source),
                "--dir",
                str(target),
            ],
            cwd=folder,
            env=env,
            check=True,
        )
    with (target / (policy + ".jsonl")).open() as file:
        meta = json.loads(next(file))
    if initial:
        if meta["readout_sha256"] != protocol["readout_control_sha256"]:
            raise ValueError("Control must use the original heads")
        return
    key = "original_planner_sha256" if original else "planner_sha256"
    if meta["planner_sha256"] != protocol[key]:
        raise ValueError("Unmatched planner revision")


if __name__ == "__main__":
    main()
