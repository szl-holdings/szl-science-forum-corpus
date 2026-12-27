# Reviewed corpus automation

Automation operates on the reviewed public projection. Forum acquisition and
rights review remain prerequisites under [the acquisition gate](ACQUISITION_AND_RIGHTS.md).
Raw exports never enter GitHub, Hub publication or model training through these
workflows. Lambda remains Conjecture 1 (OPEN).

## Owner merge to verified public mirror

1. A source PR updates approved annotations, opportunities or the dataset card.
   CI reruns offline tests and regenerates all six projection files exactly.
2. A merge to `main` runs preflight only. Manual publication requires the
   exact expected main SHA and reviewed Hub parent SHA. Before dispatch, configure and independently verify
   the hf-corpus-production environment with required reviewers, protected-main
   deployment policy, environment-scoped HF_CORPUS_PUBLISH_TOKEN and explicit approval variable.
   Do not dispatch until these controls are verified. Exact commit identity does
   not imply a verified cryptographic signature.
3. The publisher binds all seventeen reviewed files to immutable Git blobs, checks
   that its source is still remote `main`, and preserves the explicit write gate,
   reviewed-record checks, training prohibition, public-visibility check and
   single-writer concurrency group. It uses the provider parent commit to detect
   competing writes and reads back every published byte at the returned revision.
4. Completion of a main-branch publisher run triggers the independent alignment
   workflow. It reads the provider anonymously, pins one exact revision, verifies
   the expected file inventory and all seventeen byte hashes, then rechecks the head.

The automation does not merge PRs, change dataset visibility, delete extra Hub
files, restart Spaces, train a model or admit records to Second Brain's retrieval
corpus. Those actions have separate source and promotion boundaries. Main-branch
changes that do not affect the publisher's path filters do not create a new Hub
commit.

## Source of the 2026-11-26 card

The [public Hub snapshot](https://huggingface.co/datasets/SZLHOLDINGS/szl-science-forum-corpus/tree/2e1744086ff38b6dda00092b79ce65786a5b71b0)
added a nine-line presentation block and seven files. Removing the block yields
the exact card from [GitHub source](https://github.com/szl-holdings/szl-science-forum-corpus/tree/6f5fcc1ab6b83b6fd755638d7a7cc646ddf297e8/dataset).
All nine original source files matched the preceding Hub revision
`e62f0b27848cada1fde74cf2403a08c398ee6580` byte for byte. The eight other
files also match the decorated revision. The metrics are a historical snapshot.
The linked wave logs were unavailable publicly. No topic, training permission or
release-contract field changes with the presentation.

OpenSSH verified the exact manifest in the `file` namespace against the
[publicly documented card key fingerprint](https://github.com/szl-holdings/szl-org-health/blob/41690f09b5399d2c743fd39d501e9564073b2aeb/docs/model-signing/PLAN.md)
`SHA256:bsO6I7d2U8Gsfh1yAo6e5xzUeOv0iAVtPkbnzfVlQyU`. The signature covers
the render manifest and its prior inventory. It provides no digest of the data,
images or observed metrics. The publisher pins all seven file hashes separately
and refuses to overwrite or recreate missing or changed sidecars. A new render
requires comparing its exact revision with the previous projection, reviewing
the card and sidecars, and updating the source and digest pins together. The
independent audit still rejects every unlisted file except `.gitattributes`.

## Source of the 2026-12-24 card

The [public Hub snapshot](https://huggingface.co/datasets/SZLHOLDINGS/szl-science-forum-corpus/tree/a4e8bde695e2aa607447c00c75b37a2cf3cb71cd)
changed `README.md` and `assets/szl-card/org-context.svg` and added
`croissant.json`. The six generated projection files and the seven signed holo
sidecars still match the 2026-11-26 source bind. This source bind copies those
exact public bytes, including the card's mixed LF/CRLF line endings, and pins
their SHA-256 digests. `dataset/README.md` is marked `-text` so checkout cannot
rewrite the reviewed card. The holo signature still covers the earlier path
list and does not digest `croissant.json`; that file is bound by the publisher
and alignment inventory instead. The updated org-context chart is a dated
estate snapshot. Linked wave logs were not independently revalidated here.
No topic, training permission or release-contract field changes with this bind.
The independent audit still rejects every unlisted file except `.gitattributes`.

## Publisher credential and recovery

Only the main-branch `publish` job receives the `HF_CORPUS_PUBLISH_TOKEN` Actions secret, which
needs write access to `SZLHOLDINGS/szl-science-forum-corpus`. PR preflights and
the alignment workflow never receive it. If the secret is absent, the job stops
after the offline preflight with `HF_CORPUS_PUBLISH_TOKEN is unavailable`, before importing the
provider client or making any provider call, so the Hub keeps its previous
revision. The alignment audit can still report `ALIGNED` while no reviewed byte
has changed; a red publisher run then means future publication is blocked, not
that the mirror has drifted.

Restoring the secret is an owner action in the repository settings. Afterwards,
dispatch the publisher for the exact current `main` commit, for example
`gh workflow run publish-hf-dataset.yml --ref main -f expected_git_sha=<current main SHA> -f expected_hf_sha=<reviewed Hub parent SHA>`.
This performs a provider write when the projection differs and a read-back in every
case. Dependabot updates to `.github/workflows/publish-hf-dataset.yml` match the
publisher's path filter, so they also run the publisher; with an unchanged
projection the expected result is `UNCHANGED_AND_READ_BACK`.

## Detect drift after publication

The alignment workflow also runs daily at 04:23 UTC and supports manual dispatch.
Schedules can be delayed by GitHub; this is not a continuous availability monitor.
PR runs perform offline contracts only and receive no provider credentials.
Alignment reads use the public Hub endpoints without tokens and are capped at
256 KiB per metadata response and 1 MiB per reviewed file, with a 30-second request
timeout and no automatic retry loop. A provider error stops the run rather than
being interpreted as an empty or healthy dataset.

| Receipt state | Result |
| --- | --- |
| `ALIGNED` | Exact reviewed bytes and inventory at one stable public provider head. |
| `DRIFT` | Missing/extra provider files or mismatched reviewed bytes; job exits nonzero. |
| `CONFLICT` | Provider head/inventory moved during the audit or a pinned revision disagreed; job exits nonzero. |
| `UNAVAILABLE` | Provider access, response validation, size limit or transport failure; job exits nonzero. |

The job preserves a JSON receipt as a GitHub Actions artifact for 14 days even
when the provider comparison fails. Receipts contain fixed filenames, commit
revisions and hashes; unknown provider paths are counted rather than echoed.
They contain no post bodies, credentials or private dataset contents. The code
has no provider write capability. Alignment is a structural comparison, not a
scientific-quality, representativeness or training-rights result.

Run the same audit locally from a clean source checkout:

```powershell
$sourceSha = git rev-parse HEAD
python -B -m scripts.audit_hf --expected-sha $sourceSha --out build/hf-alignment.json
```

The output file must be new. A local projection differing from its exact Git
commit is rejected before network access. For an acquired export, first use
[the offline export audit](OFFLINE_EXPORT_AUDIT.md), review independently authored
summary records, then submit the source PR. This pipeline does not fetch the forum
or convert other researchers' text into public records automatically.
