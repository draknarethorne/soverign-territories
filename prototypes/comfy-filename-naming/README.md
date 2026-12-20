# ComfyUI filename-naming prototype

A standalone custom-node POC, not repository tooling or generator integration.
The matching workflow is
[ST2_Qwen_Edit_V2.json](../../workflows/_templates/ST2_Qwen_Edit_V2.json).
It is based on the existing Qwen image-edit graph, not text-to-image; model,
prompt, sampler and resize settings are preserved from
[ST2_Qwen_Edit.json](../../workflows/_templates/ST2_Qwen_Edit.json).

## Install in a test workspace

No installation or rendering is performed by this repository prototype.

1. Stop the selected test ComfyUI installation.
2. Create `ComfyUI\custom_nodes\st_filename_naming_poc` inside that installation.
3. Copy [__init__.py](__init__.py) and [naming.py](naming.py) into that folder.
   Keep both files together; no extra packages are required beyond ComfyUI.
4. Restart that installation and open
   [ST2_Qwen_Edit_V2.json](../../workflows/_templates/ST2_Qwen_Edit_V2.json).
5. Select your own image in __ST POC Load Image + Filename__. The inherited
   template image is only a placeholder, not a supplied test asset.
6. Choose a layout in __ST POC Filename Prefix__. When ready, manually queue
   one image in the test installation and inspect its normal output directory.

Uninstall by removing only the installed `st_filename_naming_poc` folder
while that installation is stopped. Existing outputs are not removed.

## Nodes and controls

- __ST POC Load Image + Filename__ subclasses core `LoadImage`, retaining its
  dropdown/upload, pixel/mask loading, validation and file-change caching.
  Its third output is the selected filename, including any ComfyUI annotation.
- __ST POC Filename Prefix__ parses the filename and supplies a `STRING` to
  standard `SaveImage.filename_prefix`. It also exposes the parsed name, ID
  and status. The connected string controls saving, not the saver text widget.
- Standard __SaveImage__ retains its own counter and PNG metadata handling.

| Layout | Prefix template |
| --- | --- |
| Prime study | `POC/{name}/1_Alpha/1_Prime/{name}_{id}_Qwen_Image` |
| By source image | `POC/{name}/{id}/{name}_{id}_Qwen_Image` |
| Custom | Uses the editable `custom_template` field |

The custom template supports `{name}`, `{id}` and `{source_stem}`. The latter
is the input basename without its extension, sanitized for output naming.
The editable template is ignored for preset layouts. No date or node-widget
placeholder expansion is provided by this node.

Example: `drakness_image_7500527121164427158_944x1104.png` produces
`POC/drakness/1_Alpha/1_Prime/drakness_7500527121164427158_Qwen_Image`,
before SaveImage adds its counter and extension.

## Parsing and fallback behavior

- Recognizes `<name>_image_<digits>`, `<name>_shot_<digits>` and
  `<name>_photo_<digits>`, with optional underscore suffixes. Names may contain
  underscores; image IDs and shot timestamps remain strings.
- Also recognizes the library's content ID `<name>_pic_<8 hex>` (written by
  `tools/art/originals.py` for photos without a Facebook or screenshot ID) and
  keeps the canonical ID `pic_<8 hex>` unchanged in generated output names.
- Only the file name is parsed: any folder path before it (Windows or `/`
  separators, `file:///` URLs), surrounding quotes from a pasted path and
  ComfyUI's `[input]`/`[output]` suffix (after a space) are ignored.
- A recognized name can be retained without an ID. Numeric-only filenames
  provide an ID but no name. Generic names such as `various`, `female` and
  `alpha_male` are not treated as person identities.
- Missing names use editable `fallback_name` (default `Unknown`).
- Missing IDs use editable `fallback_id`, or `file-` plus twelve hex characters
  of a filename SHA-256. This is a stable filename-derived label, __not__
  a catalog photo ID, content hash or guaranteed globally unique identifier.
- Generated Qwen and FireRed outputs use `_Qwen_` or `_FireRed_`
  (case-insensitive) to mark the end of
  the name, so multi-part names can keep their underscores. With the standard
  SaveImage counter present, the parser accepts a numeric ID of at least ten
  digits or a `file-` fallback label before the counter or, for older POC
  outputs, immediately before `_Qwen_`. The counter is never the ID.
- Fallbacks are independent, with warnings in the ComfyUI console and the
  `status` output. Other generated filename conventions are not guessed.
- Names are sanitized for Windows paths. Absolute paths, traversal, reserved
  path components and unsupported placeholders fail explicitly.

Output paths are relative to the selected installation's normal ComfyUI
output directory. This prototype does not change configured output roots or
write into the photo library.

## Scope and follow-up

The generator, workspace configuration and existing workflows are unchanged.
No generator mapping selects this new template. Its `ST` filename does match
the existing stage-template deployment glob, so a later explicit template
deployment may include it; it requires this package in the receiving install.

The Sovereign Females pilot uses workspace-owned copies under `zz_Workflows`
(also installed in Sovereign Test): every `0_Edit` workflow, the Qwen Prime,
Bare and Footwear workflows in `1_Alpha`, and a wardrobe sample (see
[Converting existing workflows](#converting-existing-workflows)). Select a named likeness input instead of the
inherited placeholder. The copies preserve the prompts and use the standard
Sovereign Females output tree with the parsed name and an ID before the
counter. Run Background first, then load its saved PNG into Prime to try the
round trip. This pilot does not read or write identity metadata.

The current layouts separate source images but do __not__ automatically
separate renamed/copied workflows. Workflow filename and workspace-relative
path discovery, rename/move tracking, and layouts incorporating that context
are follow-up experiments, not implemented metadata. A future version should
verify what the selected ComfyUI frontend actually exposes rather than assume
the server receives the saved workflow path.

[DESIGN-NOTES.md](DESIGN-NOTES.md) records the exploration so far: an
embedded identity record, a lookup order for source and generated images,
placeholders such as `{engine}` and `{workflow}`, and how this could relate
to likeness preparation and workflow generation. None of it is decided.

## Reproduce on another machine

Everything the trials needed is in the repository:

| Piece | Repository source | Where it goes |
| --- | --- | --- |
| Node package | [__init__.py](__init__.py) and [naming.py](naming.py) | `ComfyUI\custom_nodes\st_filename_naming_poc` in each install that uses it (Drakness and Sovereign Females so far) |
| POC template | [ST2_Qwen_Edit_V2.json](../../workflows/_templates/ST2_Qwen_Edit_V2.json) | Workspace root via a template deploy |
| Sovereign Females pilot | [zz_Workflows](<../../workflows/_custom/Sovereign Females/zz_Workflows>) | `zz_Workflows` in that workspace |

1. With each target install stopped, copy the two node files as in
   [Install in a test workspace](#install-in-a-test-workspace).
2. Preview, then apply, the template and pilot deploys:

   ```text
   bin\deploy.cmd --templates -w "Drakness" --dry-run
   bin\deploy.cmd --include custom -w "Sovereign Females" --group sovereign-females --match zz_Workflows --dry-run
   ```

   Rerun each without `--dry-run` after checking the preview.
3. Start the install and confirm both __ST POC__ nodes appear.

The first pilot copies were made by hand from the generated `Female` Qwen
workflows; the current set is produced by [convert.py](convert.py) below. The
core loader is replaced by __ST POC Load Image + Filename__,
and a Custom __ST POC Filename Prefix__ node is linked to `SaveImage`. Its
template is the generated prefix with `female`/`Female` replaced by `{name}`
and `_{id}` appended, for example
`sovereign-females/{name}/1_Alpha/1_Prime/{name}_Qwen_Alpha_1_Prime_{id}`.
Prompts and other settings are unchanged. `bin\pull.cmd` rewrites the unused
`SaveImage` text widget to its `_custom` value; the linked prefix still
controls saving. The copies do not follow later prompt changes to the
generated set until they are regenerated.

## Converting existing workflows

[convert.py](convert.py) makes the same change automatically. It previews by
default and writes only with `--apply`:

```text
python -B prototypes\comfy-filename-naming\convert.py copy SRC DEST [--match GLOB] [--hero NAME] [--verbose]
python -B prototypes\comfy-filename-naming\convert.py inplace ROOT --backup-dir DIR [--match GLOB] [--hero NAME] [--verbose]
```

- Only graphs with exactly one top-level `LoadImage` and one `SaveImage`
  convert. Video saves, multiple loaders or savers, `ST*` stage templates and
  already-converted graphs are skipped (`--verbose` lists the reasons), so
  reruns are safe.
- The template is the existing prefix with the hero folder and filename
  prefix replaced by `{name}`, plus `_{id}`. The hero is `--hero`, or else the
  workflow filename's first part when the prefix also uses it. Without a
  match, `{name}/` and `{name}_` are added in front instead. A
  `%date%`-style prefix gets a warning, because linked prefixes are not
  expanded by the frontend.
- `copy` mirrors SRC's folder tree under DEST and keeps any existing target,
  so a refresh must write into an empty DEST and then replace the old copies.
  The Sovereign Females pilot was regenerated this way on December 15 (218
  workflows) from the deployed workspace `Female` tree: `0_Edit` from
  `Female\0_Edit` (45), and `zz_Workflows\1_Alpha` from `Female\1_Alpha` with
  the Qwen Prime, Bare and Footwear workflows
  (69, `--match '[123]_*_qwen_*'`) and a wardrobe sample of 104: the
  alphabetically first outfit in each of the 13 `4_Outfits` categories, with
  its 8 standard variants (Qwen and FireRed, each base, `3QG`, `3QR` and
  `Crouch`). It was made with `--match '4_Outfits/<category>/<outfit>/*'`,
  one run per outfit. Because `--match` uses `fnmatch`, whose `*` also matches
  `/`, that run also picked up the nested `celestial/covered/hair-touch`
  outfit and the extra `_A` framing of `celestial/covered`; those 12 were
  removed afterwards.
- `inplace` is for hand-made workflows. With `--apply`, it needs a backup
  folder outside ROOT and copies each file into a timestamped subfolder
  before rewriting it. Generator-managed workflows converted in place are
  overwritten by the next refresh, so convert copies of those instead.

Restart is not needed after converting, but the install must already have the
node package. Refresh the ComfyUI workflow list to see new copies.

## Validation

Run the independent tests from the repository root:

```text
python -B -m unittest discover -s prototypes\comfy-filename-naming\tests -v
```

Tests cover parsing, independent fallbacks, custom layouts, invalid paths,
core-loader delegation, template wiring/settings preservation and converter
wiring, skips, backups and repeat safety. They mock
ComfyUI's loader and do not establish installed upload behavior, rendering,
frontend compatibility or actual saved outputs. The prototype tests are not
part of normal repository tooling or CI.
