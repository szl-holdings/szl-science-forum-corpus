import hashlib
import json
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.audit_hf import FILES
from scripts.publish_hf import CARD_SHA256, HOLO_SHA256, _provider_call, _validate_public_files, public_files, publish


SOURCE_SHA = "a" * 40
BEFORE_SHA = "b" * 40
AFTER_SHA = "c" * 40


class FakeDatasetApi:
    def __init__(self, files: dict[str, bytes], *, exists: bool = True, private: bool = False):
        self.files = dict(files)
        self.exists = exists
        self.private = private
        self.sha = BEFORE_SHA
        self.commits: list[dict] = []
        self.downloads: list[tuple[str, str]] = []

    def whoami(self):
        return {"name": "authorized-test-user"}

    def repo_exists(self, repo_id, *, repo_type):
        self._assert_target(repo_id, repo_type)
        return self.exists

    def dataset_info(self, repo_id, *, revision=None):
        self._assert_target(repo_id, "dataset")
        if revision is not None and revision != self.sha:
            raise AssertionError("publisher queried a stale or unexpected revision")
        return SimpleNamespace(
            sha=self.sha,
            private=self.private,
            siblings=[SimpleNamespace(rfilename=name) for name in self.files],
        )

    def create_commit(self, *, repo_id, repo_type, operations, commit_message, parent_commit):
        self._assert_target(repo_id, repo_type)
        if parent_commit != self.sha:
            raise AssertionError("publisher omitted exact parent binding")
        uploaded = {operation.path_in_repo: operation.path_or_fileobj.read() for operation in operations}
        self.commits.append({"files": uploaded, "parent": parent_commit, "message": commit_message})
        self.files.update(uploaded)
        self.sha = AFTER_SHA
        return SimpleNamespace(oid=self.sha)

    @staticmethod
    def _assert_target(repo_id, repo_type):
        if (repo_id, repo_type) != ("SZLHOLDINGS/szl-science-forum-corpus", "dataset"):
            raise AssertionError("publisher used a noncanonical target")


def fake_hub(api: FakeDatasetApi, directory: str) -> ModuleType:
    module = ModuleType("huggingface_hub")
    module.HfApi = lambda *, token: api

    def operation_add(*, path_in_repo, path_or_fileobj):
        return SimpleNamespace(path_in_repo=path_in_repo, path_or_fileobj=path_or_fileobj)

    def download(*, repo_id, repo_type, filename, revision, token):
        api._assert_target(repo_id, repo_type)
        if revision != api.sha:
            raise AssertionError("publisher downloaded from a mutable or unexpected revision")
        api.downloads.append((filename, revision))
        path = Path(directory) / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(api.files[filename])
        return str(path)

    module.CommitOperationAdd = operation_add
    module.hf_hub_download = download
    return module


class ProviderGateTests(unittest.TestCase):
    def test_provider_error_names_stage_without_echoing_response(self):
        class RejectedRequest(Exception):
            response = type("Response", (), {"status_code": 400})()

        def reject():
            raise RejectedRequest("secret-bearing response text")

        with self.assertRaisesRegex(ValueError, "inspect_before: provider RejectedRequest HTTP 400") as caught:
            _provider_call("inspect_before", reject)
        self.assertNotIn("secret-bearing", str(caught.exception))

    def test_offline_preflight_has_only_reviewed_metadata(self):
        files = public_files()
        self.assertEqual(len(files), 17)
        self.assertEqual(set(files), FILES)
        self.assertIn("README.md", files)
        self.assertNotIn(b"Following my earlier", files["sources.public.jsonl"])
        manifest = json.loads(files["manifest.json"])
        self.assertFalse(manifest["model_training_authorized"])
        self.assertEqual(manifest["source_records_withheld"], 0)
        _validate_public_files(files)

    def test_card_only_added_the_reviewed_holo_section(self):
        files = public_files()
        card = files["README.md"]
        self.assertEqual(hashlib.sha256(card).hexdigest(), CARD_SHA256["README.md"])
        self.assertIn(b"<!-- HOLO3D:v1 -->", card)
        self.assertIn(b"**Stage:** Training unauthorized", card)
        self.assertIn(b"This is not a forum scrape", card)
        self.assertIn(b"## Personal data statement", card)
        self.assertNotIn(b"assets/szl-card/mesh-receipts.svg", card)
        manifest = json.loads(files["holo/holo-manifest-v1-1.json"])
        self.assertEqual(manifest["repo"], "SZLHOLDINGS/szl-science-forum-corpus")
        self.assertEqual(manifest["kind"], "dataset")
        self.assertEqual(manifest["head"], "e62f0b27848cada1fde74cf2403a08c398ee6580")
        # The signed path list predates croissant.json; that file is digest-bound separately.
        self.assertEqual(set(manifest["artifacts"]), (FILES - HOLO_SHA256.keys() - {"croissant.json"}) |
                         {".gitattributes", "assets", "assets/szl-card"})

    def test_every_adopted_asset_is_digest_bound(self):
        files = public_files()
        self.assertEqual(len(HOLO_SHA256), 7)
        self.assertEqual(len(CARD_SHA256), 3)
        for name in {**HOLO_SHA256, **CARD_SHA256}:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "card digest mismatch"):
                _validate_public_files({**files, name: files[name] + b"x"})

    def test_adoption_never_writes_or_recreates_card_assets(self):
        files = public_files()
        api = FakeDatasetApi(files)
        result = self._publish_with_fake(api, files)
        self.assertEqual(result["state"], "UNCHANGED_AND_READ_BACK")
        self.assertEqual(api.commits, [])
        self.assertEqual(len(api.downloads), 2 * len(files))
        for missing in (True, False):
            with self.subTest(missing=missing):
                api = FakeDatasetApi({**files, "README.md": b"old"})
                if missing:
                    del api.files["holo/banner.svg"]
                else:
                    api.files["holo/banner.svg"] += b"new render"
                with self.assertRaisesRegex(ValueError, "provider card assets differ"):
                    self._publish_with_fake(api, files)
                self.assertEqual(api.commits, [])

    def test_release_contract_mutations_fail_closed(self):
        files = public_files()
        manifest = json.loads(files["manifest.json"])
        sources = files["sources.public.jsonl"]
        mutations = []
        missing_contract = json.loads(json.dumps(manifest))
        del missing_contract["release_contract"]
        mutations.append(missing_contract)
        changed_row_hash = json.loads(json.dumps(manifest))
        changed_row_hash["release_contract"]["records"][0]["row_sha256"] = "0" * 64
        mutations.append(changed_row_hash)
        changed_forge_pin = json.loads(json.dumps(manifest))
        changed_forge_pin["release_contract"]["forge_disjoint_reference"]["validator"]["sha256"] = "0" * 64
        mutations.append(changed_forge_pin)
        training_enabled = json.loads(json.dumps(manifest))
        training_enabled["model_training_authorized"] = True
        mutations.append(training_enabled)
        for mutation in mutations:
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                payload = dict(files)
                payload["manifest.json"] = (
                    json.dumps(mutation, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
                ).encode("utf-8")
                _validate_public_files(payload)

        rows = [json.loads(line) for line in sources.splitlines()]
        rows[0]["unreviewed_extra"] = "value"
        extra_field = b"".join(
            (json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8")
            for row in rows
        )
        extra_manifest = json.loads(json.dumps(manifest))
        extra_digest = hashlib.sha256(extra_field).hexdigest()
        extra_manifest["public_source_records_sha256"] = extra_digest
        extra_manifest["files_sha256"]["sources.public.jsonl"] = extra_digest
        payload = dict(files)
        payload["sources.public.jsonl"] = extra_field
        payload["manifest.json"] = (
            json.dumps(extra_manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        ).encode("utf-8")
        with self.assertRaisesRegex(ValueError, "fields differ"):
            _validate_public_files(payload)

    def test_publish_rejects_wrong_commit_before_provider_import(self):
        with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA):
            with self.assertRaisesRegex(ValueError, "expected Git commit"):
                publish({}, "0" * 40, BEFORE_SHA)

    def test_publish_rejects_nonmain_and_missing_explicit_gate(self):
        with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA), patch.dict("os.environ", {"GITHUB_REF": "refs/heads/feature"}):
            with self.assertRaisesRegex(ValueError, "GitHub main"):
                publish({}, SOURCE_SHA, BEFORE_SHA)
        with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA), patch.dict("os.environ", {"GITHUB_REF": "refs/heads/main", "GITHUB_SHA": SOURCE_SHA, "GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_ACTIONS": "true", "SZL_HF_PUBLISH_APPROVED": ""}):
            with self.assertRaisesRegex(ValueError, "explicit publication gate"):
                publish({}, SOURCE_SHA, BEFORE_SHA)

    def _publish_with_fake(
        self, api: FakeDatasetApi, files: dict[str, bytes], *,
        admitted_files: dict[str, bytes] | None = None,
        main_shas: list[str] | None = None,
        expected_hf_sha: str = BEFORE_SHA,
    ) -> dict:
        with tempfile.TemporaryDirectory() as directory:
            module = fake_hub(api, directory)
            environment = {
                "GITHUB_REF": "refs/heads/main",
                "GITHUB_SHA": SOURCE_SHA,
                "SZL_HF_PUBLISH_APPROVED": "1",
                "HF_CORPUS_PUBLISH_TOKEN": "test-token",
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "GITHUB_ACTIONS": "true",
            }
            with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA), \
                 patch("scripts.publish_hf.source_files", return_value=files if admitted_files is None else admitted_files), \
                 patch("scripts.publish_hf._current_main_sha", side_effect=main_shas or [SOURCE_SHA, SOURCE_SHA, SOURCE_SHA]), \
                 patch.dict("os.environ", environment), patch.dict(sys.modules, {"huggingface_hub": module}):
                return publish(files, SOURCE_SHA, expected_hf_sha)

    def test_nonmanual_and_invalid_hub_parent_are_rejected_before_provider_access(self):
        base = {"GITHUB_REF": "refs/heads/main", "GITHUB_SHA": SOURCE_SHA,
                "GITHUB_ACTIONS": "true", "SZL_HF_PUBLISH_APPROVED": "1"}
        with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA):
            for event in ("push", "pull_request", ""):
                with self.subTest(event=event), patch.dict("os.environ", {**base, "GITHUB_EVENT_NAME": event}, clear=True):
                    with self.assertRaisesRegex(ValueError, "manual GitHub Actions"):
                        publish({}, SOURCE_SHA, BEFORE_SHA)
            with patch.dict("os.environ", {**base, "GITHUB_EVENT_NAME": "workflow_dispatch"}, clear=True):
                with self.assertRaisesRegex(ValueError, "exact commit SHA"):
                    publish({}, SOURCE_SHA, "main")

    def test_legacy_secret_cannot_authorize_publication(self):
        env = {"GITHUB_REF": "refs/heads/main", "GITHUB_SHA": SOURCE_SHA,
               "GITHUB_ACTIONS": "true", "GITHUB_EVENT_NAME": "workflow_dispatch",
               "SZL_HF_PUBLISH_APPROVED": "1", "HF_TOKEN": "legacy-test-token"}
        with patch("scripts.publish_hf._local_git_sha", return_value=SOURCE_SHA), patch.dict("os.environ", env, clear=True):
            with self.assertRaisesRegex(ValueError, "HF_CORPUS_PUBLISH_TOKEN is unavailable"):
                publish({}, SOURCE_SHA, BEFORE_SHA)

    def test_provider_head_advance_after_pinned_noop_readback_is_not_success(self):
        class RacingApi(FakeDatasetApi):
            def dataset_info(self, repo_id, *, revision=None):
                if revision is None and self.downloads:
                    self.sha = AFTER_SHA
                return super().dataset_info(repo_id, revision=revision)
        api = RacingApi({"README.md": b"same"})
        with self.assertRaisesRegex(ValueError, "provider head or visibility changed"):
            self._publish_with_fake(api, {"README.md": b"same"})
        self.assertEqual(api.commits, [])

    def test_source_advance_after_pinned_readback_is_not_success(self):
        api = FakeDatasetApi({"README.md": b"same"})
        with self.assertRaisesRegex(ValueError, "source advanced after pinned readback"):
            self._publish_with_fake(api, {"README.md": b"same"}, main_shas=[SOURCE_SHA, SOURCE_SHA, AFTER_SHA])
        self.assertEqual(api.commits, [])

    def test_reviewed_hub_parent_drift_blocks_download_and_commit(self):
        api = FakeDatasetApi({"README.md": b"old"})
        with self.assertRaisesRegex(ValueError, "reviewed Hub parent changed"):
            self._publish_with_fake(api, {"README.md": b"new"}, expected_hf_sha="f" * 40)
        self.assertEqual(api.downloads, [])
        self.assertEqual(api.commits, [])

    def test_unbound_source_bytes_are_rejected_before_provider_access(self):
        api = FakeDatasetApi({"README.md": b"old"})
        with self.assertRaisesRegex(ValueError, "publication bytes"):
            self._publish_with_fake(api, {"README.md": b"unreviewed"},
                                    admitted_files={"README.md": b"reviewed"})
        self.assertEqual(api.downloads, [])
        self.assertEqual(api.commits, [])

    def test_stale_main_is_rejected_before_provider_access(self):
        api = FakeDatasetApi({"README.md": b"old"})
        with self.assertRaisesRegex(ValueError, "current remote main"):
            self._publish_with_fake(api, {"README.md": b"reviewed"}, main_shas=["0" * 40])
        self.assertEqual(api.downloads, [])
        self.assertEqual(api.commits, [])

    def test_main_advancing_during_preflight_blocks_changed_and_noop_publication(self):
        files = {"README.md": b"reviewed"}
        for provider_card in (b"old", files["README.md"]):
            with self.subTest(provider_card=provider_card):
                api = FakeDatasetApi({"README.md": provider_card})
                with self.assertRaisesRegex(ValueError, "changed before provider commit"):
                    self._publish_with_fake(api, files, main_shas=[SOURCE_SHA, "0" * 40])
                self.assertEqual(api.commits, [])

    def test_missing_canonical_dataset_fails_without_creation(self):
        api = FakeDatasetApi({}, exists=False)
        with self.assertRaisesRegex(ValueError, "canonical Hugging Face dataset does not exist"):
            self._publish_with_fake(api, {"README.md": b"public"})
        self.assertEqual(api.commits, [])

    def test_existing_private_dataset_remains_private(self):
        api = FakeDatasetApi({"README.md": b"restricted"}, private=True)
        with self.assertRaisesRegex(ValueError, "existing dataset is private"):
            self._publish_with_fake(api, {"README.md": b"public"})
        self.assertEqual(api.commits, [])
        self.assertEqual(api.downloads, [])

    def test_identical_files_are_read_back_without_a_commit(self):
        files = {"README.md": b"public card", "manifest.json": b"{}"}
        api = FakeDatasetApi({**files, ".gitattributes": b"provider generated"})
        result = self._publish_with_fake(api, files)
        self.assertEqual(result["state"], "UNCHANGED_AND_READ_BACK")
        self.assertEqual(result["changed_files"], [])
        self.assertEqual(result["hf_revision"], BEFORE_SHA)
        self.assertEqual(api.commits, [])
        self.assertEqual({name for name, _ in api.downloads}, set(files))

    def test_only_changed_files_are_committed_and_read_back(self):
        files = {"README.md": b"public card", "manifest.json": b"new manifest", "needs.json": b"new needs"}
        api = FakeDatasetApi({"README.md": files["README.md"], "manifest.json": b"old manifest"})
        result = self._publish_with_fake(api, files)
        self.assertEqual(result["state"], "PUBLISHED_AND_READ_BACK")
        self.assertEqual(result["changed_files"], ["manifest.json", "needs.json"])
        self.assertEqual(result["hf_revision"], AFTER_SHA)
        self.assertEqual(len(api.commits), 1)
        self.assertEqual(api.commits[0]["parent"], BEFORE_SHA)
        self.assertEqual(api.commits[0]["message"], f"Mirror exact GitHub source {SOURCE_SHA}")
        self.assertEqual(api.commits[0]["files"], {
            "manifest.json": files["manifest.json"], "needs.json": files["needs.json"]
        })
        self.assertEqual(api.files["README.md"], files["README.md"])

    def test_changed_file_requires_exact_provider_readback(self):
        class TamperingApi(FakeDatasetApi):
            def create_commit(self, **kwargs):
                result = super().create_commit(**kwargs)
                self.files["README.md"] = b"different provider bytes"
                return result

        api = TamperingApi({"README.md": b"old"})
        with self.assertRaisesRegex(ValueError, "provider byte mismatch: README.md"):
            self._publish_with_fake(api, {"README.md": b"reviewed"})
        self.assertEqual(len(api.commits), 1)

    def test_unreviewed_provider_file_blocks_mutation(self):
        api = FakeDatasetApi({"README.md": b"old", "private-dump.json": b"restricted"})
        with self.assertRaisesRegex(ValueError, "unreviewed extra files"):
            self._publish_with_fake(api, {"README.md": b"new"})
        self.assertEqual(api.commits, [])


if __name__ == "__main__":
    unittest.main()
