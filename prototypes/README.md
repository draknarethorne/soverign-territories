# Prototypes

Design prototypes that are kept for review and future migration work. They are
**not tooling**: no `bin\*.cmd` launcher, quality gate, generator or test
suite depends on them, and they are never run as part of normal work.

Repository-analysis prototypes read repository data read-only and write only
to an ignored scratch folder under `tmp\`. Their output is never committed.
The standalone ComfyUI node prototype below is installed manually in a test
installation; manually queued images use that installation's normal output
directory, not repository scratch or the photo library.

| Prototype | Purpose | Owning design and plan |
| --- | --- | --- |
| [art-workflow-sources](art-workflow-sources/README.md) | Trait-driven art and animation workflow sources: one shared definition per workflow, selected by character traits | [Art base sets design](../docs/design/art-base-sets.md), [art base sets plan](../docs/plans/2026-12-10-art-base-sets.md) |
| [comfy-filename-naming](comfy-filename-naming/README.md) | Standalone image-loader and filename-prefix custom-node POC; no generator integration | User-authorized standalone experiment; no delivery-plan expansion |

A prototype becomes tooling only through its owning plan: move the proven
logic into `tools/` as cohesive, tested modules, then retire the prototype.
