---
tags:
  - szl-kind:corpus
---

---
license: apache-2.0
language:
  - en
pretty_name: SZL Science Forum Insight Index (operator-authored pilot)
tags:
  - provenance
  - science-workflows
  - metadata-only
  - corpus
  - training-data
configs:
  - config_name: sources
    default: true
    data_files:
      - split: train
        path: sources.public.jsonl
  - config_name: needs
    data_files:
      - split: train
        path: needs.json
  - config_name: hypotheses
    data_files:
      - split: train
        path: hypotheses.json
  - config_name: second_brain_candidates
    data_files:
      - split: train
        path: second_brain.candidates.jsonl
---

<p><a href="https://huggingface.co/spaces/SZLHOLDINGS/szl-command-lab"><img src="https://raw.githubusercontent.com/szl-holdings/szl-brand/27d12e77fc0f9f1a0e5fae8b34adf2380d51d070/kit/logos/orbit-v2/suite/szl-icon-32.svg" alt="SZL Holdings" width="40" height="40" /></a></p>

# Science Forum Pilot
<!-- HOLO3D:v1 -->
## SZL Holo-Stats 3D

![SZL Holo-Stats 3D](assets/holo_stats_3d.svg)

*Live hub metrics, isometric holo render, geometrically non-overlapping, 2026-11-26T23:15Z. Receipts: SZLHOLDINGS/wave-logs mesh/2026-11-26/ouroboros/holo3d-cards/*

<p align="center"><img src="https://huggingface.co/datasets/SZLHOLDINGS/szl-science-forum-corpus/resolve/main/holo/banner.svg" alt="SZL Holo Banner"></p>


Explore original summaries and metadata from two operator-authored topics used to formulate review hypotheses.

**Artifact:** Two-topic metadata pilot · **Stage:** Training unauthorized

[Explore in Command Lab](https://huggingface.co/spaces/SZLHOLDINGS/szl-command-lab) · [Build](https://github.com/szl-holdings/szl-science-forum-corpus) · [Evidence](https://github.com/szl-holdings/szl-science-forum-corpus/blob/e9cc13e07216ec1426fc29ad1ed7d8dc67b514bb/dataset/README.md)

## Before you use it

- This is not a forum scrape, representative sample, model-training dataset or scientific benchmark.
- Original annotations do not grant rights to linked forum posts; expansion requires separate access, reuse and privacy admission.

<details>
<summary>Technical details and original evidence</summary>

The retained source below is exact and may contain historical observations. Its dates, use restrictions, licenses and evidence boundaries continue to apply.

<!-- SZL-PRESERVED-TECHNICAL-BODY:START -->

# Dataset card: operator-authored pilot

This is a **two-topic, metadata-and-original-summary** pilot from the SZL operator's own [science-skills topic #426](https://ai4science.discourse.group/t/three-testable-science-skills-and-provenance-aware-github-imports/426) and [skill-sharing topic #396](https://ai4science.discourse.group/t/feature-request-easier-skill-sharing-in-claude-science-from-a-real-attempt/396/1). The operator supplied #396's text in conversation; the forum page was not independently accessible. It contains no copied forum post body, private message, user profile, or third-party member text. It is not a full forum scrape, representative sample, model-training dataset, or scientific benchmark.

`sources.public.jsonl` identifies the two operator topics, their explicitly null linked-source content licenses, and their manually assigned candidate needs. `needs.json` counts independent admitted topics, including the shared skill-import-provenance need across both. `hypotheses.json` lists proposed experiments with their evidence state. `graph.json` links sources, needs, and hypotheses. `second_brain.candidates.jsonl` is a staging projection; separately source-bound #396 and #426 frontier handles are live in Second Brain and Anatomy. The [two-topic runtime receipt](https://github.com/szl-holdings/szl-science-forum-corpus/blob/6c93512300967c4775c1d2028bac3ef10c3184c9/evidence/anatomy-publication-two-topics-2026-10-02.json) records that structural readback. Neither staging row enters the fixed 575-row retrieval corpus. `manifest.json` fixes the build date, hashes every generated file, and binds per-row/thread-family digests plus exact-input fingerprints for the pinned SZL Forge validator revision. The validator receipt records merged PR #673 and merge commit `972af446bc7dc6e46d397f2d0cbafb22057545b5`. Those reference fingerprints do not authorize training or detect paraphrases. No admitted temporal split exists, so family separation and time ordering remain `UNKNOWN`.

The Apache-2.0 card license covers original SZL summaries, annotations, documentation, and code in this projection. `source_content_license: null` concerns the linked source body and does not contradict that projection license. Apache-2.0 grants no rights to linked forum posts or external material. Expansion requires documented access, author/operator reuse permission, privacy review, and an exact source manifest. Model training is explicitly unauthorized in the manifest.

Source and methodology: [GitHub project](https://github.com/szl-holdings/szl-science-forum-corpus), [acquisition gate](https://github.com/szl-holdings/szl-science-forum-corpus/blob/main/docs/ACQUISITION_AND_RIGHTS.md), [research protocol](https://github.com/szl-holdings/szl-science-forum-corpus/blob/main/docs/RESEARCH_PROTOCOL.md).

<!-- SZL-PRESERVED-TECHNICAL-BODY:END -->

</details>


Artwork: SZL Orbit · © 2026 SZL Holdings / Stephen Lutar · [CC BY 4.0](https://github.com/szl-holdings/szl-brand/blob/27d12e77fc0f9f1a0e5fae8b34adf2380d51d070/kit/LICENSE).


---

## SZL estate showcase card

# szl science forum corpus

A receipt-bearing dataset of the [SZL Holdings](https://huggingface.co/SZLHOLDINGS) estate: every artifact family carries its dated audit and source links.

- **Repo:** [SZLHOLDINGS/szl-science-forum-corpus](https://huggingface.co/SZLHOLDINGS/szl-science-forum-corpus)
- **Canonical source:** https://github.com/szl-holdings (org)


<!-- szl:showcase-card v1 generated 2026-11-20T05:39:50Z by szl-holdings/estate-cards weaver v0.1.0 -->

<sub>Generated by the [estate-cards weaver](https://github.com/szl-holdings/estate-cards) (stdlib Python, deterministic SVG, KANCHAY palette). Numbers labeled MEASURED/REPORTED/UNKNOWN with capture time 2026-11-20T05:39:50Z UTC; verify at source. Card id 91fe237325f54614.</sub>


## Receipts

Estate dataset showcase stamp 2026-11-25 (measured; no fabrication).
- Dataset revision at stamp: f96f9ff4ad86
- Receipt artifacts in this dataset:
- Estate receipts ledger: [wave-logs](https://huggingface.co/datasets/SZLHOLDINGS/wave-logs)
- Source: [szl-holdings](https://github.com/szl-holdings)
<!-- SZL-DATASET-RECEIPTS-SHOWCASE-20261125 -->

---
Governance: SZLHOLDINGS estate asset, provenance-governed (measured truth doctrine).

## Personal data statement
- This card does not certify the absence of personal data in the files; treat contents as unvetted for PII.
- Personal contact details are redacted from this card. If you find personal data in this dataset, report it to the owner (GitHub @stephenlutar2-hash) and it will be removed.
