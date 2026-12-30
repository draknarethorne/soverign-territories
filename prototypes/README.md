# Prototypes

Design prototypes that are kept for review and future migration work. They are
**not tooling**: no `bin\*.cmd` launcher, quality gate, generator or test
suite depends on them, and they are never run as part of normal work.

Repository-analysis prototypes read repository data read-only and write new
runs only to an ignored scratch folder under `tmp\`. Their output is never
committed. Results deliberately retained for comparison or continuation may
be moved to ignored root `_local\evidence\`; that evidence is machine-local
and is not transferred by Git.
The standalone ComfyUI node prototype below is installed manually in a test
installation; manually queued images use that installation's normal output
directory, not repository scratch or the photo library.

| Prototype | Purpose | Owning design and plan |
| --- | --- | --- |
| [art-workflow-sources](art-workflow-sources/README.md) | Trait-driven art and animation workflow sources: one shared definition per workflow, selected by character traits | [Art base sets design](../docs/design/art-base-sets.md), [art base sets plan](../docs/plans/_archive/completed/2026-12-10-art-base-sets.md) |
| [comfy-filename-naming](comfy-filename-naming/README.md) | Filename-naming custom node: reference and design history (code moved to `tools/workflows` on Dec 21, 2026) | Promoted to supported tooling under BS8c |

A prototype becomes tooling only through its owning plan: move the proven
logic into `tools/` as cohesive, tested modules, then retire the prototype.
