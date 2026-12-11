# Art workflow-source prototype

This is prototype code, not tooling. It models the trait-driven workflow
sources described in the [art base sets design](../../docs/design/art-base-sets.md):

- add a workflow once and it generates wherever it belongs;
- shared sources are selected by character traits (race, class, sex,
  element, body type);
- a source in a character folder belongs to that character unless it names
  other characters to share it with;
- poses use `"all"`;
- a trait mismatch warns and never removes a workflow.

The code reads `data/art`, `data/animation` and the production naming rule
read-only. It writes only under the scratch folder. It does not change data,
schemas, generators or ComfyUI workspaces.

It is kept because the same logic will drive the planned one-time upgrade of
`data/art` and `data/animation` and the generator changes that support the
new structure. That work is owned by the
[art base sets plan](../../docs/plans/2026-12-10-art-base-sets.md).

## Scratch location

[scratch.py](scratch.py) defines `ROOT`, the repository, and `SCRATCH`, the
output folder:

- `SCRATCH` defaults to `tmp\base_model`, which is ignored.
- To get a clean, independent run, set `ART_PROTOTYPE_SCRATCH` to another
  ignored folder under `tmp\`.

## Run

Run the full chain from the repository root. It takes about nine minutes:

```powershell
$env:ART_PROTOTYPE_SCRATCH = "$PWD\tmp\prototype-review"   # optional
python prototypes\art-workflow-sources\model.py
python prototypes\art-workflow-sources\items.py
python prototypes\art-workflow-sources\later_model.py
python prototypes\art-workflow-sources\pipeline_model.py
python prototypes\art-workflow-sources\pipeline_model.py --check
python prototypes\art-workflow-sources\naming_check.py
python prototypes\art-workflow-sources\drift_inventory.py
```

`pipeline_model.py` refuses to overwrite an existing `out_pipeline` folder.
Delete that folder, or choose a new scratch folder, before rebuilding it.
`--check` re-expands the written tree and verifies it without writing.
Every step exits 0 when its proofs hold.

| Script | Role |
| --- | --- |
| `model.py` | Factors phases 0 to 3 into one human base with sex sections, folder defaults and a pose catalog; proves parity (`out`) |
| `items.py` | Replaces per-garment outfit files with wardrobe item lists (`out_items`) |
| `later_model.py` | Factors phases 4 to 7 (wardrobe, scenes, finish, video) into base, set and hero layers; proves parity (`out_later`) |
| `traits_model.py` | v1 trait selection (`out_compatibility`); `pipeline_model.py` imports its resolver. Running it is optional and only fills the v1 column of the comparison |
| `pipeline_model.py` | v2 model: character folders, named sharing, catalog families, brand subject, standardisation, proofs and analysis (`out_pipeline`) |
| `naming_check.py` | Applies the production naming rule to every production source and every v2 output |
| `drift_inventory.py` | Groups production sources by normalised item and lists drifted copies and retire candidates |
| `later.py`, `e2e.py` | Early read-only surveys of phases 4 to 7, kept for reference |

## Outputs to review

All outputs are in `SCRATCH\out_pipeline`:

- `art\` and `animation\` are the proposed source trees.
- `_analysis\report.json` holds the acceptance proofs (`acceptance`),
  parity, coverage, sharing errors and the selected workflows.
- `_analysis\transforms.json` records every standardisation: renames,
  retirements, moves, settlements and generalisations.
- `_analysis\prompt-parity.json` compares the prompts with production:
  identical, content differs, class-settled or moved to test. No production
  workflow may be silently lost (`notSelected` is 0).
- `_analysis\celestial-parity.json` covers the shared celestial pieces
  against the per-character originals.
- `_analysis\naming\summary.json` lists naming changes and removals by
  reason, and must have no unexplained removals.
- `_analysis\drift-inventory\` lists the drifted copies.
- `_analysis\selections\` gives each character's selected workflows.

## Known debt

- `pipeline_model.py` is about 79 KB. It mixes discovery, resolution,
  standardisation, proofs and analysis. Split it into cohesive modules before
  any of it becomes tooling.
- The chain depends on the v1 helpers (`model`, `items`, `later_model`,
  `traits_model`) and their scratch outputs. Tooling should resolve the new
  source tree directly instead.
- The standardisation steps are one-time migration logic, not generator
  behaviour. Keep that separation when the logic moves to tooling.
