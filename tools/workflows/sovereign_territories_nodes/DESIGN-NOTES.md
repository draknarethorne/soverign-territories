# Dynamic naming and identity: exploration notes

Status: exploration only, 2026-12-14. Nothing here is decided or scheduled.
Since December 21 the code is supported tooling in `tools\workflows`
(`filename_node` and `v2_workflows.py`; the old `convert.py`); this file
remains the design history.
These notes capture what the filename-naming POC taught us and how the pieces
_could_ fit together later. They do not change the likeness contract, the
workflow generator, base-set work or any workspace. Anything touching the
likeness process is a proposal for its owner (currently Harbor's lane), to be
raised through a collaboration note, not implemented from here.

Update, 2026-12-14 afternoon: early, still-running tests with the
`Sovereign Females` `zz_Workflows` copies (selected Prospects and one named
Angel) found dynamic naming very useful. The user intends to pursue it
officially, beyond this prototype, once other current work is sorted out. It
is not yet scheduled in any plan.

## Intended end state (2026-12-14, parked for later)

- The user's view: had this existed from the start, every workflow would use
  the dynamic loader and naming, giving one consistent way to identify and
  file images across all phases, with embedded metadata as the final state.
  Starting all generated workflows and outputs over is acceptable.
- A likely route is a parallel set of dynamic `ST` templates beside today's
  static ones, with the generator able to emit either the static or the
  dynamic version of each workflow. Dynamic workflows may still be generated
  per hero where prompts differ; the gain is consistent identity handling, not
  necessarily fewer files.
- Sequence it with the other open rewrites on the same branch (base sets,
  likeness naming and the generic-hero naming question) so the switch happens
  once, ideally as those rewrites close, rather than as a separate churn.
- Nothing about this route is decided; the details are to be worked out when
  the topic is picked back up.

## Naming the variant (open)

"Dynamic" suggests the edit itself changes; only the identity handling does.
The POC template is therefore now `ST2_Qwen_Edit_V2.json`: same stage number
as the static `ST2_Qwen_Edit`, with a version suffix rather than a behavior
word. Points to settle before it becomes official:

- **Keep the word out of outputs.** Output paths come from the loaded person
  (`{name}`), the workflow's own label and `{id}`, so the template's name never
  needs to appear in generated filenames.
- **Workflow files.** The `zz_Workflows` copies keep the generated names and
  are told apart only by folder. ComfyUI tabs show only the filename, so a
  suffix (for example `_V2`) may help when static and converted versions are
  open side by side.
- **Word choice.** Candidates are `V2`, `Named`, `Person` or `General`. `V2`
  ages badly if a V3 follows; `Named` or `Person` describe the change.
- **Official location.** Converted workflows stay in `zz_Workflows` until the
  generator can emit them. A parallel top-level folder per phase is one
  option after that.
- **Generic hero.** Decided December 14: the generic `female` and `male`
  heroes keep their names, and dynamic naming supplies the person at run
  time. Workflow V2 is now plan item BS8 in the
  [base sets plan](../../../docs/plans/_archive/completed/2026-12-10-art-base-sets.md).

## Why this matters

Today every hero gets static workflows: the generator writes the prompt, the
input photo and a literal `SaveImage` prefix into each file. Three things vary
per person in those files:

| Varies per person | Could become dynamic? |
| --- | --- |
| Output prefix (folder and filename) | Yes. The POC proves a node can build it at run time |
| Input photo | Yes. The user picks it in the loader, and its identity travels with it |
| Prompt text | Only where the prompt has no person-specific content |

So dynamic naming alone does not remove per-hero workflows; prompts that carry
unique identity, wardrobe or scene detail still need their own files. Its
clearest value is for groups without pre-generated workflows (Models,
Prospects, Potentials): one shared, person-neutral workflow per stage that
files its output under the right person. A later measurement should count how
many generated prompts differ only by the person's name, which would show how
many static workflows could be shared.

## What the POC showed

- A loader subclass can expose the selected filename, and a small node can turn
  it into a `SaveImage.filename_prefix`. Custom nodes load only at ComfyUI
  startup, so installing or updating them needs a restart.
- Parsing works for likeness source files (`<name>_image|shot|photo_<id>`) but
  produced `Unknown` for a generated image used as input, because generated
  names have no marker.
- Names can be a character (`drakness`), a first name, or a first and last
  name (`jacinta_alden`). With the ID at the end, nothing marks where a
  multi-word name stops in a generated filename.
- Static text typed into the custom template drifts. The saved
  `0a_Action_Bikini_Pool.json` test workflow still holds the template
  `POC/{name}/0_Test/0a_Action/Bikini/{name}_Qwen_Bikini_White_{id}`, so its
  outputs would be labeled White.
- Every ComfyUI output already embeds `prompt` and `workflow` metadata, which
  records the loader's input filename. Core `SaveImage` also writes each
  `extra_pnginfo` key as its own PNG text chunk, unless the server runs with
  `--disable-metadata`.

## Agreed direction so far

- Put the ID at the end of the filename, just before ComfyUI's counter.
- Prefer embedded metadata over filename parsing.
- Keep naming free of catalog or cast lookups; values travel with the image.

## Proposed identity record

A small JSON record stored as a PNG text chunk, for example `st_identity`:

```json
{
  "v": 1,
  "name": "jacinta-alden",
  "display": "Jacinta Alden",
  "kind": "person",
  "id": "20260922113957",
  "source": "jacinta_alden_shot_20260922113957_944x1104.png",
  "character": null
}
```

- `name` is a filename-safe label: lowercase, words joined by hyphens, so it is
  always one underscore-separated part of a filename.
- `display` is optional readable text; it never drives paths.
- `kind` is `person`, `character` or `unknown`. It is carried, never guessed.
- `id` is the original source-photo ID. Generated images keep their source's
  ID so lineage stays tied to the real photo; the ComfyUI counter separates
  variants.
- `character` is an optional assigned character name. Under the new likeness
  naming, a source file keeps the person's name even when assigned (for
  example `molly_duval` in the `Drakness` folder), so the folder is the only
  place the character appears. Once the image is copied into ComfyUI's input
  folder, that folder context is lost unless the record carries it. The
  naming rule is then: the character when present, otherwise the person.
- Unknown fields stay absent or `null`; readers ignore fields they do not know.

Where it would be written:

1. **Likeness preparation (proposal for the likeness owner).** When the
   process prepares a source image, it writes the record, so identity no
   longer depends on the source filename format. This is the step most likely
   to change as the new likeness naming settles, so the record would absorb
   those changes.
2. **ComfyUI outputs.** The naming node adds the record to `extra_pnginfo`,
   so `SaveImage` writes it into every output and later generations can read
   it back.

To verify before relying on step 2: that a mutation of `extra_pnginfo` by an
upstream node reaches `SaveImage` in the installed ComfyUI, including when the
naming node's result is cached. A small custom save node is the fallback.

## Proposed identity lookup order

Each step is a small, separate recognizer; the first confident match wins.

1. Manual override typed into the node.
2. `st_identity` in the input PNG.
3. The input filename found in the PNG's embedded `prompt`, parsed again,
   following a short chain of generations.
4. Source-photo filename: `<name>_image|shot|photo_<id>`.
5. Generated filename: first part is the name, last long digit run (10 or more
   digits) before the counter is the ID.
6. Fallback: `Unknown` and a filename-derived ID.

Adding a new filename format means adding one recognizer, not reworking the
rest.

## Removing static text from the template

The workflow itself can supply most of the remaining prefix parts:

| Placeholder | Source | Needs |
| --- | --- | --- |
| `{name}`, `{id}`, `{kind}` | Identity record or parser | Server only |
| `{engine}` | Model loader in the running graph (`Qwen`, `FireRed`) via the hidden `PROMPT` input | Server only |
| `{workflow}` | Saved workflow filename, e.g. `0a_Action_Bikini_Pool` | Frontend extension |
| `{workflow_dir}` | Saved workflow folder, e.g. `0_Test/0a_Action/Bikini` | Frontend extension |
| `{label}` | Workflow name minus leading stage and person parts, e.g. `Bikini_Pool` | Derived from `{workflow}` |

The server does not receive the saved workflow's filename. A custom node can
ship a small frontend script that copies the active workflow's path into a
hidden widget when a job is queued; which frontend API exposes that path
(frontend 1.52.7 here) still has to be verified. If that proves fragile, a
single short `label` field, filled by hand or by the generator, is the simple
fallback.

With those placeholders, one template could serve every test workflow:

```text
POC/{name}/{workflow_dir}/{name}_{engine}_{label}_{id}
-> POC/drakness/0_Test/0a_Action/Bikini/drakness_Qwen_Bikini_Pool_7517988569704014138_00001_.png
```

The generator's prefix today follows the same shape,
`<set>/<hero>/<phase path>/<subsection>/<Hero>_<Engine>_<Phase>_<Label>`, so
a dynamic version could reproduce current output locations.

## How the pieces could fit together

```text
likeness preparation --writes st_identity--> prepared source PNG
        |
        v
loader node --reads identity--> naming node <--engine, workflow path-- graph and frontend
        |                           |
        v                           v
     image                filename_prefix + st_identity --> SaveImage --> output PNG
                                                                              |
                                      output used as a new input <------------+
```

Workflow generation would then have two modes side by side:

- **Static per-hero workflows**, as today, for prompts with person-specific
  content. They could optionally switch to the dynamic nodes, with the
  generator writing only the template or label.
- **Shared, person-neutral workflows**, generated once per stage, for groups
  without pre-generated workflows. The person comes from the loaded image.

## Where to use it first (December 14 review)

- **Assigned characters need nothing new.** The generator already writes the
  character into the workflow name and output prefix (for example
  `Drakness_Qwen_...`), which is correct even when the source photo is named
  after the person.
- **The generic workspace is the real gap.** `Sovereign Females` (active, for
  prospect and potential preparation) has 1,876 generated workflows, and all
  of them save under the generic hero, for example
  `sovereign-females/female/1_Alpha/1_Prime/Female_FireRed_Alpha_1_Prime`,
  whoever's photo is loaded. Dynamic naming would file each result under the
  person and source ID instead.
- **Generated workflows need only `{name}` and `{id}`.** The generator already
  knows the set, stage path, engine and label, so it would write a template
  such as
  `sovereign-females/{name}/1_Alpha/1_Prime/{name}_FireRed_Alpha_1_Prime_{id}`.
  The `{engine}` and `{workflow}` placeholders matter only for hand-made test
  workflows.
- **Everywhere, later and optionally.** In assigned-hero workspaces a
  low-ripple variant keeps the generator's fixed name and adds only `{id}`,
  recording which source photo produced each output. Letting `{name}` be
  dynamic there would replace the character with the person's name until the
  identity record exists, so it waits for the likeness step.

### Relation to the base-set work

- Base sets change where recipes come from; each recipe still expands into
  the same per-hero workflow names. Phase 1 is proved by byte-identical
  prompts and workflows. Dynamic naming changes no prompts, so it does not
  affect recipes, `_base_sets` data or prompt parity.
- It would change generated workflow graphs (the loader type, a naming node
  and a linked prefix) for the sets that opt in. That would show up as
  intended differences in the workflow parity proof and touches
  `comfy_workflows.py` and the prefix layout code that Phase 1 is also
  changing.
- To avoid churn, the generator change should wait until Phase 1 parity is
  accepted, as part of Workflow V2 (BS8), as a set-level opt-in starting
  with `sovereign-females`. Trials before then use hand-made
  copies in a test install, not managed workflows, because the generator
  patches managed workflows in place.

## Possible next steps

None is authorized yet; each needs its own go-ahead.

1. **General-purpose library first.** Build a small set of person-neutral
   workflows that use the dynamic nodes, for the generic `Sovereign Females`
   stages (for example `1_Prime`), and run real Prospects, Models and
   Potentials through them. Keep them as unmanaged copies (for example a
   `zz_` folder or a test install) because the generator patches managed
   workflows in place. Filename parsing of likeness sources is enough for
   this step; it touches neither base-set nor likeness work.
2. Alongside step 1, extend this POC only as the library needs: generated-filename parsing,
   `st_identity` read and write, and `{engine}` or the workflow-path hook if
   the library uses them.
3. Raise the identity record with the likeness owner in a collaboration note,
   once the new likeness naming is ready.
4. After base-set Phase 1 parity, propose a set-level generator opt-in for
   generic sets to the workflow stream, so the library is generated rather
   than hand-kept.
5. Only then consider the `{id}`-only variant for assigned-hero workspaces.

## Beyond naming: selector nodes (parked until base sets finish)

Recorded 2026-12-14 for discussion after the base-set work is finalized.
Nothing here is scheduled.

Much of the generated workflow count comes from families that differ in one
prompt section. In `Sovereign Females`, for example, there are about 670
Outfits workflows per engine, and each Prime, Bare and Footwear folder holds
8 to 10 small pose or frame variants. A node with dropdowns could choose that
section at run time instead of the generator writing one file per choice.

| Pattern today | Possible node | Fit |
| --- | --- | --- |
| Pose and frame variants (`3QG`, `3QR`, `Crouch` ...) | Pose dropdown filling the prompt's pose section | Strong |
| Outfits, hundreds of files per category | Category, then garment, dropdowns | Largest file reduction |
| Background and lighting | One dropdown per section | Strong |
| `Size:` header patched into the latent | Size dropdown feeding the latent | Easy |
| Qwen and FireRed pairs | Different graphs and models | Weak; keep separate templates |
| Output naming | Selected pose or garment as a `{variant}` placeholder | Natural extension of this POC |

Other node ideas: an identity-aware loader that lists a person's prepared
photos from the identity record, and a review preset node for batch, seed and
size.

Ground rules if this is pursued:

- **Static generation stays.** Full static workflows keep working and remain
  available; dynamic workflows are an improvement beside them, not a
  replacement. Both should be runnable side by side so results can be
  compared.
- **Features are independent.** Static workflows can adopt dynamic naming
  without adopting selectors. Each capability (naming, identity metadata,
  selectors) is opted into separately, per template or set, as it proves
  itself.
- **Art data stays the source of truth.** The generator exports the
  choices (poses, garments, backgrounds, lighting) from the art data for the
  node to read; nothing is retyped in ComfyUI.
- **One prompt assembler.** Prompt order and deliberate repeated anchors
  matter, so the node must reuse the generator's assembly logic rather than
  reimplement it.
- **The resolved prompt stays visible.** The node shows the final prompt in a
  preview field, every output keeps it in PNG metadata, and a "freeze" option
  could write an ordinary static workflow from a chosen combination.
- **Curated, hand-tuned and person-specific prompts stay static.** Selectors
  are for families of near-identical variants only.

Relation to base sets: base-set recipes already separate shared structure
from small per-variant differences. Selectors would pick among those
differences when a job is queued instead of when files are generated, so
the design depends on the recipe and section structure base sets settle.
Discuss it after that work is finished, alongside the dynamic templates.

## December 21: Models trial and the runtime-path direction

Recorded from the user's Sovereign Test trial; nothing here is scheduled.

What the trial showed:

- The node is already useful with Models: a Sarazin Prime loading
  `Models/petra_cole/petra_cole_image_<id>_944x1104.png`, and a
  `zz_Workflows` edit loading `Angels/Angelica/angelica_vale_image_<id>...`,
  both parse to the person name and photo ID. The input's subfolder path is
  ignored by the parser.
- The installed copies (Drakness, Sovereign Females, Sovereign Test,
  Sovereign Males) lagged the source by the `pic_<hex>` fix until Dec 21.
  Re-copy `naming.py`, `__init__.py` and `web\` to all four after any source change
  (since Dec 21: `bin\comfy-nodes.cmd -w "WS" --apply` from `tools\workflows\sovereign_territories_nodes`).
- Gap: a later stage that loads a generated output (for example a 2_Bare
  reading `Sarazin_Qwen_Alpha_1_Prime_00001_.png [output]`) gets name
  `Sarazin` and a `file-<hash>` ID. The person and photo ID are lost
  because the static save name does not carry them; the identity record or
  PNG metadata would have to carry them forward.

Direction (the user's, long term):

- Static prefixes are a stop-gap. Most of the path is still fixed text in
  the template. Ideally the node builds each part at runtime from:
  - the character name for the path (for example `Drakness`);
  - the person name and ID from the input filename;
  - the workflow's own name for the stage and variant parts.
- For non-characters, the person name decides where inputs come from and
  where outputs go and what they are called. Sovereign Females could then be
  the general-purpose workspace, with no cards pre-created per character.
- That also needs runtime choices that make a character unique (colours,
  other traits and poses) to be fed into the prompt, filename and output
  path from custom nodes inside ComfyUI. See the selector nodes above.
- Order: first prove the static workflows for the named characters. The
  dynamic version is considered only after that.

Decisions for the next node update (Dec 21, user):

- The source pattern is `<Category>/<Character>/<person>_<marker>_<id>_944x1104.png`.
  The node already receives that whole input-relative path from the loader,
  so no picker change is needed. The parser keeps the folders as
  `{category}` and `{character}` alongside `{name}` and `{id}`.
- A Model has no character: its folder (the person, for example
  `petra_cole`) fills `{character}`. The rule is simply that `{character}`
  is the source folder name.
- For a generated input (a later stage reading an `[output]` file), the node
  first reads the original photo path from the PNG's embedded workflow data.
  If that is missing, it falls back to the output path and filename. The
  likeness process should also store this identity metadata; raise that with
  its owner (AT14) rather than implement it here.
- Keep traceability in the filename for now: person and ID in the filename;
  `{character}` as a folder, and in the filename only when chosen.
- Presets: replace the POC presets with a few patterns to experiment with,
  plus Custom. For example:
  - `sovereign-females/{character}/0_Edit/background/{name}_Qwen_Edit_Background_{id}`
  - `.../{character}_Qwen_Edit_Background_{name}_{id}`
- Sequence: finish the input subfolder change (BS0b approach B) first, then
  this node update. After that, generate a full side-by-side suite in a
  separate Sovereign Test folder for review.
- Workflow fields (user approved): the prefix node gains `group`, `stage`
  and `label` text fields. The generator fills them for each workflow; they
  stay visible and editable. Presets can then be shared across workflows,
  for example:
  - `{group}/{character}/{stage}/{name}_{label}_{id}`
  - `{group}/{character}/{stage}/{character}_{label}_{name}_{id}`
  - `{group}/{category}/{character}/{stage}/{name}_{label}_{id}`
  - `{group}/{character}/{name}/{stage}/{label}_{id}`

  Custom stays available. Keep the fallback name and ID fields unless
  testing shows they are unused.
- Template layout: take the node positions and sizes from the user's
  arranged `Sovereign Test` `zz_Workflows/0_Edit/background/Female_Qwen_Edit_Background.json`:
  - loader -652,-368 at 438x740;
  - SaveImage 347,-368 at 680x739;
  - prefix node -405,439 at 937x428;
  - the POC explanation note dropped.

  Apply this to `ST2_Qwen_Edit_V2.json`, and give the loader and SaveImage
  in `ST2_Qwen_Edit.json` the same sizes and positions. The user then fine-tunes
  in the workspace and the templates are pulled back.
- Future, not planned: Models might later be given a character name. That
  assignment would live in a separate JSON map, not in library folder names
  as it does for Sisters and Angels. For now `{character}` is the source
  folder.

Implemented Dec 21 (the user moved this node update ahead of approach B):

- Tokens `{character}`, `{category}`, `{group}`, `{stage}` and `{label}`;
  the four presets above plus Custom (the default). The December 14
  `Prime study` and `By source image` presets were removed after the three
  saved workflows that used them were switched to Custom with the same
  template text. An optional
  `character` field overrides the folder, so a named hero such as Sarazin
  keeps its own name while using a Model's photo.
- The loader traces a generated input back through the prompt ComfyUI
  saves in each PNG, which closes the `file-<hash>` gap above for outputs
  made in ComfyUI. Nothing new is written into images; the likeness
  metadata (AT14) is still the longer-term carrier.
- `convert.py` fills `group`, `stage`, `label` and `character` and applies
  the arranged positions. Both templates have the arranged loader and
  SaveImage layout (`make` keeps existing workflows' layout; only new
  workflows and template deploys pick it up).
- Side-by-side suite: Sovereign Test `zz_V2\sarazin` (2,130) and
  `zz_V2\Female` (2,016), converted from that workspace's deployed trees on
  Dec 21. Outputs land beside the static ones with person and ID in the
  name. The folder is 169 MB and workspace-only: do not `pull` Sovereign
  Test without `--match`, or it is mirrored into `workflows\_custom`.
- Installed in all four installs after the tests passed. Each install needs
  a restart, then a hand check in Sovereign Test.
- Seeing presets (user's choice, Dec 21): picking a preset copies its
  pattern into the editable template box (front-end script in `web\`), and
  a core **Preview as Text** node shows the resolved prefix after a run.
  Added to the V2 template and `convert.py`; the `zz_V2` suite made earlier
  that day does not have the preview node.

## Open questions

- Is the hyphenated `name` the right form for folders too, or should folders
  show `display`?
- How far back should a generation chain be followed when a record is missing?
- Should images whose metadata was stripped be re-tagged by a small tool, or
  left to filename parsing?
