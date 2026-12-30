# Likeness: cast markers, photo names and the from-scratch rebuild

**Archived Dec 17** (likeness L3 documentation retirement; was
`docs/design/likeness-cast-and-rebuild.md`). Its current rules now live in the
current state's [cast identities](../../../design/likeness-processing.md#cast-identities).
It had no open checkbox tasks. Slice 4 (workflow photos by id) is open topic
[LT3](../../2026-12-11-likeness-open-topics.md); the lifecycle and root
questions belong to the [future state](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction)
and L5. The Dec 8 timing row and `mw-20261208-01` follow-ups are historical.

**Status:** stale design draft, last reviewed Dec 8 2026. Do not use its
older rebuild path, root options or unverified implementation snapshot as
current instructions. Reconcile cast details against the
[future state](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction),
[current state](../../../design/likeness-processing.md) and
[processing contract](../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
before L3 implementation. The active plan tracks that reconciliation.

**L3 implementation update (Dec 16):** Universe import now carries top-level
`x_`/`z_` identity files; trusted rebase preview resolves `x_` markers against
the character kits and binds new identities to the marked cast folder. The
publication staging path hash-checks and transactionally moves the `x_`
marker, preserves source `z_` bytes/history, and records the cast category,
character, marker hash and run ID on the catalogue person. Focused fixture
tests cover marker conflicts, replay binding, byte preservation and
transactional marker consumption. Fresh-source release now uses the shared
red/orange/unscored bands; cast seed/core release overrides are retired.
Other cast-specific admission and correction paths are still being retired,
and no full cast rebase/apply has been run.

## New-library lifecycle

The current fresh Universe build, without a clone and using trusted named
folders, is intended to become the first official Production library from
the new process once accepted. The legacy/current Production library
(`B:\Sovereign Territories`) is not its source or a compatibility
requirement; the user intends it to be abandoned/discarded. No physical
change to that library is authorized here.

The official library's exact root and whether the accepted Universe remains
there or is transferred elsewhere remain open under L5. Future
existing-library rebases use a verified clone and a separate candidate;
processing leaves the source unchanged. After acceptance, the candidate may
replace the source, remain independent, or be discarded as a test. This is
future design, not an implemented workflow. The
[future-state design](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction)
owns these scenarios.

The older proposal for `B:\Sovereign Territories\Females` is not a current
root selection. Categories and where male Angels would go are also unresolved.

## Current command boundary (not a target limitation)

Current command guards still carry Sandbox-era concepts:

- The from-scratch options (`--fresh-source-release`,
  `--disposable-no-backup`, `--reconsider-holds` and Sandbox apply drafts)
  are guarded by `is_sandbox_working_path`
  ([sandbox.py](../../../../tools/art/likeness_library/sandbox.py)), which accepts
  both the legacy Sandbox Working root and flat Universe roots. The routine
  `normal_rebase` parser still describes `--root` as a Production-derived
  Working root.
- The snapshot builder currently accepts only `production` and legacy
  `working` source types, not an arbitrary named Universe root. A
  clone-to-candidate workflow is not implemented.

These are implementation facts to reconcile with the future-state target,
not reasons to restrict the new library to Sandbox/Working paths.

Timing evidence so far, Harbor, LEAN, default settings:

| Run | Photos | Preview | Apply |
| --- | ---: | ---: | ---: |
| `mw-20261208-01` | 243 | 490 s | 381 s |

This is a historical timing baseline, not a required rehearsal or a
production-promotion gate.

## Cast characters

### Historical implementation notes (verify before relying on them)

The following inventory was captured Dec 8 and may not describe the current
code:

| | Production | Organized sources |
| --- | --- | --- |
| Folder | Named by character: `Sisters\Draknoxa` | Named by person: `Zara Lane` |
| Person | `z_<person>.txt` | `z_<person>.txt` |
| Character | Implied by the folder name | `x_<character>.txt`, not read by any code |
| Photo names | `<folder>_image_<id>`, e.g. `draknoxa_image_<id>` | As downloaded, e.g. `facebook_<ts>_<id>.jpg` |

- Cast status comes only from the top-level `Angels` or `Sisters` folder,
  and that check is hardcoded in many modules.
- A Universe imports every named folder as `Various\<Name>`, so cast rules
  never apply there today.
- Several consumers assume the cast folder name is the character name:
  - `comfy_workflows.reconcile_photos` and `workspaces.json` `photos`, keyed
    by character;
  - `likeness_library/identity.py`, which reads the character from the
    folder;
  - `likeness.py` chosen-photo lookups and the render centroids.
- `workspaces.json` stores each character's chosen photo by file name.
  `reconcile_photos` already finds a renamed photo again by the id in its
  name (`photo_key`) and repoints the workflows.
- The Dec 8 inventory listed the older cast admission caution
  (`castAdmission`, cast `galleryAdmissionEnabled`, the close-pair
  exception). Do not assume it still runs; see the current-state inventory
  and the [legacy rules reference](../../../design/likeness-legacy-rules.md).

### Prior marker proposal (Dec 8; re-review before use)

This proposal was written for a fresh rebuild and predates the confirmed
distinction between forming new cast identities and rebasing a clone where
Sisters/Angels already exist. Do not carry its marker behavior into the clone
scenario without the separate rules recorded in the
[future-state design](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction).

1. **Fresh-build marker handling needs validation.** The `x_<character>.txt`
   file was proposed as the trusted signal to form a new cast identity from
   an organized person-named source folder. How that marker is handled when
   rebasing a clone that already contains Sisters/Angels identities is a
   separate, open contract; do not assume the fresh-build behavior applies.
2. **Duplicates stop the preview.** The preview stops before anything
   moves when:
   - two folders in one run carry the same `x_` character; or
   - an intake folder declares a character that is already cast.
   Nothing is scored or guessed. The assignment is recorded as an event in a
   manifest, with the `x_` and `z_` files as the triggers and fallback.
3. **The library folder stays named by character.** A source folder
   `Zara Lane` with `x_draknoxa.txt` becomes `Sisters\Draknoxa` containing
   `z_zara_lane.txt`. `workspaces.json`, ComfyUI lookups, `reconcile_photos`
   and identity code keep working unchanged. **Confirmed Dec 15 by the
   user** for L3; photos still keep the person's name (slice 3).
4. **Photo names carry the person, not the character:**
   `<person>_image_<id>`, using the `z_` name. A photo that moves to a
   different person is renamed. Putting a person into, or out of, a cast
   slot renames nothing. Generated outputs are named by character.
   Workflow selections should resolve photos by id (see slice 4).

### Decisions (Dec 9)

These are selected target directions, not completed implementation; the
fresh-build versus clone-rebase marker contract remains open.

5. **Trusted cast works like trusted Models.** A trusted Sisters or Angels
   folder uses the same bands, the A15/B2 rival rule and trusted photo
   protection as a trusted Model; the character slot is the only
   difference. The old cast admission caution (`castAdmission`, cast
   `galleryAdmissionEnabled`, the close-pair exception) does not apply to
   trusted intake.
6. **Untrusted gates are redesigned, not inherited.** Admission and gates
   for untrusted photos get a new, simpler rule built on the current rules
   during daily-intake work (L4). A legacy gate returns only when a run shows
   that something special is needed. The
   [legacy rules reference](../../../design/likeness-legacy-rules.md) is input, not a rule.

### Decisions (Dec 15)

7. **All cast-specific rules retire in L3 (user decision).** Remove
   `castAdmission` and its policy keys (including `approvedClosePairs` and
   cast seed/core release), `cast_route`, the pre-binding cast-slot check,
   the cast receiving lock and the Sisters/Angels
   `galleryAdmissionEnabled` gate. Cast uses exactly the Model rules on
   every path, including untrusted arrivals, until the L4 untrusted
   redesign. Keep identity-level slot protection: no automatic merge,
   split, rename or folder retirement of a cast folder.

### Proposed fresh-build slices (not clone-rebase instructions)

These proposals need reconciliation with the current future state and
contract before L3 implementation. They describe fresh-build work only;
clone-based rebase behavior for existing cast identities is not specified
here.

1. **Read markers and stop on problems (preview only).**
   - Read `x_*.txt` in each trusted named source folder.
   - Resolve the character against the art kits: `data/art/_kits/drakn*.json`
     are Sisters; `data/art/_kits/angel-primes/*.json` are Angels.
   - The preview stops on:
     - an unknown character;
     - more than one `x_` file in a folder;
     - the same character marked in two folders;
     - an intake marker for a character that is already cast.
   - **Decided Dec 15 by the user (clone or existing-cast rebase):** a
     marker for a character that the target library already holds stops
     the preview. An existing cast folder needs no marker and is processed
     as trusted cast. Changing who holds a slot happens only through the
     rebuilt promote/demote/swap features, never through a marker.
   - The recap lists each character → person mapping.
   - **Implemented Dec 16 (fixture-tested):** Universe import carries the
     top-level markers with named folders; preview validates the character
     kit and binds the marked identity to its character folder. Marker and kit
     hashes are part of the replay binding.
   - **Decided Dec 15 by the user:** markers are applied by the rebase,
     not the Universe import. The import keeps named folders as
     `Various\<Name>` but must carry each folder's `x_` and `z_` files with
     its images (today it copies images only, so a source `z_` whose name
     differs from the folder, such as Mia Wolfe's `z_mia.txt`, is lost).
     The rebase preview validates the markers and the apply publishes the
     folder as cast (slice 2), so one rule serves Universes and fresh
     Production builds.
2. **Place marked folders as cast.**
   - A marked folder publishes as `<Angels|Sisters>\<Character>`.
   - It contains `z_<person>.txt` and the `x_` marker.
   - **Partially implemented Dec 16:** fixture-tested publication staging
     writes the `x_` marker to the cast folder, carries the person's `z_`
     file unchanged (or creates one from the trusted person-folder name),
     and journals consumption of source markers. The catalogue records the
     category, character, marker hash and run ID; its name comes from the
     staged `z_` history, not the character folder.
   - **Still required:** trusted cast must use the same bands, A15/B2 rival
     handling and photo protection as trusted Models. Remove the retired
     cast-specific admission and correction paths while preserving
     rejection, identity-slot and transaction-integrity safeguards.
     Fixture staging is not a full apply or Universe acceptance.
   - Daily intake into an existing cast folder needs no marker.
3. **Name photos after the person.**
   - Photos take their prefix from the folder's `z_` person name rather
     than the folder name, and the rebase uses the same rule when choosing
     destination names.
   - A non-cast folder keeps today's behavior, because its folder name
     already is the person's name.
   - **Implemented Dec 15 (user decision):** `originals.person_prefix`
     reads the `z_` person and falls back to the folder name only when no
     `z_` file exists. `originals.library_prefixes` makes both the folder
     and person prefixes known, so a character-prefixed photo
     (`draknoxa_image_<id>`) is renamed to the person
     (`zara_lane_image_<id>`). The originals tool, Gallery maintenance,
     duplicate keeper and every rebase/intake destination-naming site use
     it. The `z_` file names the person and the `x_` file names the
     character; the folder name is an assumption only when `z_` is
     missing. Neither the Most Wanted intake nor its Universes carry
     `z_` files today, so current runs are unchanged.
   - **`z_` written at publication (Dec 15, user decision):** when an
     apply places photos in an identity folder that has no `z_` file,
     `normal_products.stage_missing_person_files` stages
     `gallery/z_<folder>.txt` (`name: <Folder>`) in the same journalled
     publication. The folder name is assumed to be the person only that
     once; afterwards the `z_` file is relied on.
   - **Names to honor (user direction, Dec 15; open for L3):** the `z_`
     file keeps the person's original name and their history, even if the
     folder is later renamed. The `x_` file says the person holds a
     character slot. The catalogue person record (`names.originalName`,
     `currentName`) and any manifest must agree with these files.
     Promotion into a character slot, folder renames and `person_rename`
     must keep the original `z_` name and append history rather than
     replace it. Reconcile these rules before the L3 marker and
     promotion slices.
4. **Select workflow photos by id (later, coordinated with Beacon).**
   - Store or resolve `workspaces.json` selections by photo id instead of
     file name.
   - This changes generation-side code that Beacon is working on, so it
     waits for an agreed slot.
   - Until then, `reconcile_photos` covers renames.

### Known gotchas

- **Haniya (resolved Dec 8):** the user corrected the source markers to
  `x_haniya.txt` in all three `B:\Most Wanted Backups` sets (Kylie Voss),
  matching `angel-primes/haniya.json`. Production's `Angels\Haniah`
  folder is reference only and is not migrated.
- **The organized sources reassign characters compared with Production.**
  This is intended (for example, Draknoxa is now Zara Lane), and with no
  migration planned it needs no special handling.
- **`z_` names with extra text:** one source `z_` file is not empty (Amelia
  Morgan, 96 bytes). The person name is taken from the file name, as today.

## Follow-ups seen in `mw-20261208-01`

- Katia Duvanti (3 photos) formed no identity. One of her photos was
  admitted to Lora Cross's **Gallery**, one went to Freya Hadley's Review
  and one to `Various\review`. Admitting a trusted-folder photo into another
  identity's Gallery needs a decision; the rival rule sends rivals of formed
  identities to Review. (Superseded Dec 11: unformed named folders no longer
  go through any matcher; their photos stay in place until they are carried
  forward as their own marked identity. See the
  [delivery plan](../../2026-12-02-likeness-delivery.md#parking-list).)
- The rebase left 11 empty `Various\<Name>` source folders behind.
