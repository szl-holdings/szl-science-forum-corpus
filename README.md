# SZL Science Forum Corpus

This repository is a **source-linked research index and reproducible analysis kit** for science-workflow needs. The reviewed GitHub projection contains two topics authored by the SZL operator: #426 and an original summary of #396 supplied by the operator in this conversation. The forum page for #396 was not independently accessible. This is **not** a scrape of the Claude Science forum, a representative sample, or permission to redistribute other members' posts.

The collection boundary is deliberate. The forum redirects anonymous readers to sign-in, and direct JSON topic/category requests returned HTTP 403 on 2026-10-02. We have no documented bulk export or reuse grant. Do not route around those controls, collect private messages, or publish third-party post bodies. An approved site export and explicit use rights are prerequisites for expanding the source index or using post text for retrieval, benchmarks, or training.

<!-- szl:header v1 -->
<!-- Native identity: szl-brand@4309f6fce89179331b0b3ed8c99494e76c5be256; Orbit v2 icon. -->
<p>
  <a href="https://github.com/szl-holdings">
    <img src="https://raw.githubusercontent.com/szl-holdings/szl-brand/4309f6fce89179331b0b3ed8c99494e76c5be256/kit/logos/orbit-v2/suite/szl-icon-32.svg" alt="SZL Holdings — Orbit v2" width="32" height="32" />
  </a>
</p>

**Control before action. Evidence after.**

[Product](https://a-11-oy.com) · [Proof](https://a11oy.net) · [GitHub organization](https://github.com/szl-holdings)
<!-- /szl:header -->

The Python standard-library build accepts reviewed source metadata in JSONL and emits only an approved public projection. It deduplicates by source ID, counts independent *topics* rather than posts, retains source links for review, and labels opportunities as exploratory. Proposed need concepts without an admitted source remain separate nodes with zero observed topics. Unapproved/member-only records are counted as withheld but never copied into the public outputs. The manifest binds public source rows, opportunity definitions, generator, schema, and per-file hashes without hashing private review attribution. Its release contract separately names Apache-2.0 for original SZL summaries and annotations and records each linked source's reviewed content license or explicit absence. It also binds each public row, its thread family, and a reference-only input fingerprint for SZL Forge's `sha256-canonical-chat-input-v1` exact-overlap profile. The contract pins the validator's revision, path, digest, merged PR #673, and merge commit. The fingerprint does not authorize training and cannot detect paraphrases. The temporal split remains `UNKNOWN` until an admitted `szl-research-splits-v1` manifest establishes family separation and time ordering; forum-wide coverage and the pilot post revision remain unestablished.

The tooling needs Python 3.11 or newer and only the standard library; CI runs the suite on Ubuntu and Windows with Python 3.11 to 3.14. The commands below run from a checkout without installing anything. To install the package and its `python -m szl_forum_corpus` CLI into an environment, use `python -m pip install -e ".[test]"`; the `test` extra is empty because the suite is standard-library `unittest`.

## Scope and data boundary

This repository is a source-linked research index and reproducible analysis kit for science-workflow needs. The reviewed GitHub projection contains two topics authored by the SZL operator: #426 and an original summary of #396 supplied by the operator in this conversation. The forum page for #396 was not independently accessible. Clinical use, PHI, and patient-data status are UNKNOWN; the excerpt makes no non-clinical claim.

The forum redirects anonymous readers to sign-in, and direct JSON topic/category requests returned HTTP 403 on 2026-10-02. There is no documented bulk export or reuse grant. Bypassing these controls, collecting private messages, and publishing third-party post bodies are prohibited. An approved site export and explicit use rights are prerequisites for expanding the source index or using post text for retrieval, benchmarks, or training. Unapproved or member-only records are counted as withheld and are never copied into public outputs. Real exports and their receipts stay in restricted storage outside Git and Hub upload directories.

## What this is NOT

- It is not a scrape of the Claude Science forum, a representative sample, or permission to redistribute other members' posts.
- It does not establish forum-wide coverage or reuse rights; the offline export audit checks only the declared set.
- It does not establish a temporal split: the split remains `UNKNOWN` until an admitted `szl-research-splits-v1` manifest establishes family separation and time ordering.
- Its reference-only fingerprint does not authorize training and cannot detect paraphrases.
- The pilot post revision remains unestablished.

```powershell
python -m unittest discover -s tests -v
python -m szl_forum_corpus validate examples/operator_topics.jsonl
python -m szl_forum_corpus build examples/operator_topics.jsonl --out build --as-of 2026-10-02
python -B -m scripts.verify_projection
```

An [offline export audit](docs/OFFLINE_EXPORT_AUDIT.md) is ready for a permitted
local export. It checks declared topic and post IDs, exact file hashes, truncated
hydration, duplicates and unresolved counters, and emits a receipt without post
text. Run its synthetic example with
`python -B -m szl_forum_corpus.export_audit examples/export-audit-synthetic --out build/synthetic-export-audit.json`.
This checks the declared set; it does not establish forum-wide coverage or reuse
rights. Real exports and their receipts stay in restricted storage outside Git
and Hub upload directories.

The [offline research split auditor](docs/RESEARCH_SPLIT_AUDIT.md) checks declared
thread, author, paper and duplicate families across discovery, development and
held-out splits. It also checks strict time ordering and preserves unknown
metadata. Original synthetic examples demonstrate both a clean declaration and
a transitive leakage failure; they do not qualify a research corpus.

The [corpus admission composer](docs/CORPUS_ADMISSION.md) binds the exact public
release, rights boundary, Forge input fingerprints, evidence minimums, and an
optional split audit into one deterministic receipt. The committed two-topic
pilot is `INVALID` for model-training review: training is explicitly excluded,
record-scoped training rights are absent, the operational evidence floors are
not met, and no revision-bound source inventory or admitted split exists. The
receipt records the missing evidence as `UNKNOWN` instead of inferring it. It
does not train, publish, deploy, or grant execution authority.

[Corpus automation](docs/CORPUS_AUTOMATION.md) publishes the reviewed projection
after owner-merged source changes and independently checks the seven GitHub/Hub
files after publication and daily. It preserves source/provider revision receipts,
returns nonzero for drift or unavailable evidence, and performs no forum scraping,
model training or automatic retrieval admission.

[Private OneDrive snapshots](docs/ONEDRIVE_BACKUPS.md) provide a bounded Windows
backup of immutable public source with per-file hashes and explicit client sync
states. The helper preserves originals and keeps local staging, client sync and
cloud restore as separate evidence.

The [repeatable backup runner](docs/ONEDRIVE_BACKUP_RUNNER.md) reuses validated
snapshots, serializes cooperating jobs, pins the provider executable, requests
immutable cloud copies and records independent readback or explicit failure.

A [bounded Killinchu dataset audit](docs/KILLINCHU_DATASET_AUDIT_2026-10-03.md)
connects these contracts to the public OSINT archive. It covers all 300 records
in five small snapshots and all 99 historical manifest entries, with explicit
gaps for the raw archive, viewer availability and row-level reuse rights.

[Science workflows](docs/science-workflows.md) add three bounded operator tools
over pinned SZL Skills kernels: a paper extraction review ledger with correction
history and effort accounting, an evidence-change recheck queue, and a canonical
CSV-to-SVG figure checker. They run on hand-authored synthetic fixtures behind a
loopback-only, unauthenticated local workbench with no uploads. They record
review history; they do not decide that a claim is true.

The `build/` directory is ignored. The committed [dataset](dataset/) is the reviewable public projection; CI regenerates it byte-for-byte from the input and opportunities. Review its manifest, `sources.public.jsonl`, `needs.json`, `graph.json`, and `second_brain.candidates.jsonl` before any publication. The latter is a staging example using Second Brain's row shape; the separately admitted #396 and #426 forum frontier handles do **not** enter its fixed 575-row retrieval corpus. Two operator-authored topics cannot establish prevalence or product demand. The Hugging Face card defines separate viewer configurations for the four tabular record shapes; provider viewer behavior requires readback after publication.

## Authorized export intake (offline only)

`szl_forum_corpus.import_export` accepts a **normalized local snapshot** prepared from an explicitly authorized export. It does not connect to the forum. The expected shape and synthetic examples are in [the importer tests](tests/test_import_export.py). Each snapshot names one `category_<id>` scope, an acquisition reference, UTC observation time, coverage state, chained page cursors, and posts with exact IDs/URLs, revisions, access, rights, and deletion state. The importer reads raw post text only to calculate a SHA-256 digest, then emits a restricted metadata ledger without raw-post, title, author, contact, profile, or attachment fields. Approval references and revision metadata remain restricted. Its output does not authorize public projection or training.

```powershell
python -m szl_forum_corpus.import_export PATH_TO_APPROVED_NORMALIZED_EXPORT.json --out import-state/category_17.json
python -m szl_forum_corpus.import_export PATH_TO_NEXT_APPROVED_EXPORT.json --previous import-state/category_17.json --out import-state/category_17.json
```

Keep both the export and ledger in an access-controlled location; `import-state/` is ignored by Git. Defaults bound each run to 2 MB, 32 pages, and 2,000 records, with hard ceilings. A blocked or unknown acquisition retains prior records and does not count as an empty forum. Only an explicitly complete snapshot of the same category can tombstone absent posts. Category moves, permissions, and whether a source may yield a public original summary still need human reconciliation and documented rights. There is no live collector or recurring write schedule until the forum operator provides the approved route and reuse scope.

## Research method

1. Record the access method, reuse grant, collection time, source revision, and permitted purposes before ingesting anything. Store raw text only in a separately authorized restricted location; this project neither collects nor exports it.
2. Have two reviewers label a probability sample of independent threads for task, obstacle, workaround, consequence, and proposed intervention. Preserve disagreements and near-miss cases. Group cross-posts, edits, and linked papers to prevent duplicate evidence.
3. Freeze discovery, development, and held-out test sets by **thread family and time**. Keep related authors, papers, and paraphrases on one side of a split. Treat pretrained-model contamination as unknown unless independently assessed.
4. For each build, register a baseline, intervention, observable outcome, failure condition, and harm limit before opening the held-out set. A forum signal is a hypothesis, not proof of scientific value.
5. Compare workflows with blinded domain review and report uncertainty, abstentions, failure cases, cost, and latency. No model should be trained on member posts without a separate rights and privacy decision.

The three initial experiments are an experiment-contract skill, evidence adjudication, and reproduction triage. Their protocols are in [opportunities.json](opportunities.json), and the [skill gap map](docs/SKILL_GAP_MAP.md) distinguishes them from existing SZL science tools. The offline [`szl-experiment-contract`](https://github.com/szl-holdings/szl-skills/tree/372ff2d4fa72053151aeb77d3e1973090fdc07ab/skills/szl-experiment-contract) source skill is implemented; the other two remain proposals. None is an implemented Claude Science host registration or a validated scientific result.

## Publication boundary

- GitHub holds code, schemas, original annotations, operator-authorized metadata, and aggregate outputs after review.
- A Hugging Face dataset, [`SZLHOLDINGS/szl-science-forum-corpus`](https://huggingface.co/datasets/SZLHOLDINGS/szl-science-forum-corpus), may mirror **only** that reviewed public projection through the repository's governed mirror workflow after its source PR is owner-merged. Reviewed source/data changes on `main` trigger publication; manual dispatch also supports an exact current-main SHA. The workflow binds immutable Git bytes and reads back every provider file byte. The independent alignment workflow runs after publication and daily. Check the provider revision and workflow result before treating it as published; source presence alone is not a release.
- The first [source-to-provider receipt](evidence/hf-publication-2026-10-02.json) covers only #426. The [two-topic readback receipt](evidence/hf-publication-two-topics-2026-10-02.json) binds merged GitHub source `330f519c8208eb2d6ba29492c778a0a40018195b` to public Hugging Face revision `76e90b85678b501d14090c2964f50c01907dfe1b`; all seven dataset files matched byte-for-byte. Neither version is a model-training dataset.
- The [automation readback](evidence/hf-automation-readback-2026-10-03.json) verifies all seven reviewed files at stable Hub revision `72964cdc1e325a39c0cb82737e795a23559ae088` against merged GitHub source `9ddef789493acf6e6f75189fa941748cc486d544`. The first automatic publisher and its independent audit succeeded after owner merge; the receipt links both runs. This still covers only the two approved topics.
- [Second Brain and Anatomy](docs/SECOND_BRAIN_AND_ANATOMY.md) expose both #396 and #426 as source-bound, review-required frontier handles. [Brain PR #31](https://github.com/szl-holdings/szl-second-brain/pull/31) is owner-merged, and the [two-topic live provider readback](evidence/anatomy-publication-two-topics-2026-10-02.json) records 575 retrieval chunks, 131 frontier candidates, and eight sources at Anatomy HF revision `12aa2a4152638b9cfd195f5b94c1f303657d78cd`. This remains `STRUCTURAL_ONLY`: no forum-wide ingest, retrieval-corpus admission, training, or measured research benefit. The [earlier one-topic receipt](evidence/anatomy-publication-2026-10-02.json) is retained as historical evidence.

The [Discourse API documentation](https://docs.discourse.org/) describes supported topic and category pagination. [W3C PROV](https://www.w3.org/TR/prov-o/) supplies the provenance vocabulary, and [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) motivates explicit collection and intended-use documentation. Neither technical access nor robots.txt establishes a content license.

The Apache-2.0 [LICENSE](LICENSE) covers this repository's original code, documentation, summaries, and annotations. A row's `source_content_license` applies only to the linked source content; `null` makes no source-content license claim. Apache-2.0 does **not** grant a license to any linked forum post or third-party dataset.

Estate on Hugging Face: models, datasets and Spaces are published under the [SZLHOLDINGS](https://huggingface.co/SZLHOLDINGS) org.
