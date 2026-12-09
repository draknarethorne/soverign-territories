# Original photos: pick, rename, scale, prune

Current runbook for source photos, retained preparation, maintained derivatives,
backups and selected workflow inputs. Use the guarded commands, not manual
deletion or folder moves, when a photo has catalogue decisions or retained sets.

## Choose the right flow

| Need | Entry point | Current boundary |
| --- | --- | --- |
| Inspect crop/erase candidates without changing sources | `bin\prepare-images.cmd` | Sandbox sidecars; v20 recommended sequence, no identity assignment |
| Start the selected clean Production rehearsal | `bin\sandbox-baseline.cmd --root WORKING --dry-run` | Guarded Production -> verified/refreshed Source -> clean Working, with explicit no-history reset. Preview, run-ID apply and baseline check; whole-library SIMPLE composition has separate acceptance |
| Clone a full library into a disposable universe | `bin\universe-sandbox.cmd --name ID --mode snapshot --snapshot-source production\|working --disposable-no-backup` | Preview binds a read-only Production or main Working source. Apply requires the printed `--snapshot-sha256`; check verifies the copied inventory. Reports and backup/archive history are not copied; rebuild viewers. |
| Create a selective universe from current rebased Sandbox state | `bin\universe-sandbox.cmd --name ID --mode current --seed CATEGORY/Name [--seed CATEGORY/Name ...] [--rival-band green]` | Reset-only copy; source Working is unchanged. Only normal single-face-quality Gallery photos vote in centroids. Candidate folders with any missing or ineligible measurement are copied and flagged as unscored holds, not treated as non-rivals. Binds selected trees, catalogue dependencies, sealed preparation/cache, retained-processing links and filtered Sandbox-local cast selections. Preview is read-only; apply requires its printed `--snapshot-sha256`; check verifies the bound copy and retained links. Unsupported metadata still stops explicitly. |
| Reassess the verified clean whole-library baseline | `bin\normal-rebase.cmd --root WORKING --profile lean --run-id RUN --dry-run` | Stable SIMPLE preparation/manifest preview, same-run apply and output check; no experimental merges/appearances. Reuse an active job and its preparation, not another reset |
| Inspect pending trusted named folders | `bin\normal-rebase.cmd --root WORKING --named-intake-preview [--named-folder NAME ...]` | Sandbox-only, read-only ID and SHA-256 evidence, including conflicts with unselected named folders; not an intake, identity decision or rebase apply plan |
| Inventory selected recovery measurements | `bin\library.cmd --root WORKING --named-recovery-measure-preview --named-folder NAME [--named-folder NAME ...]` | Experimental, read-only Sandbox source scope, hashes and byte counts. Automatic cast binding needs current raw measurements first; missing evidence or unresolved collisions can stop inventory. |
| Inspect selected named recovery evidence | `bin\library.cmd --root WORKING --named-recovery-preview --named-folder NAME [--named-folder NAME ...]` | Experimental Sandbox-only matching evidence; requires a local catalogue and current source/model-bound cached measurements for every selected source and rival. Guarded archives include exact copies and a catalogue-bound displaced native whose verified retained original is the incoming source. Unverified different-byte collisions, protected/grouped membership and other conflicts still hold. An ID alone does not establish that different bytes are the same photo. Archive paths in this unbound preview are illustrative. No preparation, bound apply or publication occurs. |
| Bind and review selected recovery | `bin\library.cmd --root WORKING --profile lean --run-id RUN --named-recovery-bind --named-folder NAME [--cache CACHE]` | Experimental Sandbox-only scoped plan; FULL/LEAN prepare all unretained sources in the measurement scope and write separate measurement evidence. FAST skips preparation. Review moves, holds and archives before applying. |
| Resume a selected recovery binding | `bin\library.cmd --root WORKING --profile lean --run-id RUN --named-recovery-bind-resume --named-folder NAME [--cache CACHE]` | Resumes bound per-image preparation checkpoints or reuses complete origin-sealed preparation after verification. Measurements restart; existing measurement output requires inspection. |
| Apply/check or recover bound recovery | `bin\library.cmd --root WORKING --profile lean --run-id RUN --named-recovery-apply --named-folder NAME [--cache CACHE]` | Experimental Sandbox-only publication; the exact preview, profile, selection, cache and policy must match. Check and recovery use the bound run, not folder/cache arguments. Installed and human acceptance remain separate. |
| Preview a trusted named experiment | `bin\normal-rebase.cmd --root WORKING --profile lean --run-id RUN --fresh-source-release --trusted-named-intake --dry-run` | Sandbox-only; review source/version dispositions, rival routing and complete-reclaim proposals before a bound apply. A blocked preview stops with its blockers in the receipt and does not permit apply. Unresolved name collisions and human review remain open |
| Prepare immutable inputs through the legacy retained-cast flow | `bin\sandbox-rebase.cmd` | Existing historical flow, not the selected SIMPLE clean-start sequence |
| Observe/resume a legacy sandbox rebase | `bin\rebase-flow.cmd` | Existing timing/recovery orchestration; not proof of strict Source refresh or the stable SIMPLE composition |
| Maintain names/derivatives and refresh galleries without matching | `bin\people-gallery.cmd` | Preview/check/apply with backup and action-undo guards |
| Rebuild only People viewers after exact recovery | `bin\people-gallery.cmd --reports-only` | Preview/check/apply; existing photos and maintained derivatives are not renamed, pruned or regenerated |
| Change one photo or a recorded name deliberately | `bin\likeness-actions.cmd` | Validate/preview first; supported actions use backed-up transactions |
| Ordinary incremental ingest | `bin\library.cmd` | FULL/LEAN/FAST with original-byte ID establishment, guarded genuine incoming replacements and recoverable prepared-claimant retirement. Updated ID/version behavior is fixture-tested; live proof/human review remain separate, and Production writes stay paused by draft policy |
| Diagnose a combined Production/Working source inventory | `bin\rebase-manifest.cmd --run-id RUN --dry-run` | Existing hash-bound proposal diagnostic; combined rows are not the selected clean rebase input population. Does not refresh Source, reset, match or install |

The [clean-start procedure](likeness.md#clean-production-source-refresh-and-working-reset)
owns the selected Production -> verified Source -> clean Working boundary.
Old Working may be discarded after exact preservation/disposition checks;
its experimental photos, catalogue and prepared outputs are not automatically
included in the new test. Reuse Source only after proving it matches the
selected Production baseline; refresh it through verified staging otherwise.
Normal incoming-ID/replacement behavior remains a separate flow and live
acceptance gate; it does not make old experimental Working authoritative.
For ordinary `Various\gallery` intake, matching considers eligible existing
identities before forming a new group. A clear match may join an existing
Gallery; a close rival can require review instead. These are policy-gated
matching outcomes, not proof of identity.

For experimental selected recovery and trusted SIMPLE rebase, a known-person
set may contain fresh files directly in `Various\<Name>`, in
`Various\<Name>\gallery`, or in both; `review` remains supported. Direct
files are fresh arrivals, not retained preparation. Existing-person prefixes
in filenames do not establish identity: normalized IDs and exact bytes still
undergo collision and source checks. The legacy `seed` command only reads
the `gallery` and `review` subfolders.

For experimental selected recovery, inventory first where evidence permits, then use
`bin\library.cmd --root WORKING --named-recovery-measure --named-folder NAME --run-id RUN`
(repeat `--named-folder` for each selected folder). This runs local inference
for missing or stale measurements and writes a separate cache at the configured
Working reports root under `runs\normal-named-intake-RUN-measurements.json`;
it never overwrites a completed cache or changes the original cache. It does not
perform FULL/LEAN image preparation, qualify rivals or publish assignments.
The inventory separately counts unretained measurement sources and their
original bytes; this is a scope estimate, not a prepared-output size or
permission to prepare the entire library.
After each 128 newly inferred sources it atomically replaces a separate
run-bound checkpoint beside the final cache. With no other writer, resume
an interrupted inference using
`--named-recovery-measure-resume --run-id RUN` and the same root and policy;
do not pass a folder or cache override. Resume rechecks the full inventory,
catalogue, original source cache, model, policy, configuration and code before
reusing checkpoint evidence. Work since the last checkpoint is repeated;
if no checkpoint was reached, start a new run. Preserve any interrupted
`.partial` files. The final cache is published atomically without replacing
an existing file; if interrupted before publication, resume from the last
checkpoint. If a final cache already exists, preserve it and check it.
Automatic cast pre-binding first measures old Gallery and supplied originals;
that preliminary work is not checkpointed until assessment and classification
complete, so interruption there can repeat it. Later checkpoint cadence and
real-library throughput have not been measured.
Use `--named-recovery-measure-check --run-id RUN` with the same root and policy
to recheck its bindings without inference or writes. Then pass the printed
cache path as `--cache CACHE` to `--named-recovery-preview` with the same
folder selection and policy. That later preview can still refuse unqualified
rivals or unresolved collisions; none of these commands applies recovery.

For an explicitly authorized Sandbox recovery experiment, ensure there is no
other writer and inspect the bound preview before applying. Use a new safe
run ID for `--named-recovery-bind`; repeat every selected `--named-folder`
and the same cache and policy on `--named-recovery-apply`. Add
`--sandbox-apply-draft` only when explicitly authorizing draft policy for
that Sandbox apply. Check with `--named-recovery-check` and the same root,
run ID and policy. `--named-recovery-recover` previews rollback;
`--named-recovery-recover-apply` executes it for recoverable runs. For an
explicitly disposable LEAN/FAST experiment, repeat `--disposable-no-backup`
on bind and apply instead: it skips the transaction backup, and a failed or
interrupted publication requires a clean Sandbox reset, not rollback.
Preparation and duplicate-archive copies still remain. FULL does not support
this option. For an explicit differently named fixed cast slot, add
`--cast-slot "PERSON=Sisters/SLOT"` (or `Angels/SLOT`) to bind and apply;
repeat it for multiple selected names and on a binding resume. This is
Sandbox-only. The slot key stays fixed, and unresolved old members,
protections or name collisions can hold publication. Both selected intake and
trusted rebase can instead select a uniquely best-supported differently named
slot from at least two independently sourced supplied Gallery photos against
old, independent Gallery evidence. Exact ties, unavailable rivals, conflicting
slot claims and protections prevent automatic selection. Close rivals remain
visible: name selection does not bypass photo-level admission or review gates.
The preliminary selection scores source-original pixels in every profile;
FULL/LEAN then assess prepared pixels through their usual gates. This is
fixture evidence, not installed or human acceptance. After reviewing
plausible or unavailable cast evidence, `--cast-slot "PERSON=NEW"` records
an explicit new-person decision without overriding photo or duplicate holds.
For a pending viewer-finalizer
journal, shared recovery proceeds only if every report file in its recorded
directories exactly matches the pre-publication snapshot. Changed, missing
or new report files are refused; preserve partial outputs and the journal for
inspection. This check is not a concurrent-writer lock. Specify the same explicit `--profile lean`, `full` or `fast`
throughout. FULL/LEAN bind performs real preparation and local inference for
the measurement population, including unretained rival Gallery and Review
sources; it also measures original pixels for unchanged viewers. Check the
inventory and available space first. Preparation outputs and the separate
native measurement cache remain under the Sandbox reports root; originals
and the source cache are not changed by binding. If binding stops before the
native cache is written, `--named-recovery-bind-resume` with the same root,
run ID and profile can resume per-image preparation from a recorded start
binding or verify and reuse complete origin-sealed preparation. Repeat the
selected folders and any cache or policy overrides. A new start binding
records the source inventory, catalogue, cache, policy, configuration,
recipe, Python distribution versions, actual local preparation-model hashes
and non-test tool implementation hashes. Changed bindings are rejected;
older incomplete runs without this binding cannot resume. Incomplete
preparation also requires its original origin-start record; an interruption
before that record is written cannot be resumed. It reassesses current state
and repeats inference, not partial inference. A changed manifest or artifact
is rejected. An unsealed completed
preparation output, existing native cache or completed preview cannot use
this continuation; preserve the evidence and inspect it or start a new run.
The separate raw-measurement resume described above does not resume
native binding. FAST does not prepare images. Snapshot rechecking is not a
concurrency lock, and real-library throughput is unmeasured. A successful
check is not browser or human identity/crop acceptance. Production remains
separate. Unresolved fixed-cast member dispositions and name collisions
remain held.
If an existing same-name identity contains assessed photos that do not qualify
for that trusted identity, selected preview lists them in `sameNameRemainders`.
An experimental FAST bound preview can propose a generated-name split for a
non-cast identity only when its original photos, name history and catalogue
memberships can be partitioned and its assets are supported. The old person ID
and remaining photos move to the generated name; individually supported photos
and the incoming trusted photos retain the trusted name. Preview assesses
incoming photos independently. An experimental selected FAST fixture can route
a clear rival or hold an ambiguous photo outside the trusted core when each
asserted identity retains a supported core and protections permit it.
Publication remains blocked when that core is unavailable or a protected
hold requires review; other decisions are provisional in the blocked case.
Trusted rebase reassesses supplied photos and recovery proposals after settlement;
it can route a clear rival or hold ambiguity outside the core when the final
evidence and protections permit. Missing rival cores, lost source support or
changed recovery destinations block publication. FAST fixtures cover this
rebase path; selected FULL and LEAN fixtures also cover rival routing and
ambiguous holds with real preparation and recovery. Direct files under a
named folder also have FAST fixture coverage for rival and Review routing,
publication and recovery in selected intake, and rival publication and
recovery in rebase. Direct-source provenance does not assert identity support
or grant a reference vote. Rebase cross-profile and installed acceptance
remain open. Verified owned
derivatives and active retained preparation sets are partitioned with their
source photos when their ownership and bytes verify; edited, missing or
unowned assets remain held. Retained histories, including external history
indexes referencing a transferred photo, remain held. Review
`sameNameRemainderSplits`, moves and holds before applying. This path has
fixture-level publication and rollback evidence, not an installed Sandbox
acceptance. FULL/LEAN, fixed cast, protected or dependent identities,
unresolved nonvoting copies and unsupported auxiliary assets remain held;
`sameNameRemainderPublicationBlocked` indicates the bound plan's decision.
The unbound matching preview does not authorize or propose publication.
Trusted rebase similarly lists and stops publication for assessed photos that
remain in the same-name identity after its own routing; it may instead route
a released photo elsewhere under existing rules. These guards do not establish
that unassessed photos belong to the trusted person. FAST selected recovery
can bind a nonvoting Gallery copy to an individually admitted photo in the
same identity when their original bytes are identical, without adding a vote;
the evidence appears in `sameNameExactSupportedCopies`. Other same-name
nonvoting copies remain held unless rebase routes or archives them elsewhere.
Review lists a missing catalogue identity separately as recoverably retired
only when an applied publication journal binds the current catalogue and its
retirement and rollback evidence still verifies. Other missing or ambiguous
folders remain warnings; this does not repair the catalogue or rewrite
existing receipts.

`rebase-manifest.cmd --apply` writes only a new JSON/CSV review proposal under
Sandbox Working `_reports\library\rebase-manifests\RUN`; it does not approve
the proposed IDs or execute a rebase. Review the report and source/decision
coverage before any later source, writer, or reset gate. The separately
authorized `--measure-missing` pass uses existing local models in read-only mode
and writes source-bound measurement evidence beside that proposal without
changing the library cache or persisting alignment images. Cache evidence comes
only from `tools.art.likeness.Cache` at Working's general-domain path (normally
`Working\_likeness\general\cache.json`); an absent cache means no cached
measurements, with no global-cache fallback. Working-catalogue anchors and
action history are shown with their provenance and content bindings; affected
rows remain held for review, and experimental membership flags are never seed
authority. Recoverable per-image I/O/OpenCV/alignment failures remain in the
measurement evidence; they mark the report and receipt incomplete, return a
nonzero exit, and skip core qualification. Unexpected errors remain explicit.
`--check` verifies report bindings and rehashes the original source bytes. The
ordinary `library.cmd` incremental flow remains unchanged and bounded.
The proposal records each original filename and the existing
`originals.standard_name` normalization used to derive a supported stable photo
ID; a valid embedded ID is retained, unsupported custom names remain unresolved,
and no source is renamed. A Sandbox photo with different current bytes is
classified as a retained/prepared version only when shared retained-preparation
verification links its current hash and photo ID to the unique Production
source hash. Its manifest, original, selected version and artifact bindings are
shown in the proposal; missing, ambiguous, stale or mismatched lineage remains
held and cannot become a new arrival or identity vote.

The [likeness guide](likeness.md#clean-production-source-refresh-and-working-reset)
owns the selected clean-start sequence; its
[SIMPLE runner procedure](likeness.md#stable-whole-library-simple-preview-apply-and-check)
owns prepared preview, same-run apply, check and recovery.
The [legacy stop/resume/install sequence](likeness.md#clean-sandbox-rebuild-versus-category-reclassification)
does not authorize the next SIMPLE trial. The
[long-run instructions](likeness.md#running-and-observing-a-long-rebase)
explain output capture, progress versus completion, checkpoint recovery and
the receipt checks needed before matching. The
[plans index](../plans/README.md#current-library-work-order-oct-23) owns acceptance
order. No command example below authorizes a production run.

## Python runtime and dependencies

Use regular **64-bit CPython 3.14**, not a free-threaded build, for local image
processing. The Oct 25 checked environment is Python **3.14.3** with NumPy 2.4.2,
Pillow 12.1.1, OpenCV headless 4.13.0.92, JSON Schema 4.26.0, CPU PyTorch 2.10.0
and torchvision 0.25.0. The launchers already use this runtime through `python`
on PATH; they fall back to `py -3` only if `python` is unavailable.

Intake preparation runs in parallel worker processes on the CPU. Each machine
chooses its own count (`bin\machine-tuning.cmd show`): `--workers N`, then
`ST_INTAKE_WORKERS`, then the git-ignored `data\config\machine-tuning.local.json`
recorded from that machine's measurements, else capacity: one worker per 4
logical cores and per 3.5 GiB of available memory, up to the shared baseline
maximum. The cores are split between workers. Start a big run after closing
ComfyUI to get the most workers. Batches under 16 images stay
serial. The worker count does not change outputs, but threads per worker can
change reconstructed pixels; measurements are in the
[intake performance plan](../plans/2026-10-28-intake-performance.md).

Full intake preparation checkpoints each completed image in a same-volume,
OS-locked recovery directory. Its fingerprint binds the ordered source paths
and hashes, recipe, configuration receipt and run scope. A checkpoint is
reused only when its complete row and every retained, detail and variant
artifact hash verify; incomplete image staging is rerendered. Worker-completion
progress is reported separately from ordered report publication. Recovery
keeps the verified report staging tree in place, removing each worker's
duplicate artifacts as its row is materialized. A partial row can be restored
from its worker checkpoint; data is removed only after the immutable report is
verified and published. Other owned temporary stages retain their own cleanup
and recovery rules.

[Core requirements](../../requirements.txt) pin the direct validator/gallery/
image dependencies. [Intake requirements](../../requirements-intake.txt) include
those plus the matched CPU Torch/torchvision wheels from PyTorch's official CPU
index. These are direct dependency pins, not a complete transitive lockfile.
Install only one OpenCV distribution: headless provides the `cv2` DNN/image
operations used here without desktop GUI dependencies.

To set up a **new, separate** repository environment (do not overwrite an
existing one), from the repository root:

```bat
py -3.14 -m venv .venv-processing
call .venv-processing\Scripts\activate.bat
python -m pip install -r requirements-intake.txt
python -m pip install pre-commit==4.6.1
python --version
bin\validate.cmd --quick
```

Core-only tools can install `requirements.txt` instead. Activate the environment
before running the normal `bin` launchers so those exact commands use it.
The existing `.venv` is not automatically selected or repaired. Never install
these requirements into ComfyUI's embedded Python or change its Torch/CUDA
stack: it is a separate application environment.

Python **3.12 remains the compatibility baseline**; no 3.14-only syntax/API is
required. The Windows CI matrix now checks 3.12/3.13/3.14 with the core
requirements and the launcher regression suite. Local full validation has run
on 3.14; adding the matrix is not a claim that its new remote jobs have passed.
The registered Store 3.13 interpreter was inaccessible during the local audit;
3.12 was not installed. Optional CPU Torch native operations are checked locally
on 3.14, not installed by every core-only CI job.

The declared requirements were installed/checked in a separate 3.14.3 validation
environment without altering the existing interpreter or `.venv`. That environment
inherited already installed core packages read-only and installed its own exact
CPU torchvision wheel; it was not a completely clean-room dependency build.
All 735 launcher tests and 19/19 quick mutation cases pass with deprecation
warnings enabled. Native checks confirm OpenCV's face APIs, CPU torchvision NMS
and no-download Mask R-CNN construction. Core Windows wheel resolution also
succeeds for 3.12 and 3.13; that is not execution testing on those runtimes.

The official [3.13 porting notes](https://docs.python.org/3.13/whatsnew/3.13.html#porting-to-python-3-13)
and [3.14 porting notes](https://docs.python.org/3.14/whatsnew/3.14.html#porting-to-python-3-14)
cover removed modules/APIs, deferred annotations and changed process defaults.
Keep those compatibility boundaries when adding optimizations. No Python 3.15,
free-threading, GPU migration or speedup is claimed by this setup change.
Use maintained stable 3.14 patch releases after validation; this audit did not
replace the machine-wide 3.14.3 installation.

## The library

Under the configured Production library folder (`paths.productionRoot` in
`workflows/workspaces.json`; do not assume a historical drive path):

```text
Angels\Angelica\gallery                  your originals for Angelica (jpg, png, webp, bmp)
Angels\Angelica\review                   photos the likeness tool is not sure about (yours to look at)
Angels\Angelica\944x1104\gallery\full    made by the tool: every gallery original on a light-grey 944x1104 canvas, as PNG
Angels\Angelica\944x1104\gallery\head    made by the tool: the face of each gallery original, cropped around it and scaled up (see Headshots)
Angels\Angelica\944x1104\gallery\chest   maintained chest-up crop for the viewers, not a new workflow input
Angels\Angelica\944x1104\review\full     the full (padded) copy of each review photo; review photos get no head or chest (see below)
Angels\Angelica\944x1104\.photo-derivatives.json  exact source/output hashes and rendering recipe (keys relative to Angelica)
Angels\Angelica\gallery\z_angelica.txt   the person's name, profile and history (written by the likeness tool; see likeness.md)
_processing\Angels\Angelica\<set-key>    prepared-intake history: exact incoming bytes, retained alternatives, manifest
_archive\Angels\Angelica\...             old scaled copies and set-aside duplicates (the same path as the folder)
_junk\Prospects\rhea_ives_...jpg         legacy unusable photos, flat per side; retained, not automatically retried
_junk\Various\gallery\incoming.jpg      report-bound early Junk; exact source path retained below _junk
_junk\Artists\Artist\gallery\image.jpg   early artist Junk; owner never becomes Various or another artist
Sisters\Draknara\...  Prospects\Anya Sloane\...  Artists\Pierre\Mara Locke\...  Various\...   the same layout in the other roots
```

A person folder holds only `gallery`, `review` and `944x1104` (Nov 2, 2026;
[layout plan](../plans/2026-11-02-library-layout.md)). Since Dec 8, 2026
(layout A) the copies of gallery photos are in `944x1104\gallery\<kind>` and
the copies of review photos in `944x1104\review\<kind>`; `944x1104\gallery`
holds copies only and is never read as a person's originals. The Nov-2
`944x1104\full`, `head` and `chest` folders and the former
`gallery_944x1104`, `headshot_944x1104`, `chest_944x1104` and `review_*`
folders are moved into layout A by the next `originals` run (renames only; a
byte-identical copy already there is dropped, a different one stays in the old
folder with its manifest key and is reported; emptied old folders are removed;
`originals --check` counts what is left to move). Until then ComfyUI photo and
headshot lookups still find the unmoved copies, and gallery maintenance reports
each manifest entry still in a former layout. File names are unchanged, so
workflow inputs are unaffected.

A review photo gets only its full (padded) 944x1104 copy. Its head and chest
are made when it is accepted into the gallery (the next maintenance after the
move). This is an intentional, informational exclusion: gallery maintenance and
publication record "Review photo; head/chest framing is made when it is
accepted into the gallery", and it is never counted as pending or actionable. The
Gallery and Review viewers show a thumbnail of the full copy in place of the
chest or head. A head or chest already made for a review photo is left alone
while it still verifies; an edited one is reported. The former in-person
`gallery_org`/`gallery_intake` history is not migrated: retained-preparation
commands refuse it, and a sandbox is reset from production instead.

The general roots are Angels, Sisters, Models, Prospects, Potentials and Various.
Models is a distinct draft category, not an alias for Sisters. Artists is a
separate provenance/matching domain, with people below each artist. Various is
the unassigned intake/hold pool, not an identity. `paths.photoRoots` configures
housekeeping discovery; likeness entry points enforce their own domain boundary.

Storage roots and the reference ComfyUI workspace are configured in
`workflows/workspaces.json`, validated against
`workflows/workspaces.schema.json`; configuration edits validate and publish
through same-volume owner-locked staging. `paths.productionRoot`,
`paths.sandboxWorkingRoot`, and `paths.modelCacheRoot` can be overridden with
`SOVEREIGN_TERRITORIES_PRODUCTION_ROOT`,
`SOVEREIGN_TERRITORIES_SANDBOX_WORKING_ROOT`, and
`SOVEREIGN_TERRITORIES_MODEL_CACHE_ROOT`. ComfyUI paths also support
`SOVEREIGN_TERRITORIES_INSTALLS_ROOT`, `SOVEREIGN_TERRITORIES_INPUTS_ROOT`,
`SOVEREIGN_TERRITORIES_OUTPUT_ROOT`,
`SOVEREIGN_TERRITORIES_SHARED_INPUT_ROOT`, and
`SOVEREIGN_TERRITORIES_SHARED_OUTPUT_ROOT`. Storage directory names are mapped
by `storageRoots` beneath the selected library root; paths that escape it are
rejected. Defaults retain established names such as `_backup`, `_reports`,
`_generation`, `_likeness`, `_actions`, `_junk`, `_retired`,
`_sandbox-state`, and `_tmp`. Preparation reports, library-sync reports,
library snapshots, and migrated run staging resolve through these configured
roots. Keep the configured roots disjoint; do not repoint them while a run is
active.

## The routine

### Agreed end-to-end flow and current cutover boundary

The Oct 23 clarification separates **source preparation** from **derivative
framing**. The prepared sandbox clean-start implements stages 1-5 and gallery
refresh in stage 6. The table is not the installed incremental `library.cmd`
sequence and does not authorize workflow retargeting. The
[intake plan](../plans/2026-10-23-image-intake-preparation.md)
owns upstream preparation/crop cutover; the
[upkeep plan](../plans/2026-10-22-library-upkeep.md) owns downstream integration.

| Order | Role | Output / safeguard |
| --- | --- | --- |
| 1 | Retain exact incoming bytes before transformations | Immutable run input, then checked publication of the original and retained evidence under `_processing\<owner path>\<set-key>` |
| 2 | Prepare at native geometry | v23 overlay/border preflight -> guarded first crop -> eraser -> residual crop -> confirmed-pattern reconstruction -> guarded no-proposal composition -> denoise/tone comparisons; preserve subject, skip unsafe/unavailable stages with reasons |
| 3 | Analyze and assign | Fresh geometry-correct detection/features; shared likeness policy; cast membership protection remains separate from processing |
| 4 | Publish the accepted reference | Prepared source in person `gallery` (or `review`), destination-prefix normalization with stable photo ID and history retained |
| 5 | Generate standard 944x1104 derivatives | Full-photo fit/pad, head framing and chest framing from the accepted source; framing crops/padding remain necessary, but must not rerun source-cleanup crops |
| 6 | Refresh viewers and selected workflow copies | Thumbnails use maintained derivatives, with raw/prepared comparisons available separately; sync verified explicitly selected derivative files to ComfyUI inputs |

The raw original is for recovery/comparison. The Gallery file is the native
working reference, not the normal workflow input. The user uses the 944x1104
outputs for ComfyUI. Full-photo padding preserves the prepared photo's aspect;
head/chest framing has its own crop/fit policy and quality checks. Do not make
all three identical or reinstate the retired frame experiment. A requested
crop cannot recreate hair already absent from the input.

**Subject-preserving composition (Oct 24 clarification):** source cropping
also removes excess background, not just screenshot clutter. The intended
sequence is retain original -> safe crops -> localized cleanup ->
final composition crop -> publish accepted native source -> padded derivatives.
Keep the visible person centered with breathing room, preserving head/hair,
torso, arms/hands and legs/feet in a full-body source. Do not force a fixed
aspect ratio or cut limbs to fill 944x1104; padding handles that canvas.
Centering follows the full visible subject, not only the face. Already-tight
inputs can skip either crop; retain wider useful context when subject bounds
are uncertain. Head/chest derivative framing is a separate later operation.

The FULL retained-preparation staging API publishes exact incoming bytes under
`_processing/<owner path>/<set-key>/original.ext` (the owner path mirrors the
person folder, e.g. `_processing/Angels/Angelica/<set-key>`; Nov 2, 2026); the
accepted native image remains in `gallery` or `review`. New opt-in LEAN publications
reference that native file instead when the original bytes match exactly,
and share exact-equal native variant roles with it. Differing originals
are still kept in the set. Its declared variants (including
denoise/tone, masks, previews and padded comparisons), photo detail and recipe
are retained in the same `_processing` set. The 32-hex set key covers the
immutable source path, source photo ID, matching domain, original SHA-256 and
full recipe; byte-identical distinct photo records are not deduplicated.
The manifest preserves and verifies those full identity fields, not just the
short directory key. It copies only that
retained row's artifacts, not discarded candidates or historical runs, and
refuses existing sets rather than overwriting evidence. This staging API does
not itself run preparation or enable the production library cutover.
Copied variants use short deterministic filenames directly inside the set,
avoiding repeated SHA-256 directory names and Windows path-length failures.
The manifest maps each exact source artifact path to its published path;
detail links are rewritten without changing artifact bytes or checksums.
Retained detail pages identify themselves as retained intake evidence, with
current-native and available gallery/history return links. They distinguish
the preparation source's photo ID (which may be unregistered) from the
current published photo ID in the retained navigation. The shared
`retained_preparation.refresh_detail(root, current_photo, photo_id=None)`
refreshes navigation after viewers and maintained derivatives exist, updating
the detail and manifest checksums together. It links full/head/chest outputs
only when their maintained source/output hashes and recipe verify. Staging
callers must capture their final file inventory after this refresh.
Clean-rebase staging can pass `include_gallery_navigation=True` to include
conventional gallery/Review/history return links before those required
post-install pages exist; derivative links still require existing verified
outputs. This permits capturing final retained hashes before publication,
without mutating published evidence afterward.

The bounded per-photo manifest records the original checksum, selected native
checksum, exact current path, stable photo ID and matching domain. Overview and
Review prefer this link only after verifying the current photo and every
retained artifact; neither basename nor photo-ID similarity proves a move.
Originals housekeeping preserves `_processing`; routine backups retain the
retained sets rather than treating comparisons as disposable outputs.

`_processing` is **installed processing history**, not a queue of incoming
photos and not a second canonical Gallery. Likeness/workflow inputs use the
selected native photo and its maintained derivatives; unselected denoise/tone
images and alternative padding are diagnostic evidence, not all required for
that routine use. They remain dependencies of the current comparison detail,
manifest verification, move/undo and the preserved FULL comparison. Removing
individual files breaks that contract. LEAN avoids some new copies but does
not retroactively prune FULL sets. A supported migration must update ownership,
links, hashes and recovery together; independent COMPACT/COLLAGE output alone
does not authorize deleting the installed evidence.

Same-owner originals renaming updates the manifest with rollback on failure.
Matching moves transfer the entire verified retained set with their journal:
the original and every declared artifact move to the new owner, the manifest
records the new native path, and undo restores the exact previous manifest and
bytes. Source versions are frozen before backup and checked again afterward;
existing destination sets, changed evidence and cross-domain transfers refuse
before mutation. Do not manually move these photos or owner folders. Derivative framing remains
separate: never copy padded outputs back over retained originals.
Whole-identity category transitions and merges with retained directories are
planner holds, not partial folder moves. They leave the source set untouched
while unrelated photo membership moves remain eligible in the same run.
Manual photo actions use the same retained-set transfer boundary, including
Review moves, rejection to Various, retirement and Junk. Their exact transfer
snapshots live beside action recovery reports under `_reports/runs/`; undo
checks those snapshots and all current retained hashes before moving anything.
Whole-person folder renames with retained sets are explicitly held rather
than orphaning lineage; same-slot metadata-only name changes do not move sets.
The shared Intake runs navigator also discovers checked intake-only receipts
under `_sandbox-state/<run>/intake.json`, using only that run's fixed
`inputs/_reports/preparation/all` report and source mirror. Receipt input hashes,
manifest checksum and full preparation verification must pass before links
appear. These entries are labelled staged/intake-only, never accepted
publication or inferred current-photo continuity. Reports outside this
conventional run directory are not automatically discovered.

Removing an external bar is not repairing text over hair. Blending/inpainting
may synthesize plausible pixels rather than recover the true hidden image;
such repairs require a recorded mask/recipe and must not silently become
trusted identity evidence. When unavailable/unsafe, retain content and expose
the warning, without forcing manual intervention solely for overlays.

**Crop/repair refinement (Oct 23):** consider each edge independently.
Remove separable external UI panels first, not only perfectly uniform strips.
If that clears the image, skip repair. Otherwise attempt localized repair of
remaining graphics where validated; if unsuccessful, a finishing crop may
trade some lower-body/background coverage for less clutter. This is not
permission to cut head/hair to satisfy a clean-image target. Do not repeatedly
crop an image until a detector reports no text. Record crop coordinates,
repair masks/results, skipped-stage reasons and any sacrificed body coverage.
Keep original, first-crop, repair and finishing-crop comparisons separately.

**Eraser and purpose-specific references (Oct 23 follow-up):** use "eraser"
as the user-facing name for a targeted masked repair attempt, not a promise
of recovered original pixels. Crop/eraser attempts may alternate as bounded,
traceable candidates; retain the last safe result and stop on no improvement
or uncertain subject loss rather than progressively destroying context.
If erasing right-side reactions fails, a side crop can be preferable to
keeping clutter when it avoids the useful person region. Background and
flowing dress edges can be expendable; arms, hands, torso and outfit details
must be considered, not just the face. Losing legs is purpose-dependent,
not an unconditional acceptance rule. Later padding standardizes the canvas
but cannot restore discarded pose/outfit evidence.

Keep all three standard derivative roles available for explicit selection:

| Reference | Useful starting point, not an automatic rule |
| --- | --- |
| Gallery/full 944x1104 | Carry useful outfit, body pose or composition into a workflow; a source already in an A pose can help an A-pose target |
| Chest 944x1104 | Retain face/hair and upper-body context while reducing lower-body pose influence |
| Head 944x1104 | Emphasize identity when crouching/lying or another source pose fights the target; body/figure/pose tags still describe the desired output |

The user tested a variety of these roles in `0_Edit`; usefulness depends on
the expected output and must be compared in ComfyUI. No universal best framing
or automatic full-to-head/chest switch follows. A cleanup recommendation is
not a workflow-reference ranking. Preserve the recoverable fuller source so
a crop suitable for a head/chest task does not erase the option of using
outfit/pose context later. Pixel-change or face-similarity scores alone cannot
decide which reference best serves a particular generation.

Direct inspection of the two supplied examples establishes these pilot cases:

- `Screenshot_20261010_123511_Facebook.jpg`: top/bottom external app panels
  surround a clearly bounded photograph. The v5 solid-strip rule removes only
  34 top pixels, not the full top panel. A better first crop should retain the
  full visible head and useful body. Right-side reaction icons still overlap
  the photograph/dress and require separate treatment; removing panels alone
  does not remove all graphics.
- `Screenshot_20261010_123318_Facebook.jpg`: the search overlay crosses the
  hair, so a top crop is not a safe solution. The bottom comment/navigation
  panel is separable; remaining captions/icons could be repair candidates or
  motivate a higher bottom crop with recorded loss of lower-body context.

These observations guide intake I11 experiments, not automatic crop coordinates
or an accepted repair recipe. Small simple-background marks and large overlays
over hair/body need different safeguards. Face boxes are not hair segmentation.

**Still-installed paths to replace together, not abandon as legacy code:**

- `library_sync.plan` currently runs `originals` before matching and invokes
  `likeness crop`, which may replace working Gallery photos.
- Direct legacy `originals` calls still use `fit`/`headshot` screenshot cleanup
  by default. Do not use that route to regenerate prepared photos.
- The prepared clean installer and maintained-derivative path already disable
  screenshot stripping for verified prepared natives; `likeness crop` skips
  those natives too. This does not complete the incremental `originals`/ingest
  cutover. Viewer framing inspection and selected-input integration still need
  U7 acceptance against the same prepared geometry.
- `comfy_workflows.photo_library` enumerates full-photo scaled outputs;
  `headshot_library` recognizes deliberately selected headshots. Chest output
  generation does not yet establish complete chest selection/repoint/sync
  support. Preserve existing choices; do not silently switch framing.

At cutover, ordinary library runs must stop the old source-overwriting crop
route, and direct legacy crop commands must explicitly redirect/refuse or
offer a clearly separate recoverable migration mode. Keep existing crop-history
and undo/recovery records usable. Detect/cache face coordinates against the
accepted prepared bytes; old source coordinates cannot be reused after a crop.
Version derivative recipes and verify regeneration/recovery rather than
changing existing provenance records to bless new pixels.

These are intake I12 and upkeep U7 acceptance requirements. The current sandbox
prepared installer does not authorize the incremental/production cutover or
retarget workflows. Earlier sidecar reports are experiment evidence only.

### Experimental preparation comparisons (sandbox only)

This launcher reads sources without changing them and writes sidecar comparisons;
it is not a change to `library.cmd` or permission to replace Gallery photos.
It includes retained Angel/Sister cores
without reassigning them. The example uses the default reports root; use the
configured `storageRoots.reports` path if it has been changed. From the repo
terminal:

```bat
bin\prepare-images.cmd --root "B:\Sovereign Territories Sandbox\Working" --out "B:\Sovereign Territories Sandbox\Working\_reports\preparation\YOUR-NEW-RUN" --limit 28 --dry-run
```

Use the same command with `--apply` instead of `--dry-run` to save exact input
bytes and separate control/geometry/denoise/tone comparison files; `--check` verifies
source and artifact hashes without writes. Default limit is 28; `--limit 0`
explicitly processes all active Gallery/Review sources into sidecars. Sampling
round-robins categories/identity folders, preferring screenshot-named photos.
It is not a labelled representative dataset or automatic quality selection.

For only the new unsorted test images, add `--source-folder "Various\gallery"
--limit 0` to the same launcher with a new run directory. This reads all supported
images directly in that folder, not Review, other identities or subfolders.
It leaves the incoming files in place. The report explains every role and
links the **provisionally selected cleanup/composition**, with its reason.
The v23 recipe below can select masked cleanup/reconstruction and a guarded
no-proposal composition; selection is not a measured enhancement winner or
hair-safety guarantee. A missed screenshot heuristic does not mean clean.
Control means oriented/sRGB only. Denoise and tone remain separate comparison
alternatives. In explicit FULL evidence, only the recommendation and denoise/tone
alternatives receive 944x1104 padding; masks and interim candidates remain native-sized.
Retained Gallery evidence supports this sparse padding and preserves the
separate padded-original record when the recommendation is the original.
Detailed evidence remains required while the flow is unsettled. Labeled
composites are review aids, not substitutes for exact originals, selected
inputs, masks or recovery lineage. Summary retention and production-intake
terminology are acceptance-gated follow-ups in performance T13/T14, not
permission to delete current reports.

#### LEAN evidence default (fresh v23 reports)

For a **new bounded** comparison, LEAN is the default; start with
`--limit 6 --dry-run`, then `--apply`. Explicit `--storage-mode full` keeps
richer alternate padded diagnostics. Repeated apply with no mode preserves
the saved report or interrupted recovery binding, including historical FULL.
Conflicting interrupted modes require an explicit choice or a new output.
`--check` reads the saved mode from the manifest and
fully verifies sources/artifacts; it does not convert an existing report.
The menu's preparation preview offers `full`, `lean` or saved/default mode.
Older processing recipes keep FULL compatibility. Fresh
`sandbox-rebase.cmd` runs also default to LEAN;
ordinary `library.cmd` has not changed defaults.

Recovery is a separate, run-bound policy. `rebase-flow.cmd --recovery-mode
disposable` is explicitly sandbox/LEAN only: freeze raw inputs without
pre-intake originals/derivative generation or a full baseline backup,
recognize their IDs without renaming them, and normalize final destinations.
Exact byte-identical loose Various arrivals fold into canonical inputs before
preparation/matching, retaining alias provenance rather than extra votes;
changed same-ID inputs and Artist/named identity boundaries remain guarded.
Transaction rollback remains until publication is verified, then its
run-local old trees retire after hash/inventory verification. Cleanup failure
leaves an applied receipt and can resume; unknown/edited rollback files refuse
deletion. Exact source evidence, movement/Families reports and viewers remain.
Use the same recovery mode on apply/resume/check. No undo is promised in this
profile: recovery is a full sandbox reset. Ordinary `full` recovery still
requires the baseline backup and retains exact undo. This does not enable
FAST or skip subject/crop/erase quality guards.
Full reset retains changed gallery `z_*.txt` name-history sidecars in its
verified metadata review bundle, keeping current Production's version active.
Conflicting image bytes or unrecognized metadata still require review.
The per-run movement recap lists explicit exact-arrival aliases against their
canonical input and final destination without inflating the photo count.
Disposable pages explicitly state reset-only recovery, not undo.

LEAN preserves original/control/recommended panel labels while aliasing
exact-byte roles within each photo to the same file, including previews.
Only the selected recommendation receives workflow padding. Since Nov 4
([layout LY14a](../plans/2026-11-02-library-layout.md)), LEAN no longer renders
the comparison-only denoise and tone alternatives: they were never
auto-selected, yet cost over half the preparation CPU and about 8.5 GB per full
intake. Their steps are recorded as `skipped` with a LEAN reason. Use a
separate FULL comparison when those alternatives or their padded versions are
needed; per-variant on-demand generation is not implemented. Older LEAN
reports that contain them still verify. Apart from those two comparison
renders, LEAN skips no processing and is **not FAST**: processing
profiles remain a separately gated quality change. Different byte encodings
of apparently identical pixels remain distinct, including raw JPEG versus
normalized PNG. Sources and existing evidence are never pruned or rewritten.
Decided Nov 2, not yet implemented ([library layout](../plans/2026-11-02-library-layout.md)
LY2): the new `_processing` store's LEAN keeps no unselected denoise/tone
alternatives and no `control` copy equal to the original.

The first six real installed-photo FULL/LEAN comparison retained identical
recommendations, native/preview hashes and recommended padding, with 62 to
46 image files and 61,128,917 to 42,901,872 image bytes. Twelve unselected
padded images and four exact original/control copies were avoided.
This is a bounded, already-prepared input sample, not a full-library savings
forecast or an installed LEAN migration. Complete evidence and the next
conditional-`gallery_org`/installed-native work live in
[storage S25/S26](../plans/2026-10-28-storage-operations-and-retention.md#oct-31-lean-producer-proof).

#### Installed LEAN, COMPACT and COLLAGE experiments

For a **new** rebase, the usual preview/intake commands use LEAN; specify
`--storage-mode full` for richer diagnostics. Resume with the saved mode or
omit the option to use the recorded
mode. A conflicting explicit mode refuses; nothing converts an applied run.
LEAN retained format 2 references its own installed native photo for all
exact-equal roles. It creates `gallery_org` only when source original bytes
differ. Renames, owner moves, undo and backup restore must carry that lineage;
another photo with identical bytes is not an allowed substitute.

New preparation manifests and index pages include recipe-derived outcome,
recommendation and step/status counts, distinct image files/bytes, image-role
references, worker count and current-invocation preparation wall time.
The timing stops before final publication/verification and is not end-to-end.
Image totals exclude manifests, HTML, mirrors, installed copies and backups.
Historical manifests without statistics remain valid.

Convert a verified FULL or LEAN report into a **new independent** history:

```cmd
bin\preparation-history.cmd --root "SANDBOX\Working" --report "REPORT" --out "Working\_reports\preparation-history\NEW" --mode compact --dry-run
bin\preparation-history.cmd --root "SANDBOX\Working" --report "REPORT" --out "Working\_reports\preparation-history\NEW" --mode compact --apply
bin\preparation-history.cmd --root "SANDBOX\Working" --out "Working\_reports\preparation-history\NEW" --check
```

Replace the example paths with absolute paths. Reports inside a verified
rebase input mirror are supported. COMPACT keeps downsized JPEG diagnostics
(640-pixel long edge); COLLAGE makes one labelled stage sheet per photo.
Both preserve exact original, selected native and selected padded payloads
once per photo, with provenance/role mappings. The layout is shallow, without
cross-photo or cross-artist pooling. Limits: 1-64 photos; oversized or linked
paths refuse. The source report is rechecked before atomic publication.
Repeat apply/check safely reuses the same verified conversion.

These are **lossy historical views**, not exact masks, alternative-stage
processing inputs or full rollback. FULL remains available. Conversion alone
is additive storage: it deletes no source report and reclaims zero bytes.
Do not prune a run needed by an installed receipt, undo, backup, history link
or production dependency. Existing `storage-retention.cmd` clearances apply
only to its supported superseded runs; generic report-to-bundle PRUNE is
not implemented. Selective FULL reproduction also requires the exact source,
recipe, model/config/runtime, and is not guaranteed by a collage.

#### Lossless cold-backup packing and verified retirement

```cmd
bin\backup-archive.cmd "COMPLETED_SNAPSHOT" --out "ABS_REPO_TMP_NEW" --format hybrid --dry-run
bin\backup-archive.cmd "COMPLETED_SNAPSHOT" --out "ABS_REPO_TMP_NEW" --format hybrid --apply
bin\backup-archive.cmd --check "ABS_REPO_TMP_NEW"
bin\backup-archive.cmd --restore "BUNDLE" --destination "ABS_REPO_TMP_NEW_SNAPSHOT" --apply
bin\library-backup.cmd --restore "MATERIALIZED_SNAPSHOT" --destination "NEW_RECOVERY" --apply
```

Use absolute paths. This bounded experiment allows at most 20,000 snapshot
files / 2 GiB and writes only below ignored repository temporary storage.
Without an explicit library root it cannot pack the 42-GB baseline. Exact payloads
are packed once with path/mtime aliases, including the original manifest.
For older snapshots that still contain managed derivatives, packing omits
only files proven reproducible byte-for-byte from a retained source without
external preparation. The independent bundle check rerenders them, and
materialization reconstructs the exact original snapshot and manifest.
Edited, unowned and otherwise unproven files remain packed. Older v1 bundles
remain readable; omission-enabled bundles use the v2 recipe.
Hybrid stores compressed image formats and deflates text; `--format stored`
is the control. Independent check needs no source snapshot. Materialization
reconstructs the directory snapshot for ordinary verification and recovery,
including regeneration metadata. Report the bundle size, build/check costs
and materialization **plus** ordinary restore time, not extraction alone.

The menu's backup entry offers this preview. It never removes the original
snapshot or makes the archive eligible for automatic backup selection.
Default directory backups omit only proven regenerable derivatives/browser
files; `--full` retains generated browser files but still omits proven
regenerable derivatives. Generated browser pages need rebuilding after
default recovery. A collage is never an exact backup, and automatic
backup/report PRUNE is not enabled by this experiment.

For explicitly authorized **older library backups**, `--library-root` enables
larger bounded packing (100,000 files / 64 GiB; 128-MiB metadata). Durable bundles
belong below `LIBRARY\_backup\_packed`, already excluded from ordinary snapshots.
Check/restore need the same library-root option. Snapshot manifests are retained
byte-for-byte; each bundle has a sealed independent index and receipt. Automatic
backup selection still requires a directory snapshot: the newest complete
snapshot and the sole sandbox FULL baseline cannot be retired.

```cmd
bin\backup-archive.cmd "OLD_SNAPSHOT" --library-root "ABS_LIBRARY" --out "ABS_LIBRARY\_backup\_packed\OLD_NAME" --dry-run
bin\backup-archive.cmd "OLD_SNAPSHOT" --library-root "ABS_LIBRARY" --out "ABS_LIBRARY\_backup\_packed\OLD_NAME" --apply
bin\backup-archive.cmd --restore "DURABLE_BUNDLE" --library-root "ABS_LIBRARY" --destination "ABS_REPO_TMP_SNAPSHOT" --apply
bin\library-backup.cmd --restore "ABS_REPO_TMP_SNAPSHOT" --destination "ABS_REPO_TMP_RECOVERY" --apply
bin\backup-archive.cmd --prune-source "OLD_SNAPSHOT" --library-root "ABS_LIBRARY" --bundle "DURABLE_BUNDLE" --materialized "ABS_REPO_TMP_SNAPSHOT" --recovered "ABS_REPO_TMP_RECOVERY" --dry-run
```

Only after inspecting the preview, repeat the last command with `--apply`.
This is **explicit permanent deletion**, not a fallback from failed recycling.
It requires exact source/archive equality, actual materialized and ordinary
recovery proofs, a verified newer directory snapshot and no explicit live
run/undo/cache references. Only indexed files are deleted. Interrupted deletion
has a sealed receipt and resumes; unexpected files halt it. A completed repeat
independently checks the retained archive, even after disposable proof cleanup.
The sibling `OLD_NAME-retirement.json` records the source's retirement and
retained bundle. Do not edit historical snapshot manifests to hide missing data.
Manifest mismatches or unreadable bytes hold a backup for investigation.

Independent payload checks and materialization follow the archive's physical
digest order. Materialization reads each distinct archived payload once, then
copies aliases locally and restores their individual mtimes. This avoids
thousands of backward archive seeks without changing hashes, memberships or
recovery requirements. Final snapshot/source/archive checks are not skipped.

The separate `bin\backup-retire.cmd` tests current/legacy **synthetic** fixtures
below ignored `tmp\retire-proof` on local NTFS: preview, recycle, raw Bin identity
and content check, then actual Shell undelete. It refuses production paths,
non-NTFS volumes and permanent deletion. `--check RECEIPT` and
`recover --receipt RECEIPT --dry-run` are read-only; recovery requires `--apply`.
Actual current/legacy physical tests passed, including original-source and
comparison preservation. B: is exFAT and is not eligible for that guarded API.
Never report recycled bytes as freed disk space; no whole-Bin emptying is provided.

#### Complete same-input rebase replay

`bin\rebase-replay.cmd --dry-run` verifies the retained applied FULL baseline,
its complete original input set, cast policy and inherited curation without
running models. `--apply` creates a **new isolated** LEAN sandbox under ignored
`tmp\r4`, then measures preparation, fresh matching, installation/check,
backup and materialized recovery. `--check` verifies completed evidence.
The installed FULL baseline is never replanned or overwritten.
Hot replay backups explicitly use full directory scope: omission's
regeneration proof saved space but was materially slower in the paired
sample. This does not turn LEAN preparation back into FULL evidence.

The first full replay completed 3,072 intake outcomes but stopped at the
exact comparison on 50 sources; it has not passed matching, installation
or full-scale recovery. Numerical inference variation remains unproven.
Keep the gate and inspect the saved blocker before another full intake.

The original `tmp\r3` failed replay remains unchanged. Controlled repeats of
all 50 affected sources now reproduce exact baseline role hashes at four threads;
paired FULL/LEAN tests isolate the differing six-thread runtime. The fresh
replay therefore requires three workers/four threads each on this 12-thread host,
sets the serial model-thread environment to four, and records the runtime in its
receipt. A different host/worker budget refuses instead of assuming byte parity.
No baseline/diagnostic image is copied into the new preparation report.

Replay setup must preserve non-image identity provenance too. The frozen
source-overlay receipt supplies exact Source `z_*.txt` name/history inputs;
the independently sealed pre-install backup supplies pre-existing Working
summaries, including cast and Artist folders without current photo inputs.
These roles are recorded separately. Source summaries join the immutable
source manifest, not the preparation input count. Installation must reproduce
all frozen installed summary paths and hashes before backup/recovery acceptance.
The image-only `tmp\r4` replay failed this gate (181 versus 273 summaries);
keep its evidence unchanged, rather than copying final FULL summaries into
an applied run or weakening the check. A corrected replay uses a fresh named
output under `tmp\r4` and original pre-run metadata, not final output fixtures.

Recovery rebuilds People Overview/Review/history with
`people-gallery.cmd --reports-only --apply`, not ordinary housekeeping.
Preview first with `--reports-only --dry-run`; `--reports-only --check` checks
report state without maintenance. This option cannot settle actions or maintain
photos. Restored source/category and retained-lineage equality remain mandatory
after viewer rebuilding. A maintenance preview's proposed rename or derivative
change is not permission to change the exact recovered snapshot.
The replay records the complete original byte-checked restore before rebuilding
reports. Its final check verifies source/category bytes against that backup and
rebuilt People/Artist reports against a separate sealed report inventory.
Only those report namespaces and the generated pairing summary may differ;
unrelated analysis files and all non-report backup entries must still match.
History at a relocated root uses the saved intake configuration to bind the
original library, run, input mirror and preparation-output relative paths.
It preserves the original manifest/receipt bytes and checks every **local**
input/artifact. Missing or conflicting root bindings remain unverified;
ordinary preparation verification still requires its original root by default.
Verified relocated history is still comparison evidence, not publication
acceptance. The complete replay also requires 2,793 People and 279 Artist
verified history rows, so an empty but loadable page cannot pass.

Equality gates compare all common native/preview/selected-padding roles,
recommendations and general matching destinations before installation.
Lossy history conversion and backup packing remain optional, not automatic
extra copies on every routine run. Compare complete phase denominators and
overlapping storage scopes; a different volume or concurrent ComfyUI load
prevents attributing all observed time differences to LEAN.

For a real mixed end-to-end comparison, use a short ignored output path
(the long aligned-face filename must fit OpenCV's Windows path limit):

```cmd
bin\storage-experiment.cmd --root "B:\Sovereign Territories Sandbox\Working" --out "C:\Soverign-Territories\soverign-territories\tmp\s1" --limit 24 --dry-run
```

`--apply` copies the same balanced sample of Various and assigned Galleries
into isolated FULL/LEAN sandbox roots, then exercises preparation, real
matching, install/check, Gallery/Overview/Review/history publication, exact
backup/materialized restore and both history conversions. The supplied
library is read-only. `--check` verifies persisted bytes and native-reference
lineage. A failed incomplete output is retained for diagnosis and requires
a different short output, not silent continuation. Completed repeat apply
does not rerun preparation; it verifies the saved experiment.

The HTML/JSON summarize individual stage wall times, preparation counters,
active installed files/bytes, overlapping mirror/report/backup/restore scopes,
and history conversion/verification totals. Do not sum overlapping scopes.
FULL runs first; model/cache warming, simultaneous tests/ComfyUI load and
different volumes limit timing conclusions. No automatic FAST recipe, source
PRUNE or frozen-baseline migration follows from a sample. The later
evidence-default decision is separate from changing the processing recipe.
For a second changed-image cohort, `--sources LIST.json` accepts exactly
`--limit` relative active paths, balanced between Various and general assigned
Galleries, including at least three Angel and three Sister core candidates.
An immutable earlier input mirror can be the read-only `--root`; this
replays unprocessed originals instead of measuring only already-cleaned
installed recommendations. The source-list choice and every input SHA are
preserved through the resulting experiment receipt.

Current v23 checks known overlay patterns, borders, screenshot layout and
uncertain glyphs before cleanup. No detected proposal retains original pixels
as **unassessed**, still runs person detection, and can recommend a composition
only when the grown-subject mask-loss guard passes. A miss does not certify
clean pixels; hair and feet still need visual review. Pattern proposals are
reused; person-sensitive clutter
checks run with the mask/current crop when needed, and post-fill residual
detection remains. Confirmed patterns can still enter synthetic reconstruction
even off the person; the separate guarded/synthetic policies have not changed.
Published v22 and older reports retain their recorded pixels and contracts.
Measured results and the two-pass policy discussion live in the
[intake performance plan](../plans/2026-10-28-intake-performance.md).

#### Same-mask eraser A/B (comparison only)

`bin\eraser-compare.cmd` compares the **saved LaMa eraser** of an existing
preparation run with OpenCV Telea and Navier-Stokes inpainting (radius 3). Each
method fills the identical saved binary `eraser-mask` on the identical
pre-eraser input (the eraser step's traced input, never the final selection);
outside the mask the OpenCV outputs are byte-identical to that input, and this
is verified. List 1 to 64 exact report `source` strings in a JSON array, or
objects with `source` and an optional `sourceSha256` that must match the report
(no duplicates); every listed row is either compared or recorded as an explicit skip
(no saved eraser or mask), never silently dropped.

```bat
bin\eraser-compare.cmd --report "B:\Sovereign Territories Sandbox\Working\_reports\preparation\RUN" --sources "D:\path\sources.json" --out "B:\Sovereign Territories Sandbox\Working\_reports\eraser-compare\NEW-RUN" --dry-run
```

The root comes from the report's frozen manifest: either the sandbox `Working`
itself, or a clean-rebase intake mirror `Working\_sandbox-state\RUN\inputs` whose
`_reports\preparation\all` report is bound by that run's `intake.json` (manifest
hash, recipe and the complete source inventory); other roots are refused. `--out`
must be a new run directly in the real `Working\_reports\eraser-compare`, never
inside the intake run.
`--dry-run` (default) writes nothing; `--apply` stages and renames one immutable
run (native PNGs, padded 944x1104 displays, source/input/mask/baseline copies,
`sources.json`, `manifest.json`, `index.html`; the shared gallery banner is copied
once to `Working\_reports\_assets`) and repeating it only verifies;
`--check` re-verifies the selection, report binding, the selected report
artifacts, every output hash and the outside-mask rule, read-only, without
loading a model. Only the listed rows' artifacts are hashed, not the whole report.

Limits: no candidate is selected, recommended or assigned. Inside-mask pixel
change is not quality, and every fill is synthetic reconstruction, not recovery.
This is a post-crop reconstruction A/B, not an erase-first sequence; LaMa ran
at patch scale with a slightly dilated model mask but pasted only inside the
saved mask. Size or non-binary mask mismatches and any hash mismatch refuse the run.

#### Experimental erase-first sequence

The same launcher accepts `--sequence` with the same report, selection and
output-location arguments. Use a separate new run name; preview first, then
`--apply`, then `--check`. This does not alter v16 or any Gallery source.
Unlike the same-mask mode, apply uses the pinned local subject/LaMa models
and may download a missing model; preview/check never load models.

The experimental order is first crop, guarded localized erase, one residual
detection and subject-guarded crop, then framing. It does not use v16's
screenshot bottom-bar exception permitting large subject loss.
First crop is recomputed from the original, not reused from saved geometry.
For detected screenshots, paired picture/black-panel transitions at both outer
side strips, with coloured-content evidence, can identify the picture rectangle.
The first crop removes external UI panels while extending above the picture
to retain the **complete pill** for reconstruction. The later composition
removes that temporary extension. Face boxes remain protected. Person-mask
predictions outside the observed picture rectangle are excluded from this
panel-only crop budget; this is not the old below-hips app-bar exception.
Unpaired/ambiguous screenshots fall back to full-span solid borders. The
older face-margin panel heuristic remains a proposal, not selection evidence.
Residual clutter is evidence, not permission for an unbounded erase loop. Existing
heuristic overlay masks are not manually verified text/logo masks; face/body
and coverage refusals remain visible. Successful processing is not visual
acceptance, and a residual detection miss does not establish a clean photo.
Subject-box composition proposals are comparison-only: zero calculated mask loss cannot
prove that hair, shoes or other missed subject pixels are retained. The
ordinary experimental final keeps the pre-composition image and uses padding instead.
Every row retains original/saved-v16 views, native experimental candidates,
padded previews and its ordered trace. The manifest binds the frozen report,
selection, policy/model versions and output hashes. Failed publication leaves
no partial run; repeated apply verifies instead of rerendering.

For an explicitly requested head-overlapping search pill, add `--head-overlay`
to `--sequence` and use a separate output run. This automatically proposes the
complete detected pill and nearby outlined-icon masks without clipping them
at the face. New runs use the cleaned-input synthetic review branch: guarded
crop/cleanup first, then reconstruction on that actual final, retaining prior
cleanup and source coordinates. Successful reconstruction becomes the explicit
**recommendation for visual review only**, never original/core likeness evidence,
and may invent eyes/hair. The guarded fallback remains recorded. Cumulative
source-coordinate masks and outside-mask RGB preservation are recorded and
checked. Overlay proposals come from the pattern profiles in
`tools/art/intake_library/overlay_profiles.json`, read by `overlays.py`, on
every eligible image (not only when a pill is found):

| Pattern | Kind | Detection | Result |
| --- | --- | --- | --- |
| `phone-reel` frame | screenshot | Portrait (aspect >= 1.9); nav bar/comment panel/UP NEXT card rows anchor the bottom; a black top panel makes it `boxed`, otherwise `full-bleed` with a status band. A `boxed` picture ends where the black under it starts (caption lines on that black are cropped, not erased) | First crop to the picture box (the complete pill is kept); zone parts fill status glyphs, pill and its companions, top icons, rail, stickers, sliders, caption lines and avatar |
| `corner-text` watermark | any image | Short white text line in a corner (e.g. "Dola AI"), at least 0.7% of the height: thin bright strokes over their surroundings, at least 3 separate letters on one baseline, not touching the image edge. Two or more stacked, centred lines grow into a caption block with the title line above them | Filled box per line or per caption block |
| `corner-sparkle` | any image | Pale four-point star near the bottom-right corner: square box, tips touching the box mid-sides, empty box corners | Filled box |
| `letterbox` | non-reel images | Flat dark bars above/below the picture (blurred fill) that end at one sharp full-width edge, 2-20% of the height each; never across a face | Joins the first crop |
| `tilted-sticker` | any image | Rotated (8-82 degrees) flat pale card with dark lettering and straight contrast edges along its length, e.g. a music or date sticker; an end is extended over an album thumbnail when both long edges run on into it | Filled rotated polygon, not a box |
| `viewer-corner-icons` | any image | A photo viewer's pure-white close "X" (both diagonals, no arms on the sides) and a row of three evenly spaced "..." dots in the top 10%, within 20% of a side | Filled box per icon |
| reference logos | any image | Stored crops in `tools/art/intake_library/overlay_references/` (one per known logo, listed under `references` in the profile), matched at 0.6-1.6x relative size on a colour feature (`gold` or `white`), then confirmed by edge correlation at the same spot; first entry: `echoes-of-fantasia` | Filled box |
| `gmw` badge | any image | Closed magenta ring with silver lettering inside (ring coverage, isolation, letter band) | Filled disc slightly larger than the ring; colour-blob "logos" are never erased |

A new layout or mark is added as data in the profile file; only a new kind of
measurement needs code. A new logo is added by saving a tight crop of it into
`overlay_references/` and a `references` entry (feature, `shortSide` of the
source, threshold); check it against the 100-image sample for false hits
first. A miss is not proof of clean pixels. Face-overlapping
proposals other than the pill are refused, except a face whose centre lies
inside a pattern part (the reel's own avatar thumbnail); avatar faces on the
reel's UI panel also do not block the first crop. The reconstruction branch may fill
up to 30% of the picture (pattern-confirmed UI such as a rail column); the
guarded eraser keeps its 20% cap. Fills may alter a handbag or background
beneath UI.
The picture-boundary composition **is selected after reconstruction**, then
feeds all enhancements; full-bleed reels also drop the status band when the
person mask starts below it. Subject-mask-only framing remains comparison-only;
it cannot prove complete hair/feet preservation. No proposal
means a visible skip, not permission to erase arbitrary parts of a head.
Nearby-icon detection is a constrained shape/brightness heuristic, not
proof that a highlight is UI. Review both masks and results.
Earlier immutable runs retain their independent, unselected head trial and
original page layout; `--check` continues to verify those without rewriting.
Use a new output directory for the revised branch.

Add `--enhancements` to `--sequence` for independent native denoise, tone and
restrained unsharp-mask comparisons on the current review recommendation
(the selected reconstructed composition when available, otherwise the actual
selected reconstruction or guarded fallback).
Every candidate starts from the same input;
no repeated filter chain. Luminance/extreme-pixel fractions and Laplacian
variance are diagnostics, not calibrated blur/noise/exposure classifications
or quality scores. The recommendation retains the unenhanced prepared input.
Ineligible face assessments skip enhancements explicitly.
New pages show original, historical v16 baseline and current recommendation
as the first three panels. All stages carry visible status/border markings
and input/consumer labels; masks and rejected crops are not recommendations.

`bin\overlay-review.cmd` accepts the same `--report`, `--sources`, `--out`
and preview/apply/check arguments, but publishes reference proposals only.
It searches pill shapes and magenta badge-like regions, including positions
outside the old lower-corner heuristic. It does not erase, train a matcher,
confirm a GMW logo or label a person. Candidate crops, binary masks and source
coordinates/hashes remain **unconfirmed** until reviewed. Pink clothing and
similar shapes are expected hard negatives; confirm by source and candidate
ID in chat. At most eight candidates per row are shown with explicit truncation
warnings. Source bytes remain untouched, repeat apply verifies, and check
refuses missing/extra/tampered files or an attempted automatic confirmation.

#### Earlier sidecar recipes (v5-v13), not current selection rules

The following explains old immutable reports only. The v16 order and
selection rules follow this historical section; they supersede the older
automatic-rejection statements, not the retained old evidence.

Recipe v5 introduced non-mutating geometry planning: contiguous, full-span
near-solid black/white external strips qualify (channel range <=10, black <=20
or white >=235, at least five pixels, no more than 20% of the dimension).
It retains a two-pixel guard at the boundary. Broad flat backgrounds, thin
strips and content interrupted by text are left alone. This deliberately misses
many real screenshot bars rather than interpreting dark hair as removable UI.
Coordinates and unchanged reasons appear on each page and in the manifest.

**Recipe v6 introduced the per-image processing trace.** Each photo starts with three
views: original, recommended after crop/eraser, and final recommended source
for 944x1104 generation. The table records input, attempt output, kept selection,
status and reason for first crop, eraser, second crop, denoise and tone.
Statuses are skipped, attempted-selected, attempted-rejected or failed.
Skipped steps do not invent result images. Readable but unassessed/unsupported
operations are not labelled clean. All decisions are provisional for user tuning.

**Face eligibility precedes transformations:** use the existing local YuNet
model, shared human-face row filtering and .7/.5 detector retry, without
recognition, cache writes or downloads. No detected human face, or the largest
face's minimum dimension below 60 pixels (the current library/derivative
threshold), produces a report-only `junk-candidate`: retain exact bytes,
show the original, skip every crop/eraser/enhancement and padded candidate,
and recommend no source for generation. Default comparison `--apply` remains
sidecar-only. The separately requested disposition below can now route eligible
loose incoming Junk automatically without a per-photo approval.
Missing/broken detector is `assessment-failed`, not Junk or a clean success;
it skips transforms and exits nonzero. Unreadable inputs are separate errors.
This is not the complete legacy Junk rule: overlays alone are not grounds
for rejection, multi-face classification is not changed here, and missed
human detections remain possible. Tiny faces may be useful for other purposes;
the report exposes the measured size rather than deleting them.

**Recipe v7 records original matching scope.** Artists use the same detector,
cleanup trials, enhancements and 944x1104 padding as all other categories.
`Artists/<artist>/gallery` retains `Artists/<artist>` scope; nested artist person
folders retain that same original artist, never the general pool or another
artist. Artist intake without a known owner is labelled `Artists-unassigned`,
not silently general. Copies deliberately placed in `Various/gallery` may stay
there for these nonmatching tests, but their artist ownership is unknown.
For actual artist intake, use the owning artist's gallery. No pilot version
assigns identities; the existing artist-scoped grouping remains separate.

**Animals:** the early test asks whether there is a usable human-face candidate,
not whether an animal is present. Animal-only/no-human-face photos skip all
transforms and become Junk candidates. A usable human with an animal is not
automatically Junk. Shared `human_rows` confidence filtering can suppress weak
secondary detections, but is **not a species classifier**; missed humans and
animal false detections remain possible. Do not claim universal animal
recognition or crop around an animal as though it proved a human subject.
Use the report and manual Junk action to correct detector mistakes.

### Early Junk disposition (explicit sandbox opt-in)

After generating and checking a comparison report, use the same launcher:

```bat
bin\prepare-images.cmd --root "B:\Sovereign Territories Sandbox\Working" --out "B:\Sovereign Territories Sandbox\Working\_reports\preparation\YOUR-RUN" --quarantine-junk --dry-run
```

Review that batch preview once; `--quarantine-junk --apply` automatically routes
the eligible candidates without individual prompts. It verifies exact current
source hashes, creates a verified scoped `_backup` snapshot, and records
`junk-disposition.json` before moves. Sources go below `_junk/<original-path>`;
artist provenance, names and exact bytes/mtime are retained. No deletion,
matching, catalogue edits or derivative generation occurs. Repeating a completed
disposition verifies without rewriting. `--check` also verifies its journal,
recovery snapshot and moved bytes while keeping the immutable report intact.

Only unregistered loose `Various/gallery` and `Artists/<artist>/gallery` sources
qualify for this path. Registered identity folders, photos with catalogue
decisions/anchors, cast and selected-workflow sources are held explicitly for
the guarded staged-action route; held rows exit nonzero. Detector errors,
unreadable inputs, overlays alone and human-plus-animal content are not automatic
Junk reasons. Stale files, destination collisions and linked/escaping paths
fail without overwriting. The immutable report sets the scope; disposition
flags cannot be combined with new `--source-folder`/`--limit` selections.

`--undo-junk` previews recovery; `--undo-junk --apply` returns exact retained
files to their original incoming locations, after checking backup integrity,
collisions and new ownership/reference guards. This is deliberate mistake
recovery, not ordinary retry. Interrupted/failed journals block further automatic
work; inspect their move map and verified snapshot before recovery. A caught
mid-batch error rolls completed moves back; an incomplete status never reports
success. No production route or live preparation/crop cutover is enabled here.

### Guarded crop and repair candidates

For usable reel screenshots, v6 tests black external-panel transitions with
local face-margin guards rather than applying one fixed rectangle. The recipe
records thresholds and model hash. It is still narrow black-panel detection,
not general app-layout, hair or body segmentation. First-crop geometry may be
provisionally selected; unflagged/unsupported layouts retain content with reasons.

In v8-v13 the eraser was a **rejected-for-automatic-use trial**.
Since v8 the old right-only search includes bounded white strokes at all
edges, magenta lower-corner emblem envelopes, and neutral top-bubble envelopes
on detected reel screenshots. Corner trials do not require a reel flag.
Expanded face/hair regions exclude generic strokes and corner trials.
In v10, complete detected neutral bubbles may override the hair margin only
when they do not intersect the detected face box plus 2% (minimum 2px).
A face-intersecting bubble is refused whole, not partially repaired.
The trace records excluded pixels, complete-shape attempts/refusals and final
mask coverage. The local Telea radius-3 mask and result are both shown,
never automatically accepted. These heuristics are not
general text/logo detection. They can affect real clothing/background detail,
leave artifacts or invent incorrect fill; they do not restore hair under
large top overlays. Complete bubble removal can leave a conspicuous streaked
hair cap; protecting hair can instead leave the bubble untouched.
Filling a logo can replace fabric/marble with conspicuous smearing.
After a rejected eraser, one mask-directed left/right/bottom crop can be shown
from the last selected input if expanded head margins fit and area loss is at
most 30%. Mask removal per area lost only prioritizes a comparison; it is not
a quality score. The candidate remains rejected because
arms/body/outfit loss is unverified. No repeated eraser/crop search or automatic
repair/body-aware crop acceptance is implemented.
v13 also compares a top cut at a detected outlined oval's actual lower edge
plus a small guard on reel screenshots. It requires face evidence, clearance
above every expanded head margin and at most 30% area loss. A banner across
hair cannot be declared safe to crop just because the face would fit.
The top trial remains rejected automatically; when refused, reasons say
whether the top banner remains unresolved even if another edge crop is shown.

v11 also shows **eraser-ns**, Navier-Stokes radius 3, alongside the Telea
eraser on the exact same selected input and mask. Its separate manifest
comparison records method, input, mask, result and reason. It cannot change
the five-step selection chain or feed downstream crops/filters. Failures are
explicit and do not discard the other comparisons. Both local methods smear
the inspected hair/fabric/marble regions and remain automatically rejected.
v12 supplements neutral-fill detection with bounded closed rounded-outline
hypotheses on reel screenshots, so some translucent/colored top banners now
receive complete masks too. Overlapping hypotheses merge before face refusal
and reconstruction. The observed `204050` banner is now removed in the trial,
but stretched replacement architecture remains unacceptable; no new automatic
repair selection follows from this additional coverage.

The historical v8 source-preserving UAT run is
`_reports/preparation/visual-uat-20261023-v8/index.html`; earlier reports are
immutable and remain separately verifiable. It retains about 1.99 GB of
comparison evidence, not just regenerable viewer thumbnails. A graphic-free
crop can still be rejected because of outfit/body/context loss; the current
recommendation is a conservative preserved source, not an objective visual
quality winner. The [intake plan](../plans/2026-10-23-image-intake-preparation.md#v8-result-and-direct-visual-acceptance-boundary)
records inspected examples and next benchmark/reconstruction/crop work.
The bounded v9/v10 replay uses 12 exact retained inputs at
`B:\ST-v9\Sovereign Territories Sandbox\Working\_reports\preparation\`;
the two reports add about 363 MB. v10 attempts complete bubbles across hair,
but inspected fills are not accepted. The same plan records the remaining
translucent-bubble, mask-quality, reconstruction and purpose-specific crop gaps.
The `v11/index.html` replay in that same directory adds the identical-mask
Telea/Navier-Stokes comparison (about 206 MB retained evidence).
The `v12/index.html` replay adds the outlined-banner correction (another
206 MB); immutable earlier comparisons are not overwritten.

#### Current v20 recipe and comparison behavior

The current recipe is `preparation-comparison-v20`. It promotes the proven
100-image sequence through shared code, rather than maintaining a separate
benchmark implementation:

**guarded first crop -> eraser -> residual crop -> confirmed-pattern
reconstruction -> composition -> enhancement comparisons**.

The first crop removes confirmed exterior borders/panels while preserving
the person and repairable hair. Small confirmed clutter is erased before the
residual subject-guarded crop. Confirmed head/pattern overlays can take a
separate masked reconstruction path; masks and synthetic provenance remain
visible. The final composition uses the repaired image and observed screenshot
picture boundary, not a stale eraser candidate or a subject-only crop. The
complete candidate graph and selected ancestry are retained in the report.
Clean controls retain their original bytes for publication.
Version 18 strengthens transparent GMW ring/central-letter confirmation and
requires horizontal flatness at the bottom of a phone navigation panel.
Dark clothing alone cannot establish that external panel. Published v17-v19
reports remain readable with their recorded decisions and pixels; they are
not silently regenerated with the new detectors.
Inside an already confirmed phone frame, paired bright horizontal outlines
must also have both rounded caps before they can confirm a transparent search
pill. Parallel lines or a rectangle alone are insufficient.
V20 also proposes a lower-left nested reel inset only inside an already
confirmed phone-reel frame, and only when a small secondary face, visible
bilateral side edges, a bright top bezel and a dark inner header agree. The
detected box is clipped to the observed picture boundary. This does not cover
phone overlays on ordinary photos or other inset layouts; misses remain
unresolved rather than being labelled clean. The targeted eight-image proof
is awaiting visual review; Ruby's lower-left fill is visibly soft and Harlow's
clothing artifact remains open. Published v17-v19 reports keep their recorded
recipes and pixels and remain readable.

Final recommended pixels are the shared input for Gallery, likeness and
ComfyUI in the authorized sandbox rebuild. Exact originals, variants, masks
and processing history follow the assigned photo; matching also retains its
exact aligned face separately. Reconstruction does not claim recovered
identity or automatically replace protected cast anchors. See the
[likeness guide](likeness.md) for matching evidence and rebase safeguards.

Denoise/tone consume the selected cleanup image, never a rejected eraser or
second crop. Both are rendered for review but not automatically accepted:
there is no calibrated benefit/detail-preservation test yet. A filter failure
retains the last safe cleanup selection rather than reverting a good crop.

**Published v16 compatibility:** from v14 a pure overlay crop can become the cleanup. From v16
(`preparation-comparison-v16`, `tools\art\intake_library\`) the order is
**first crop → second crop → eraser → composition → enhancement comparisons**:

- **Second crop** trims each side past its edge clutter (icons, the search
  bubble, app bars, corner logos) only as far as a Mask R-CNN person mask
  allows (at most 0.5% of the person lost). A screen-wide app bar may cut the
  legs well below the face.
- **Eraser**: LaMa repaints the clutter the crop could not reach, on the
  second-crop output, and the result is selected. Faces, cards lying on the
  body and fills over a fifth of the picture are never repainted.
- **Composition** frames the whole person with a small margin, widened
  toward 944x1104. When the mask stops mid-leg, the bottom is kept.

The two models download once, with pinned hashes, into the configured
`modelCacheRoot\models` (default
`%LOCALAPPDATA%\sovereign-territories\models`; about 400 MB; `torch` and
`torchvision` must be installed; CPU is enough, about 20 s per photo).
Older reports (v5-v19) still verify through `intake_library\legacy.py`;
their recipes and artifacts are not rewritten. Results, decisions and known
gaps are in the intake plan.

For detected reel screenshots, `ui-crop-proposal` also shows the existing
`screens.clean_box` rectangle. It is **comparison only**, never recommended or
fed to enhancement: a fixed rectangle may cut hair/body. The selected cleanup
is the enhancement input. Cropping removes pixels; it does not reconstruct
overlaid hair. Unresolved graphics still pass
through with a reason for later ComfyUI cleanup, without a manual-intervention
requirement. Person-aware framing is not a guarantee
that every detected body or limb boundary is correct.

Open `index.html` in that run directory. Click a candidate for the larger
per-photo page: retained input, control/candidates, then their padded 944x1104
examples. Candidates never replace Gallery sources or the maintained derivatives.
All crops/eraser attempts from this launcher are sidecars. It does not run
identity matching, update the likeness cache, settle actions or change ComfyUI.
Apply may download the pinned models once and the recipe may select their output
provisionally; preview/check do not perform inference/downloads. Denoise/tone can make a
clean image worse; neither is accepted automatically. Native geometry is separate
from downstream padding/resizing; there is no detail-recovering superresolution.

`originals/` retains exact **current** input bytes before decoding; these may
already be cropped. SHA-256 and filename-derived stable photo ID are recorded
in `manifest.json` against the versioned recipe. No raw provenance is invented.
The overlay heuristic is informational: retain the original, show
`original-overlay-unremoved`, and do not block processing or require manual
approval solely for an overlay. ComfyUI can clean it later. Filter failures
show `original-enhancement-failed`, retaining original/control without blocking.
`original-unassessed` is not a claim that a photo is clean. The prepared sandbox flow publishes selected cleanup and verified retained
evidence into People/Review. Automatic denoise/tone selection and the ordinary
incremental production cutover remain unimplemented.
Border/panel recommendations use `cropped-border` or
`cropped-border-overlay-unremoved`; these describe the candidate, not a change
to the live Gallery file. In v6 an enhancement failure retains the selected
cleanup source (original or crop); `original-enhancement-failed` remains a
compatibility diagnostic, not proof the cleanup selection is the original.
Pixel-change scores are unavailable when candidate dimensions differ from
control; they are not image-quality or likeness-confidence scores.
Decode/unsupported cases retain bytes, report errors and exit nonzero.
Repeat apply verifies and reuses the same run without rewriting; changed inputs,
recipe, inventory, selection or edited artifacts require a new run directory.
Completed reports publish atomically; a failed run leaves gallery bytes intact.
Keep run copies until accepted recovery is arranged: they are not independent
backups or the final immutable raw archive. Historical uncropped-source recovery
is deferred. See the [intake plan](../plans/2026-10-23-image-intake-preparation.md)
for publication/no-op/fallback gates and [layout L12](../plans/2026-10-22-gallery-review-layout.md)
for real gallery acceptance and remaining layout work.

### Legacy incremental ingest (paused, not the prepared clean-start flow)

1. General incoming photos go into `Various\gallery`; known-person sets for
   selected recovery or trusted SIMPLE rebase go directly into `Various\<Name>`
   or into `Various\<Name>\gallery`. Known Artist inputs belong to that artist's gallery,
   not the general pool. Do not infer Artist provenance from an unknown copy.
2. `bin\library-preview.cmd` previews the installed incremental steps below;
   it is not a simulation of the new prepared-source flow.
3. A likeness-enabled `bin\library.cmd` currently refuses before housekeeping
   because the policy is draft. Do not approve policy merely to bypass that
   guard. After the separate acceptance/cutover gates, the run log would be
   `<work>\_reports\runs\library_sync_<time>.log`.

For today's preparation/likeness experiment, use the
[prepared sandbox sequence](likeness.md#clean-sandbox-rebuild-versus-category-reclassification)
instead. It preserves explicit Artist boundaries and retained photo lineage.

The preview runs each step independently against the current folders; it does not simulate the earlier steps' proposed moves. A file may therefore appear in more than one step's preview even though the real run moves it in sequence. Treat preview counts as current-state counts and use the completed run log for final results.

Then look at where everything landed: `bin\people-gallery.cmd --apply` maintains
folder-prefixed original names and standard derivatives, then builds both
`<work>\_reports\library\people_gallery.html` and
`people_gallery_review.html` with the shared thumbnail cache beside them. The overview and filtered review use the same
identity sort modes and first-nine order, plus shared Chest-up and Head
thumbnail files. Prime-start suitability remains a photo-quality score,
not identity confidence. Use the gallery's current relationship/category
ordering and explicit sort controls; no folder order is identity evidence. Click a thumbnail to open its source, or
the person name to open the complete review gallery filtered to that person.
The separate history link opens the person's `z_` file. Angel cards show their paired Sister,
current canonical hair color and three eligible Prospect alternatives ranked by pairing fit. The full all-candidate
rankings for every paired Angel are in `<work>\_reports\comparisons\pairings\angel-prospect-candidates.md`.
Chosen Angels and Sisters that came through Prospect processing also show their recorded Prospect identity beside
the chosen-photo status.
For high-volume maintenance, run `bin\people-gallery-review.cmd` when only
the review page needs refreshing. That page includes every Gallery and
Review photo, core-similarity ordering, identity/protection state, filters and
content-cached lazy-loaded thumbnails. Search matches the folder, filename,
reason, hold tag and the closest identities displayed on each photo; the Person
dropdown still restricts results to that exact owner. Closest matches are
current similarity evidence, not identity or routing decisions. For Various
Review, the visible placement explanation and tags use a uniquely bound applied
rebase receipt, current catalogue, publication journal and native content; when
that evidence is missing, stale or ambiguous, the reason is shown as unavailable.
Saved placement scores can differ from recalculated current matches. `Face`
identifies an unmet trusted single-face quality requirement, not necessarily an
unusable image; `Low match` and `Rival` describe saved routing evidence.
Per-photo controls stage anchor,
protection, Review, Reject-to-Various, Review approval, recoverable retirement
or unwanted/unusable Junk; use the
downloaded manifest with `bin\likeness-actions.cmd validate FILE.json` or
`preview FILE.json` to check it against the current library. After reviewing
the preview, `bin\likeness-actions.cmd apply FILE.json --apply` makes a
verified backup before moving photos or updating the catalogue.
`bin\likeness-actions.cmd undo [BATCH_ID]` is preview-only;
`bin\likeness-actions.cmd undo [BATCH_ID] --apply` backs up and reverses the
newest active batch only if the recorded files and metadata are unchanged.
Manual `photo-junked` and `photo-retired` are distinct typed actions. Junk
retains the file at `_junk/<person-folder>/<source-bucket>` and stays out of
routine processing. Retirement retains it at
`_retired/photos/<person-folder>/<source-bucket>` for deliberate later return.
Both preserve photo ID, exact bytes and history, enforce protection/anchor/
chosen-workflow and stale/collision checks, and use backed-up action undo;
neither deletes a photo or retires its whole identity.
Artists and Various support retirement and Junk without cross-root reassignment. CLI manifests
may omit `personId` for unregistered folders but still require an unambiguous
filename-derived photo ID, source folder/bucket and exact SHA256. No identity
is invented. Artists must actually be included in a review report to expose
their action controls; loose Various Gallery intake is not currently a browser
action surface. Use a CLI staged manifest when its ID is supported, or the
early no-face quarantine above for loose incoming IDs that cannot be indexed.
Use the bounded [post-action refresh](#post-action-gallery-maintenance-no-matching)
afterward; do not run global ingest/matching merely to refresh pictures. Folders
outside the catalogue's supported roots are view-only.
The Angel card prints a preview command for the top candidate; browser pages cannot safely launch filesystem
promotion commands, so run it in a terminal and review it before adding `--apply`. The Prime-start photo score describes
photo suitability, not identity confidence. Prospect cards also show the closest face-embedding matches among
sisters and readiness evidence (usable faces, full-length framing, face size, review and unusable-photo counts).
Those similarity values are candidates to inspect, not verified identities; framing counts do not measure pose
variety. `<work>\_reports\library\crop_review.html` shows every cropped photo beside
its uncropped original, and `<work>\_reports\library\crosscheck.md` who looks like whom across the lines that are kept
apart; `bin\likeness.cmd names` and `index` list the people. A repeat can write
reports or propose further maintenance; a successful first pass is not proof
of no-op convergence. Preview and inspect the affected inventories first.
Ordinary library runs keep Junk out: they no longer call `junk --recheck`.
The later active-photo Junk test stays as a backstop for paths that did not
run early preparation. Explicit `bin\library.cmd --retry-junk` retries only
legacy flat per-category buckets (prospects to `Various`, artists back to their
recorded artist); nested preparation/manual-action Junk is not swept into that
retry. Use the owning disposition/action undo for a deliberate mistake recovery.
Junk means unwanted/unusable, not a queue for routine repair/resubmission.
Photo retirement is a separate recoverable `_retired/photos` state for images
you might bring back; neither operation requests permanent deletion.
`bin\library-check.cmd` is read only and says whether anything is waiting (exit 1 when it is).

### Report folders

The configured reports root (default `<work>\_reports`) is grouped by purpose.
The library routine keeps its current reports in `library`, dated run logs in
`runs`, Angel/Sister/Prospect likeness work in `comparisons\pairings`,
historical comparison material in `comparisons\history`, comparison sheets in
`comparisons\images`, Prime sheets in `comparisons\primes`, and move plans in
`analysis`. Routine commands overwrite their current reports; dated logs are
retained. Old reports have been moved into these folders without deleting them.

**Backups before a real run.** `bin\library.cmd` creates a dated snapshot before changing files; if backup
fails, the routine stops before processing. The snapshot is written under the
configured backup root (default `_backup\library-<timestamp>`) and contains the
work root except `_archive` and older backups, the configured ComfyUI inputs,
and `workflows\workspaces.json`. Its `manifest.json` lists each copied file
with size and SHA-256; every run verifies the copied file list, sizes and
hashes before proceeding. ComfyUI output renders are not included because the
library routine does not modify them. To make a snapshot on demand,
`bin\library-backup.cmd` previews by default; add `--apply` to create it, or `--verify <snapshot>` to recheck one.
Full-library snapshots omit only managed derivatives proven regenerable
byte-for-byte without retained-preparation dependencies.
`bin\library-backup.cmd --full --apply` retains generated browser files, but
still omits proven derivatives. Normal publication's scoped backup also omits
an exactly reproducible managed derivative when it can regenerate without
retained-preparation dependencies. It saves the source if needed for recovery
without treating that supporting copy as a file to overwrite on undo. Its
journal restores derivative bytes exactly; edited, unproven, or otherwise
unrecoverable derivatives remain copied. Other scoped backup paths retain their
existing behavior.
A failed copy is marked `INCOMPLETE.txt` and is not a usable snapshot.
On Windows, snapshot copy and verification use extended-length paths so
retained nested sandbox state can be backed up even when Windows long-path
support is disabled. This does not exclude old run evidence or weaken hash
verification; a failed snapshot remains incomplete and is never reused.
Standalone fixed-slot Angel/Sister recorded-name changes are narrower:
their action executor snapshots only the catalogue/history write set and
records the identity inventory hash, without copying unchanged images.
These transaction snapshots are verified by the same launcher but are not
eligible as full-library recovery baselines. Other actions retain full backup.
See [whole-person rename](likeness.md#whole-person-rename) for the boundary.

#### Bounded backup-format benchmark (explicit experiment)

`bin\library-backup.cmd --benchmark SNAPSHOT` previews a deterministic,
manifest-selected sample; it does **not** create a backup or change its format.
The source must be a completed snapshot. Only selected files are checked against
its recorded SHA-256; this command never scans or verifies the full snapshot.
Selection round-robins extension/path strata with stable hashed filename order.
The defaults are 24 files / 32 MiB, with hard caps of 64 files / 128 MiB.
This is representative sampling, not an exhaustive or random statistical sample.

```powershell
$snapshot = 'B:\Sovereign Territories Sandbox\Working\_backup\library-20261029-235003'
$out = 'C:\Soverign-Territories\soverign-territories\tmp\backup-benchmarks\s24-20261031-real24-final'
cmd /c bin\library-backup.cmd --benchmark "$snapshot" --out "$out" --dry-run
# Use a NEW output path for a new measurement; the saved example below is reusable by --check.
cmd /c bin\library-backup.cmd --benchmark "$snapshot" --out "$out" --apply
cmd /c bin\library-backup.cmd --benchmark "$snapshot" --out "$out" --check
```

Outputs must resolve strictly below the repository's git-ignored `tmp`.
Each format retains its payload and an independently hash-verified restored tree.
ZIP members force ZIP64 local headers; STORED and deflate level 1 are compared
against ordinary directory copies. Nanosecond file mtimes are recorded separately
in `receipt.json`, not entrusted to ZIP's coarse timestamps. Restore verifies exact
selected filenames, sizes, SHA-256 and recorded mtimes, not ACLs, empty directories
or directory timestamps. Library sources, snapshots and reviewer pages are read-only.
Reparse points/junctions/symlinks, unsafe members and snapshot/output overlap are refused.

`--check` verifies the persisted receipt, selected source hashes, every payload
and every retained restore, including exact file counts and bytes. Repeating an
unchanged invocation verifies/reuses the receipt without rewriting measurements.
Changed inputs/settings, modified/truncated archives and incomplete runs fail
closed: use a new ignored output path after investigation. Interrupted benchmark
folders have no complete receipt and are never resumed or silently overwritten;
they are **not** recovery snapshots. No existing snapshot is removed or replaced.

Oct 31 bounded measurement (Python 3.14.3): 24 of 72,991 manifest files,
13,697,208 of 41,998,676,177 bytes. Twelve selected JPEG/PNG files total
3,242,746 bytes; the other twelve are metadata/pages and one MP4.
The useful persisted receipt is the example `$out\receipt.json` above.

| Payload | Build s | Full hash verify s | Restore + full hash/mtime check s | Payload bytes | Payload files |
| --- | ---: | ---: | ---: | ---: | ---: |
| DIRECTORY | 0.1085 | 0.1047 | 0.2166 | 13,697,208 | 24 |
| ZIP64 STORED | 0.0952 | 0.0201 | 0.2788 | 13,703,134 | 1 |
| ZIP64 deflate 1 | 0.3266 | 0.0690 | 0.2823 | 12,596,858 | 1 |

Every restored format contains all 24 files / 13,697,208 bytes with exact hashes
and recorded mtimes. Deflate saves 8.03% on this **mixed** sample, but the twelve
image members alone expand to 3,411,290 compressed payload bytes (before ZIP
headers), so this is not evidence that compressing image backups saves space.
ZIP64 STORED adds 5,926 bytes but reduces payload file count from 24 to 1.
Logical payload bytes exclude allocation size, restored copies and receipt overhead.
Single passes run in fixed DIRECTORY/STORED/deflate order with warm OS caches;
no cache eviction, fsync, cold-drive or same-volume B: throughput is measured.
Builds read B: and write repository tmp on C:. An independent final `--check`
passed. The >4-GiB ZIP64 boundary and full-library interruption recovery are
not exercised by this bounded experiment.

**Recommendation:** retain DIRECTORY as the backup default. Archive file-count
reduction is promising, not approval to adopt archives, change retention or prune.
Broader workload/cold-drive measurements and dependency-aware recovery/retention
approval remain [S24 work](../plans/2026-10-28-storage-operations-and-retention.md).

### Post-action gallery maintenance (no matching)

`bin\people-gallery.cmd` now previews housekeeping by default; it no longer
silently means report-only. `--dry-run` previews explicitly, `--check` is
read-only (exit 1 for pending upkeep or unresolved diagnostics), and `--apply`
creates a verified full snapshot before changing originals or derivatives.
Apply then refreshes both viewers. `--no-reports` limits apply to local files.
Use `bin\people-gallery-review.cmd` for a report-only review refresh.

For an isolated library, supply its root and cache explicitly. A sandbox
Working cache and report output must stay inside Working:

```powershell
$root = "B:\Sovereign Territories Sandbox\Working"
$scenario = "$root\_sandbox-state\unified-rebase-20261022-01"
cmd /c bin\people-gallery.cmd --root "$root" --cache "$scenario\likeness-cache.json" --policy "$scenario\policy.json" --dry-run
cmd /c bin\people-gallery.cmd --root "$root" --cache "$scenario\likeness-cache.json" --policy "$scenario\policy.json" --apply
cmd /c bin\people-gallery.cmd --root "$root" --cache "$scenario\likeness-cache.json" --policy "$scenario\policy.json" --check
```

Use the saved scenario's existing cache and policy, not a new empty cache or
the repository policy. These are command examples, not production permission.
While an action undo is pending, safely preview the bounded alternative:

```powershell
cmd /c bin\people-gallery.cmd --root "$root" --cache "$scenario\likeness-cache.json" --policy "$scenario\policy.json" --preserve-action-undo --dry-run
```

Only after separate approval, replacing `--dry-run` with `--apply` maintains
unaffected folders while leaving every active action's identity inventory
entirely untouched: no original renames, new derivatives, pruning or manifest
writes inside those identities. It does **not** settle any batch. Missing
derivatives in held identities remain visible placeholders until the user
undoes or explicitly finalizes the action. Exit 1 reports these explicit
holds; it does not mean unaffected maintenance failed. Do not bypass the
inventory guard by excluding generated files or rewriting stored hashes.

The command does not invoke reconciliation, matching, retirement, promotion
or workflow-input synchronization. Fixed cast slots retain their folder
names; original prefixes follow those folders, not recorded personal names.
Image bytes and stable filename IDs are retained. Both Gallery and Review
are maintained, including artist people and Review-only identities.
Review derivatives have `review_` directory prefixes to avoid collisions.
When several originals propose the same normalized name, all colliding
originals retain their current names and receive derivatives under those
unchanged names. No file is overwritten or silently skipped. Preview names
every held collision; apply/check return 1 until the naming conflict is
resolved deliberately. This includes non-ID names such as `*_base.jpg`.
The maintained outputs are 944x1104 PNGs: padded full photo, head and chest
(a review photo: the padded full photo only, see [The library](#the-library)).
Face boxes come from the supplied content-keyed cache, which housekeeping
does not write. Missing cached faces, insufficient head crops, unreadable
photos and screenshot UI conflicts are explicit diagnostics, not silent
fallback crops. Inspect/cache missing faces separately before rerunning.
Chest framing still needs visual acceptance. The user identifies 944x1104
derivatives as the intended ComfyUI inputs; chest selection/repoint/sync support
must be verified in upkeep U7 before it is offered as a supported choice.

**Action recovery gate.** Applied action batches keep their existing undo
inventory guards. If housekeeping would change files, active batches block
apply. Undo them first, or deliberately add `--settle-actions` to close
their action-undo windows after a verified full pre-maintenance snapshot.
The default gate and explicit settlement conservatively cover all active
batches, not just identities whose files appear to need normalization.
Use `--preserve-action-undo` for independent upkeep without closing any
undo window. The two flags are mutually exclusive.
This is an explicit finalization, not transparent undo through renaming:
the root's `.gallery-maintenance-settlements.json` records each closed batch
and its snapshot. Action undo refuses those batches with the recovery path;
it never rewrites hashes to pretend the inventory was unchanged.
To recover, use the exact pre-maintenance snapshot printed at settlement
(not the action's earlier scoped backup). The following first previews, then
materializes into a **new, nonexisting** recovery directory. It leaves the
normalized library untouched and reconstructs omitted derivatives exactly:

```powershell
$snapshot = "SNAPSHOT-PRINTED-BY-MAINTENANCE"
$recovery = "C:\LibraryRecovery\before-maintenance"
cmd /c bin\library-backup.cmd --restore "$snapshot" --destination "$recovery"
cmd /c bin\library-backup.cmd --restore "$snapshot" --destination "$recovery" --apply
cmd /c bin\likeness-actions.cmd undo BATCH_ID --root "$recovery\work-root"
```

Review that undo preview before adding `--apply` against the recovery
`work-root`. Sandbox snapshots already contain `.likeness-library.json`.
For a configured production snapshot whose catalogue was external, first copy
the preserved `likeness-catalogue\likeness-library.json` into the recovery
`work-root\.likeness-library.json`; never substitute today's catalogue.
Do not overlay selected files onto the live tree or delete only the
settlement marker. Publishing a recovered tree back to the live root is a
separate deliberate whole-tree replacement, not something this command does.
No automatic restore, live replacement or settlement is implicit.

Viewers resize only verified maintained derivatives. Their shared thumbnail
keys include the rendering recipe and derivative content; source hash,
face-box and output-hash mismatches invalidate them. Missing/stale/edited
derivatives display diagnostic placeholders, never independently recropped
originals. The review data includes exact derivative source URLs and hashes.
An existing derivative is adopted only when rerendering produces identical
PNG bytes; unknown or hand-edited assets are preserved with a diagnostic.
Only manifest-owned, unchanged orphan outputs are archived. Configured
workflow-selected names are retained, and no workflow choices are rewritten.

**Exact derivative omissions.** Full snapshots omit only exact manifest-owned
padded/head/chest filenames whose source hash, output hash, supported recipe
and both normal and preparation-free in-memory rerenders agree byte-for-byte.
Provenance, original sources, preparation-dependent outputs and all unknown,
modified or unreproducible files remain copied.
No suffix-based `_944x1104` exclusion is used. Snapshot manifests record every
omission's original path, recipe, face box, source/output hashes, size and times.
Backup verification independently rerenders from the **copied snapshot**
original and refuses missing sources, unsupported recipes or changed bytes.
Restore verifies the copied snapshot again before regenerating into staging
and publishing a complete recovery tree. A changed renderer/Pillow version
that cannot reproduce exact PNG bytes fails safely, never silently substitutes
a different picture. Scoped transaction backups retain their existing behavior.

### Generated browser reports and backups

Routine backups can omit generated views only when their supported ownership
manifest lists the exact current file hash and expected managed pathname:

| Report | Ownership manifest | Generated payloads |
| --- | --- | --- |
| People | `_reports/library/people-gallery-manifest.json` | Supported overview/Review/rankings files and content-keyed thumbnails in `people_gallery_review_files` |
| Artists | `_reports/artists/gallery-manifest.json` | Separate overview/Review HTML and hash-named `thumbnails` JPEGs |

The renderer records only bytes it actually reproduced. Unknown, edited,
unmanifested or unexpected paths remain in backups. Old gallery reports do
not become disposable merely because they are under `_reports`. There is no
blanket report-tree exclusion: retained preparation originals/comparisons,
face caches, Gallery/Review originals and placement, catalogue/history and
ownership manifests remain recovery data. FULL and scoped transaction snapshots
retain generated browser payloads too.

After restoring a lean snapshot, regenerate omitted browser reports explicitly;
this is distinct from verified standard-derivative regeneration during restore.
Use `bin\artists-gallery.cmd --root "<restored-library>" --cache "<restored-cache>"`
to preview, then `--apply`/`--check`. For People, use the
[supported report/upkeep commands](likeness.md#quick-start) and preserve any
active action undo. Generating a report does not apply matching or intake.
Report generation prints managed thumbnail count/bytes. People overview/Review
share their cache; Artists use one 240x300 JPEG per distinct source, shared
between their two pages. No second full-resolution photo library is created.

The small shared banner at `_reports/_assets/gallery-banner.jpg` is not a
manifest-owned disposable thumbnail and remains in backups, including custom
replacements. See the [shared theme guide](likeness.md#shared-gallery-theme-and-banner)
for its source and replacement instructions.

**The short way: `bin\library.cmd`** runs, in order:

While the shared likeness policy is draft, a likeness-enabled real run refuses
before backup, renaming, cropping or other housekeeping. Preview and check
remain available. Do not approve production merely to bypass this gate:
sandbox acceptance and the separate clean-full production rebuild are still
required. Threshold changes belong in the versioned policy, not `--min`.

| Step | What | Where the originals of a change are kept |
| --- | --- | --- |
| 0 `likeness seed` | every `Various\<Name>\gallery` (and `review`) folder joins the person called `<Name>`: an existing person of that name, else an identity its faces match by the merge rule, else a new Prospect (5+ photos) or Potential; an ambiguous name is held; photos rejected for that person stay. **Caution:** face-only matching can conflate look-alikes; see the [named-intake warning](likeness.md#sort-and-route-photos) before applying. | `z_<name>.txt` history; `likeness undo` |
| 1 `originals` | names every original after its folder, makes the scaled copy and headshot | old scaled copies: `_archive\<folder>\gallery_944x1104_org`; old headshots: `_archive\<folder>\headshot_944x1104_org` |
| 2 `duplicates` | the same picture twice (any folder, any name) | the extra copy: `_archive\<folder>\gallery_duplicates` |
| 3 `likeness crop` | legacy face-guided app-bar/other-subject/background crop for unprepared photos; verified prepared natives skip it; it cannot guarantee limbs are kept | the uncropped photo: `_archive\<folder>\gallery_uncropped` (`likeness crop --undo` puts the last batch back) |
| 3 `likeness junk` | a photo that cannot feed a Prime (no usable face, a second person that cannot be cut away, bars over her head) goes to `_junk`. A prospect's or hero's photo that only needs clean-up goes to her `review` folder instead | `_junk\<side>`, her `review` |
| Retired: legacy reconciliation (`likeness reconcile`) | removed Dec 7, 2026 with the experimental likeness tools; see [Retired experimental likeness tools](likeness.md#retired-experimental-likeness-tools-dec-7-2026) | existing `_reports\runs\reconcile_*.json` receipts and snapshots remain as history |
| 3 `likeness-artists crop`, `junk` | the same legacy crop and later Junk backstop, separately scoped to Artists; upstream preparation cutover remains pending | artist-local crop/move logs and retained uncropped originals |
| 5 `likeness-artists group --singles` | the artists' own galleries are emptied the same way, never across artists: into one of that artist's people, or a folder of their own. Only photos with no usable face, a second person or the app's bars stay | `likeness-artists undo` |
| 6 `likeness retire-empty` | prospect folders with no original photos in either `gallery` or `review` are moved intact to `_retired`; folders with review photos and the `Various` pool are left alone | `_retired` |
| 7 `duplicates`, `originals` again | the moves create new names; `originals --check` must say IN SYNC | |
| 8 `sync-inputs`, 9 `crosscheck`, `index` | workflow inputs; the look-alike report; the people index | |

Legacy seed evaluates its match threshold and rival margin using unrounded
scores; the console displays rounded scores. This does not resolve its
face-only matching limitation.

**Prime partial-body frame flow retired (Oct 19).** See [Retired frame images](#retired-prime-partial-body-frames) for what changed and where the preserved files went. Maintained `944x1104\gallery\chest` viewer crops are separate from that retired flow; their visual acceptance remains open.

The former `review`/`sort`/`singles`/`rematch` decision chain is no longer run
automatically. Reconciliation now also proposes reciprocal whole-identity
merges, qualified red-outlier splits and ID-preserving category transitions;
see [established-identity maintenance](likeness.md#established-identity-maintenance)
for policy controls, recovery and the bounded read-only final-core check.
Those paths have synthetic apply/undo tests, not completed real-batch
acceptance or demonstrated global convergence. A journal
undo requires its recorded photos and catalogue to remain unchanged; after
subsequent renaming or user decisions, use the verified snapshot/reviewed
recovery path rather than forcing stale destinations.

**The rules the routine keeps.** An artist's photos never cross to another artist, even when two people look alike (that is only reported). Prospects and artists never mix (also only reported). Cast Gallery protection and incoming Review admission are separate; similarity never grants automatic cast Gallery membership. The `_origins.json` file in the work folder records which artist every photo came from (by its id, which survives a rename and a crop).

The routine now invokes general and artist likeness through separate entry
points. Source cleanup/Junk/grouping runs artist-only where appropriate;
general reconciliation cannot see artist sources or destinations. Shared
originals, duplicates, viewers and selected-input sync remain all-library
housekeeping, not a second engine. The artist index is `artists_index.csv`/`.md`,
separate from the general `people_index`; checks include an artist-only
usable-face scan. State, legacy undo and deliberate cross-boundary transfer
limits are defined once in the
[likeness entry-point contract](likeness.md#general-and-artist-entry-points).

**Legacy reprocessing commands.** `likeness pullback NAME ...` (or `--small 2`,
or `--all`) previews returning eligible Prospect photos to Various; selected
photos and other active protection/exclusion/retained-set guards still apply.
Do not use legacy `sort` threshold overrides as a policy-calibration shortcut.
The Artist-only backup grouping entry point is
`bin\likeness-artists.cmd artists --from <backup>\Artists`; preview and confirm
its domain/recovery conditions before any apply. None is a substitute for the
prepared sandbox clean-start run.

**What `duplicates` does** (`bin\duplicates.cmd`, also step 2): the same picture can sit in two folders or twice in one under different ids (a download saved twice, a photo moved between prospects). It finds identical bytes in every `gallery` and `review` folder and keeps one copy.
The kept copy is a chosen photo first, then a gallery photo over a review photo, then Angels, Sisters, Prospects,
Artists, Various, then a name that already carries its folder's prefix. The others move to
`_archive\<their folder>\gallery_duplicates` (`originals` then prunes their scaled copies). A standalone
duplicate check only lists files with the same id but different bytes (a resaved copy); it does not move them.
During `library.cmd` ingest, when multiple incoming photos in `Various\gallery` share an ID but have different bytes, the file with the
uniquely newest last-modified timestamp stays in the gallery; the older incoming copies move to `Various\duplicates` with their names
preserved. That folder is outside the gallery/review buckets, so those photos wait for you to compare and sort manually rather than entering
likeness processing. If the newest timestamps tie, none of that ID's files are moved or used to replace an existing copy; the conflict is
reported for you to resolve. Once the incoming set has one unambiguous file, older matching gallery, review or `_junk` copies are moved to
`_archive\<their folder>\gallery_replaced`, and the incoming copy stays in the pool to be classified again. Byte-identical copies remain
ordinary duplicates. A changed file with a different ID cannot be recognized as a replacement automatically.

For a separate original-source tree, use
`bin\duplicates.cmd tree --root "SOURCE" --destination "DUPLICATES" --output "C:\Sovereign-Territories\tmp\PREVIEW"`.

Before a trusted named-intake run, check the staged intake with
`bin\intake-preflight.cmd --source "INTAKE"` (repeat `--source`; add
`--json` with a path under repository `tmp` for evidence). It is read-only and
takes seconds. It stops on identical bytes or the same photo ID under different
people, because the rebase stops on those rather than choose an owner. It also
stops on files that cannot be opened. It warns about photos the preparation
recipe refuses (over 20 megapixels, transparent, animated or unprofiled CMYK);
the rebase holds those in place instead of stopping. Set stops and warnings
aside before the run.

The duplicates-tree preview above does not use or change the library's keeper rules and
never moves photos. It writes HTML, CSV and JSON evidence under the ignored
repository `tmp` directory; use a new output directory to avoid overwriting an
earlier preview. Re-run the same command with `--check` to compare the source
inventory, duplicate-candidate hashes and destination collisions with the
saved evidence without writing it.

The preview prefers recognizable original-style names, including leading-dot
Facebook names, then the uniquely newest
modification time; ties and non-photo files are held. Name classification is
heuristic. Identical SHA-256 files and same-ID files with different bytes are
distinguished; the latter can be different versions or unrelated collisions,
not proof that either can be discarded. Unsupported filename IDs can still
match by exact bytes. Offline or linked files/directories and read errors are
reported as incomplete evidence. Review proposed moves and holds before
separately authorizing cleanup; proposed same-ID, different-byte versions
remain distinct files in the destination.

On Windows, after review and authorization, use the same arguments with
`--apply-sha256 HASH --run-id ID`, where HASH is the SHA-256 of the reviewed
`duplicates-preview.json`. The source and destination must be on the same
volume. Apply rechecks the full preview, moves only proposed files without
overwriting, preserves their relative paths, and records the reviewed preview
and an append-only move journal in `DUPLICATES\_duplicate-receipts\ID`.
It stops on an error; an interrupted run requires receipt inspection rather
than a blind retry. Use `--verify-run ID` instead of `--apply-sha256` and
`--run-id` for a read-only check of moved bytes, source absence and retained
keepers. Holds are not moved.

### Deliberate photo maintenance

1. Keep incoming general and named-person sources in Various until their
   supported intake/assignment step. Keep Artist inputs in their own domain.
2. Use staged Review/Reject/retirement/Junk actions instead of deleting an
   unwanted photo or manually moving a retained set.
3. Preview `bin\people-gallery.cmd --dry-run` for maintained names/derivatives
   and report refresh. Respect its action-undo/backup gates. Direct
   `bin\originals.cmd` is the legacy Gallery-only renderer, not the prepared
   maintenance contract.
4. For a separately approved configured-library workflow choice:
   `bin\inputs.cmd set Angelica --photo angelica_image_<id>_944x1104.png`, then
   `bin\inputs.cmd reset --hero Angelica`. Do not run this against sandbox inputs.

Not every photo has a headshot, by design: a headshot needs a face big enough to enlarge to 944x1104 without mush (a crop of at least 30% of the output height) and not hidden under a phone's app bars.

## What `originals` does

| Step | What |
| --- | --- |
| Rename | Each original prefix follows its current folder; stable IDs are retained. Use supported moves rather than manually shuffling retained/catalogued photos. A collision is held with a warning. |
| Move | Scaled copies still in the former `gallery_944x1104`, `headshot_944x1104`, `chest_944x1104` (and `review_*`) folders and the Nov-2 `944x1104\full`, `head`, `chest` folders are renamed into `944x1104\gallery\full`, `head`, `chest` (`944x1104\review\...` for review copies) with the derivative manifest keys; conflicts stay put with their keys and are reported. |
| Scale | Each original is fitted inside 944x1104 (the shape is kept, EXIF rotation applied), centred on light grey (`originals.STUDIO_GREY`, 190,190,190; cream until Oct 26), saved as `944x1104\gallery\full\<name>_944x1104.png`. A phone screenshot of Facebook (tall, with the app's light navigation bar along the bottom) is first cut down to the picture itself, without the bars, caption and icons (`tools/art/screens.py`), unless her head reaches into them. A copy already newer than its original is skipped (`--force` redoes all). |
| Headshots | Each original with a clear face also gets `944x1104\gallery\head\<name>_head_944x1104.png` (see Headshots). `--no-headshots` skips this step. |
| Prune | A scaled copy that no original in that folder makes any more is **moved to `_archive\<the folder's path>\gallery_944x1104_org`**, never deleted (a headshot goes to the matching `headshot_944x1104_org`), so the person folders stay free of old copies. `originals --archive-old --apply` moves the `_org` folders that were left in the library (with a manifest; `--undo-archive` reverses it). Other files in the scaled folder are left alone. |
| Re-point | With the work done, a chosen photo (`photos` in `workspaces.json`) that was renamed is found again by its id: `workspaces.json`, the generated workflows that load it (repo and workspaces; a changed workspace file is backed up first) and the workspace input folders are updated. The same step is available alone as `bin\inputs.cmd photos` (preview with `--dry-run`). |

### Retired: Prime partial-body frames

The Prime frame experiment was retired on Oct 19. `originals` does not generate
`frame_944x1104` images, and no Prime frame input flow is configured. The
previous library images and ComfyUI input copies were preserved in
`B:\Sovereign Territories\_archive\frame-retirement-20261019`; generated repo
workflows are under `workflows/_archive/frame-retirement-20261019`, while
installed workflow copies are in `workflows/.sync/backup/frame-retirement-20261019`.
Do not restore these as part of the standard library run. Partial-body photos
use the normal scaled photo as the Prime input. Maintained chest derivatives
now exist for viewers; visual acceptance and supported workflow selection
remain open. They are not the retired frames; see [prime-flows.md](prime-flows.md).

### Headshots

A headshot is the face of an original, found with the likeness tool's face detector (the same cache, so a photo is only looked at once), cropped to about 2.5 face heights around it in the standard 944x1104 shape and scaled up; it is never letterboxed. A photo with no face, a face under 60 px, or a crop too small to scale up without turning to mush gets none (the run reports how many were skipped). The whole library is about 0.9 GB.

To try one as a Prime input: `bin\inputs.cmd set Seraphine --photo seraphine_image_<id>_head_944x1104.png`, then `bin\inputs.cmd reset --hero Seraphine`. `inputs photos` leaves a chosen headshot alone; it never swaps it back for the full photo.

### How names are decided

The first rule that fits wins; `<n>` is the folder's name in lower case with underscores.

| The file is called | It becomes | Why |
| --- | --- | --- |
| `azaline_image_123.jpg`, `eva_emily_image_123.jpg`, `various_image_123.jpg`, `facebook_<time>_123.jpg` | `<n>_image_123.jpg` | the id (a Facebook id) is kept, the prefix is swapped |
| `Screenshot_<date>_<time>_Facebook.jpg`, `drakneta_screenshot_<date>_<time>.jpg` (any older spelling) | `<n>_shot_<yyyymmddhhmmss>.jpg` | the date and time are the id, written together with no `_`; the app name is dropped |
| `Draknara Base.jpg`, `Draknara Face left.jpg`, `Draknara Pose 2.jpg` | `<n>_base.jpg`, `<n>_face_left.jpg`, `<n>_pose_2.jpg` | the descriptor is kept |
| `<n>_anything.jpg` | unchanged | already right |
| `azaline_photo_wings.jpg` (another folder's prefix, no id) | `<n>_photo_wings.jpg` | the other folder's prefix is swapped |
| `images (3).jpeg`, `download.jpg`, any Google or web name | `<n>_pic_<8 hex>.jpg` | an id made from the picture's bytes: unique, and the same wherever you move it |

Three forms, then: `<n>_image_<facebook id>`, `<n>_shot_<yyyymmddhhmmss>` and `<n>_pic_<8 hex>`. Rename a folder (Pierre to `Awesome Fantasy`) and the next run renames everything in it, including descriptive names that still carry the old prefix (read from the ids in the folder's other files); move files out and they take the new folder's prefix, move them back and they take the first folder's again.

Two files with the same picture ID require deliberate comparison. Use the
duplicate preview or staged recovery-aware actions; do not delete one merely
because its filename ID matches.

A chosen photo whose original is in another hero's folder, or is gone, is reported (`ELSEWHERE`, `MISSING`), never guessed. A hero whose photo is still a placeholder name is listed as `NO PHOTO`.

## Notes

- Use the [runtime requirements](#python-runtime-and-dependencies); Pillow
  supports WebP too. Pillow alone is not the complete processing dependency set.
- `rename_originals.py` is superseded by this; nothing calls it. The old `rename_inputs.py` map was removed on December 7, 2026.
- A scaled image becomes a workflow input only when you choose it (`inputs set`) or run `inputs photos`; `sync-inputs.cmd` and `inputs reset` also find images in the library.
- The old `scale_rename_prune_images.ps1` in the work folder now only forwards to `bin\originals.cmd`.
