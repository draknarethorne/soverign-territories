# Prototypes

Design prototypes that are kept for review and future migration work. They are
**not tooling**: no `bin\*.cmd` launcher, quality gate, generator or test
suite depends on them, and they are never run as part of normal work.

Repository-analysis prototypes read repository data read-only and write new
runs only to an ignored scratch folder under `tmp\`. Their output is never
committed. Results deliberately retained for comparison or continuation may
be moved to ignored root `_local\evidence\`; that evidence is machine-local
and is not transferred by Git.

| Prototype | Purpose | Owning design and plan |
| --- | --- | --- |
| [art-workflow-sources](art-workflow-sources/README.md) | Trait-driven art and animation workflow sources: one shared definition per workflow, selected by character traits | [Art base sets design](../docs/design/art-base-sets.md), [art base sets plan](../docs/plans/_archive/completed/2026-12-10-art-base-sets.md) |

The filename-naming node prototype became supported tooling (BS8c) and was
retired on December 30, 2026: its reference and design history now sit with
the code in
[tools/workflows/sovereign_territories_nodes](../tools/workflows/sovereign_territories_nodes/README.md)
(SC13m in the [ST ComfyUI tools plan](../docs/plans/2026-12-30-st-comfyui-tools.md)).

A prototype becomes tooling only through its owning plan: move the proven
logic into `tools/` as cohesive, tested modules, then retire the prototype.
