"""Publish only the reviewed public projection from protected GitHub main.

The default is a local, offline preflight. Provider writes require --publish,
an exact expected commit, a main-branch Actions context and an explicit gate.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any, Callable

from scripts.verify_projection import DATASET, ROOT, main as verify_projection
from szl_forum_corpus.cli import may_publish, read_records
from szl_forum_corpus.release_validation import (
    parse_strict_json_bytes, validate_release_contract,
)


REPO_ID = "SZLHOLDINGS/szl-science-forum-corpus"
SOURCE_INPUT = ROOT / "examples" / "operator_topics.jsonl"
HEX_40 = re.compile(r"^[0-9a-f]{40}$")
# Presentation only. See docs/CORPUS_AUTOMATION.md for the pinned origin.
# The SSH signature binds a path list, so verify the seven files independently.
HOLO_SHA256 = {
    "assets/holo_stats_3d.svg": "06535a25a4f3404ca8e9ef11b5148b90983f41627bd20098eed0b408d0052cd3",
    "holo/banner.svg": "88d3dd61cf5db7d7f2afe824771261aa2b93c676bc85d6dba4de752c33da1a59",
    "holo/chain.svg": "d368b8dfe4f7e86f14e9d3d766de995ebe08c0ed7724d597ab3fe7c70563768b",
    "holo/holo-manifest-v1-1.json": "62fc1f7736a87bae15a97eaa33f77863937ec9702cdf54290a797dd967c02d20",
    "holo/holo-manifest-v1-1.json.sig": "f4612275c01853e8e12adb1dd64baa40724061e2a1c2f44f0873675a05ef6ce8",
    "holo/metrics.svg": "945aab5c5b53560301477b4027969fb5223b12aff1b2a30d9becadce932e0a7e",
    "holo/receipt-chain-3d-v1-1.svg": "7f260b6a305df371c18dd393f4f795af07a6ef5c5e6f1dfffb9254f28045e366",
}
# Presentation and Hub metadata bound to the 2026-12-24 public snapshot.
CARD_SHA256 = {
    "README.md": "7325e731628ca9eb3a6241a3c3721ebcea021b23567b5ce54a8c5473782401ef",
    "assets/szl-card/org-context.svg": "e6b57ebb6da9a3f30d5868e6dd93b43145f89a220ebeb1e7b11b06f054258154",
    "croissant.json": "ea68ad32a7ebf37d0a4f67e12d9d42789bad63a7ed2c92449c1a1da9ea0ef92c",
}
PUBLIC_FILE_NAMES = frozenset({
    "README.md", "graph.json", "hypotheses.json", "manifest.json", "needs.json",
    "second_brain.candidates.jsonl", "sources.public.jsonl", "croissant.json",
    "assets/szl-card/mesh-receipts.svg", "assets/szl-card/org-context.svg",
    *HOLO_SHA256,
})
GENERATED_FILE_NAMES = frozenset({
    "graph.json", "hypotheses.json", "needs.json",
    "second_brain.candidates.jsonl", "sources.public.jsonl",
})


def _provider_call(stage: str, operation: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """Keep the failing provider stage without printing response bodies or credentials."""
    try:
        return operation(*args, **kwargs)
    except Exception as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        code = f" HTTP {status}" if isinstance(status, int) else ""
        raise ValueError(f"{stage}: provider {type(exc).__name__}{code}") from None


def _validate_public_files(files: dict[str, bytes]) -> None:
    """Validate the provider payload independently from deterministic generation."""
    if set(files) != PUBLIC_FILE_NAMES or any(not isinstance(data, bytes) for data in files.values()):
        raise ValueError("unexpected dataset file inventory")
    for name, digest in {**HOLO_SHA256, **CARD_SHA256}.items():
        if hashlib.sha256(files[name]).hexdigest() != digest:
            raise ValueError(f"reviewed card digest mismatch: {name}")
    manifest = parse_strict_json_bytes(files["manifest.json"], "manifest")
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    if manifest.get("model_training_authorized") is not False:
        raise ValueError("training authority drifted")
    if manifest.get("source_records_withheld") != 0:
        raise ValueError("withheld records cannot enter the Hugging Face mirror")
    expected_hashes = {
        name: hashlib.sha256(files[name]).hexdigest() for name in sorted(GENERATED_FILE_NAMES)
    }
    if manifest.get("files_sha256") != expected_hashes:
        raise ValueError("manifest generated-file inventory or digest mismatch")
    validate_release_contract(manifest, files["sources.public.jsonl"])


def public_files() -> dict[str, bytes]:
    if verify_projection() != 0:
        raise ValueError("committed dataset differs from its deterministic source")
    records = read_records(SOURCE_INPUT)
    if not all(may_publish(record) for record in records):
        raise ValueError("source index includes a withheld or unreviewed record")
    files = {
        path.relative_to(DATASET).as_posix(): path.read_bytes()
        for path in DATASET.rglob("*") if path.is_file()
    }
    _validate_public_files(files)
    return files


def _local_git_sha() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.strip()


def source_files(expected_sha: str) -> dict[str, bytes]:
    """Bind every reviewed local byte to an immutable Git commit before I/O."""
    if not HEX_40.fullmatch(expected_sha) or expected_sha != _local_git_sha():
        raise ValueError("source SHA differs from checked-out commit")
    files = public_files()
    for name, expected in files.items():
        actual = subprocess.run(
            ["git", "show", f"{expected_sha}:dataset/{name}"], cwd=ROOT,
            check=True, capture_output=True,
        ).stdout
        if actual != expected:
            raise ValueError("working projection differs from exact Git source bytes")
    return files


def _current_main_sha() -> str:
    lines = subprocess.run(
        ["git", "ls-remote", "--exit-code", "origin", "refs/heads/main"],
        cwd=ROOT, check=True, capture_output=True, text=True,
    ).stdout.splitlines()
    if len(lines) != 1:
        raise ValueError("current remote main could not be established")
    fields = lines[0].split()
    if len(fields) != 2 or fields[1] != "refs/heads/main" or not HEX_40.fullmatch(fields[0]):
        raise ValueError("current remote main could not be established")
    return fields[0]


def _provider_file_bytes(name: str, revision: str, token: str, stage: str) -> bytes:
    from huggingface_hub import hf_hub_download

    path = Path(_provider_call(stage, hf_hub_download,
        repo_id=REPO_ID, repo_type="dataset", filename=name,
        revision=revision, token=token
    ))
    return path.read_bytes()


def _read_back(api, revision: str, files: dict[str, bytes], token: str) -> None:
    info = _provider_call("read_back_info", api.dataset_info, REPO_ID, revision=revision)
    if info.sha != revision or info.private:
        raise ValueError("provider revision or visibility mismatch")
    observed = {entry.rfilename for entry in info.siblings}
    if observed - (set(files) | {".gitattributes"}) or set(files) - observed:
        raise ValueError("provider file inventory mismatch")
    for name, expected in files.items():
        if _provider_file_bytes(name, revision, token, "read_back_file") != expected:
            raise ValueError(f"provider byte mismatch: {name}")


def publish(files: dict[str, bytes], expected_sha: str, expected_hf_sha: str) -> dict:
    if not HEX_40.fullmatch(expected_sha) or expected_sha != _local_git_sha():
        raise ValueError("expected Git commit differs from checked-out source")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise ValueError("provider publication requires GitHub main")
    if os.environ.get("GITHUB_SHA") != expected_sha:
        raise ValueError("GitHub Actions source SHA mismatch")
    if os.environ.get("GITHUB_EVENT_NAME") != "workflow_dispatch" or os.environ.get("GITHUB_ACTIONS") != "true":
        raise ValueError("publication requires manual GitHub Actions dispatch")
    if not HEX_40.fullmatch(expected_hf_sha) or expected_hf_sha == "0" * 40:
        raise ValueError("expected Hub parent must be an exact commit SHA")
    if os.environ.get("SZL_HF_PUBLISH_APPROVED") != "1":
        raise ValueError("explicit publication gate is absent")
    token = os.environ.get("HF_CORPUS_PUBLISH_TOKEN")
    if not token:
        raise ValueError("HF_CORPUS_PUBLISH_TOKEN is unavailable")
    if token != token.strip():
        raise ValueError("HF_CORPUS_PUBLISH_TOKEN has surrounding whitespace")
    if files != source_files(expected_sha):
        raise ValueError("publication bytes differ from exact reviewed Git source")
    if _current_main_sha() != expected_sha:
        raise ValueError("publication source is no longer current remote main")

    from huggingface_hub import CommitOperationAdd, HfApi

    api = HfApi(token=token)
    identity = _provider_call("authenticate", api.whoami)
    if not isinstance(identity, dict) or not identity.get("name"):
        raise ValueError("authenticate: provider returned no account identity")
    exists = _provider_call("repo_exists", api.repo_exists, REPO_ID, repo_type="dataset")
    if not exists:
        raise ValueError("canonical Hugging Face dataset does not exist; creation requires separate review")
    before = _provider_call("inspect_before", api.dataset_info, REPO_ID)
    if before.private:
        raise ValueError("existing dataset is private; visibility change requires separate review")
    if not isinstance(before.sha, str) or not HEX_40.fullmatch(before.sha):
        raise ValueError("provider did not return an exact existing commit SHA")
    if before.sha != expected_hf_sha:
        raise ValueError("reviewed Hub parent changed before publication")
    existing = {entry.rfilename for entry in before.siblings}
    if existing - (set(files) | {".gitattributes"}):
        raise ValueError("existing dataset contains unreviewed extra files")

    changed = [
        name for name in sorted(files)
        if name not in existing
        or _provider_file_bytes(name, before.sha, token, "inspect_file") != files[name]
    ]
    # Preserve out-of-band card assets. A new render needs a fresh source review.
    if HOLO_SHA256.keys() & set(changed):
        raise ValueError("provider card assets differ from reviewed snapshot")
    if _current_main_sha() != expected_sha:
        raise ValueError("publication source changed before provider commit")
    if changed:
        # Upload the bytes checked by public_files(), rather than rereading a
        # path that may change between preflight and the provider commit.
        operations = [
            CommitOperationAdd(path_in_repo=name, path_or_fileobj=io.BytesIO(files[name]))
            for name in changed
        ]
        commit = _provider_call("create_commit", api.create_commit,
            repo_id=REPO_ID, repo_type="dataset", operations=operations,
            commit_message=f"Mirror exact GitHub source {expected_sha}",
            parent_commit=before.sha,
        )
        revision = commit.oid
        if not isinstance(revision, str) or not HEX_40.fullmatch(revision):
            raise ValueError("provider did not return an exact commit SHA")
        state = "PUBLISHED_AND_READ_BACK"
    else:
        revision = before.sha
        state = "UNCHANGED_AND_READ_BACK"
    _read_back(api, revision, files, token)
    after = _provider_call("inspect_after", api.dataset_info, REPO_ID)
    actual = {entry.rfilename for entry in after.siblings}
    if after.sha != revision or after.private or actual - (set(files) | {".gitattributes"}) or set(files) - actual:
        raise ValueError("provider head or visibility changed after pinned readback; reconcile before retry")
    if _current_main_sha() != expected_sha:
        raise ValueError("source advanced after pinned readback; reconcile before retry")
    return {
        "state": state,
        "source_git_sha": expected_sha,
        "dataset": REPO_ID,
        "hf_revision": revision,
        "changed_files": changed,
        "files_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--expected-sha", default="")
    parser.add_argument("--expected-hf-sha", default="")
    args = parser.parse_args(argv)
    try:
        files = public_files()
        if not args.publish:
            print(json.dumps({
                "state": "READY_NO_PROVIDER_WRITE",
                "dataset": REPO_ID,
                "source_git_sha": _local_git_sha(),
                "files_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
            }, sort_keys=True))
            return 0
        print(json.dumps(publish(files, args.expected_sha, args.expected_hf_sha), sort_keys=True))
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        # Provider exceptions can contain request headers or response bodies.
        print(f"ERROR: provider operation failed ({type(exc).__name__})", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
