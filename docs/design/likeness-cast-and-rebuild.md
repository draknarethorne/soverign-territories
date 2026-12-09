# Likeness: cast markers, photo names and the from-scratch rebuild

**Status:** design for discussion, Dec 8 2026. Decisions 1-4 below are the
user's; the slices are proposed and **not implemented**. The
[current state](likeness-processing.md) describes what runs today, the
[future state](likeness-processing-future-state.md) the overall direction,
and the [processing contract](../art/likeness-processing-contract.md#latest-precedence-and-ownership)
the selected rules. Production is separately gated.

## Goal: rebuild the library from scratch

Production (`B:\Sovereign Territories`) is kept **only as a reference**.
Earlier bugs and complexity corrupted it, and it will be discarded once a
complete from-scratch rebase works in a Universe. The rebuilt library
starts from the user's organized source folders. Most Wanted, Sisters and
Angels come first; more Prospects and Potentials will be added later.

The Universe run is the rehearsal. The real build either promotes a
finished Universe or, preferably, reruns the same from-scratch rebase at the
new location so that every path and record is current, provided the run
takes hours rather than days.

Consequences for this design:

- No migration of Production names, folders or `944x1104` layouts is
  planned. Each change only has to work for a fresh build and for daily
  intake into that build.
- Production stays readable for comparison until it is replaced.

### Target location (to confirm)

The user expects the rebuild under `B:\Sovereign Territories\Females`. The
[library layout plan](../plans/2026-11-02-library-layout.md#nov-21-multiple-studios-and-transition-proposal)
discusses Females, Males and Creatures subject roots, each with three tiers.
It shows `<library>\Females\<tier>\...` only as an **example**: the tier
names, the folder shape and where Angels and Sisters sit are not approved.
The plan also notes that Angel Primes include male characters.

Before the real build, confirm:

1. the root, for example `B:\Sovereign Territories\Females`;
2. the categories under it, which today are top-level children of the
   library root: `Angels`, `Sisters`, `Models`, `Prospects`, `Potentials`,
   `Various`;
3. where male Angels would go.

### Can the flow run outside a Universe?

Not yet, as it is used today. Evidence:

- The from-scratch options (`--fresh-source-release`,
  `--disposable-no-backup`, `--reconsider-holds` and Sandbox apply drafts)
  are allowed only when `--root` ends in
  `Sovereign Territories Sandbox\Working`
  ([is_sandbox_working_path](../../tools/art/likeness_library/sandbox.py)).
  The checks are in `normal_rebase.py` around lines 2721-2748 and
  5200-5218. A Universe passes because its Working folder has that name.
- The rest of the toolchain finds the library through `productionRoot`
  (`B:/Sovereign Territories`) in `workflows/workspaces.json`. That includes
  the ComfyUI photo and headshot libraries and `reconcile_photos`.
- The library code takes the root as a parameter and expects the
  categories directly beneath it, so a root such as
  `B:\Sovereign Territories\Females` fits structurally.

Two ways to get there. Choose once a full-size rehearsal has been timed.

| Option | What changes | Risk |
| --- | --- | --- |
| A. Rebuild in place (preferred) | Replace the folder-name check with an explicit "fresh build into a new, empty root" mode; point `productionRoot` at the new root after the build passes its checks | Needs its own guard so it can never run against a populated library |
| B. Promote a Universe | Copy or move a finished Universe `Working` into the new root, then repoint `productionRoot` | Receipts and reports record absolute roots; a relocation check is needed, and the evidence copy is about 8.5 GB per run |

Timing evidence so far, Harbor, LEAN, default settings:

| Run | Photos | Preview | Apply |
| --- | ---: | ---: | ---: |
| `mw-20261208-01` | 243 | 490 s | 381 s |

The Most Wanted plus Angels plus Sisters rehearsal gives the first
full-size time.

## Cast characters

### How it works today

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
- The older cast admission caution (`castAdmission`, cast
  `galleryAdmissionEnabled`, the close-pair exception) still runs on the
  current path. Its purpose and the questions for the cast rules are in the
  [legacy rules reference](likeness-legacy-rules.md).

### Decisions (Dec 8)

1. **The `x_<character>.txt` file is the trusted signal.** In a person-named
   source folder, it re-establishes that person as the character on a
   rebase. Daily intake uses the same rule.
2. **Duplicates stop the preview.** The preview stops before anything
   moves when:
   - two folders in one run carry the same `x_` character; or
   - an intake folder declares a character that is already cast.
   Nothing is scored or guessed. The assignment is recorded as an event in a
   manifest, with the `x_` and `z_` files as the triggers and fallback.
3. **The library folder stays named by character.** A source folder
   `Zara Lane` with `x_draknoxa.txt` becomes `Sisters\Draknoxa` containing
   `z_zara_lane.txt`. `workspaces.json`, ComfyUI lookups, `reconcile_photos`
   and identity code keep working unchanged.
4. **Photo names carry the person, not the character:**
   `<person>_image_<id>`, using the `z_` name. A photo that moves to a
   different person is renamed. Putting a person into, or out of, a cast
   slot renames nothing. Generated outputs are named by character.
   Workflow selections should resolve photos by id (see slice 4).

### Decisions (Dec 9)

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
   [legacy rules reference](likeness-legacy-rules.md) is input, not a rule.

### Proposed slices

Each slice is small and tested, and is verified on a fresh Universe before
the next one starts.

1. **Read markers and stop on problems (preview only).**
   - Read `x_*.txt` in each trusted named source folder.
   - Resolve the character against the art kits: `data/art/_kits/drakn*.json`
     are Sisters; `data/art/_kits/angel-primes/*.json` are Angels.
   - The preview stops on:
     - an unknown character;
     - more than one `x_` file in a folder;
     - the same character marked in two folders;
     - an intake marker for a character that is already cast.
   - The recap lists each character → person mapping.
2. **Place marked folders as cast.**
   - A marked folder publishes as `<Angels|Sisters>\<Character>`.
   - It contains `z_<person>.txt` and the `x_` marker.
   - Existing cast protections apply: higher admission bar, retained cast,
     rejection records.
   - The assignment is recorded on the catalogue person: character,
     marker hash and run id.
   - Daily intake into an existing cast folder needs no marker.
3. **Name photos after the person.**
   - Photos take their prefix from the folder's `z_` person name rather
     than the folder name (one rule in `originals.py`, around line 461),
     and the rebase uses the same rule when choosing destination names.
   - A non-cast folder keeps today's behavior, because its folder name
     already is the person's name.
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
  identities to Review.
- The rebase left 11 empty `Various\<Name>` source folders behind.
