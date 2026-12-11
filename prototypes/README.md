# Prototypes

Design prototypes that are kept for review and future migration work. They are
**not tooling**: no `bin\*.cmd` launcher, quality gate, generator or test
suite depends on them, and they are never run as part of normal work.

Every prototype here reads repository data read-only and writes only to an
ignored scratch folder under `tmp\`. Its output is never committed.

| Prototype | Purpose | Owning design and plan |
| --- | --- | --- |
| [art-workflow-sources](art-workflow-sources/README.md) | Trait-driven art and animation workflow sources: one shared definition per workflow, selected by character traits | [Art base sets design](../docs/design/art-base-sets.md), [art base sets plan](../docs/plans/2026-12-10-art-base-sets.md) |

A prototype becomes tooling only through its owning plan: move the proven
logic into `tools/` as cohesive, tested modules, then retire the prototype.
