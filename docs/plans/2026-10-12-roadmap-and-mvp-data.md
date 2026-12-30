# 2026-10-12: roadmap and MVP data track

**Status:** holding (Oct 30 scheduling; independent game-data track, not completed)

**Stream placement:** independent M7 priority choice in the
[execution spine](2026-11-05-priority-reset.md#execution-spine).
Retain all data/design questions here; select/transfer only explicitly
chosen tasks, never treat game-data cleanup as a library/art entry gate.

**Resume gate:** explicit selection of the Darkness/Light data or game-design
track after the current library milestone. Data debt and unanswered design
questions remain valid; they are not image-install prerequisites.

## Review and questions: 2026-10-22 16:26 -05:00

Retained: independent game-data, deck/product, signature-item, art/video and
documentation work. No content/runtime audit is claimed by this plan review;
old card counts and missing-ID lists below need re-inventory before execution.
Ask remaining product/design questions individually rather than assuming the
art-library cleanup answers them.

R8 needs a current companion-`extends` audit before implementation or closure:
the architecture supports reuse, which does not prove every Elder Dragon and
Sister companion has already been migrated. The independent rendering and
documentation tasks R11-R14 transfer below, not as completed work.

The game-design and data work that was a list in `STATUS.md` ("Next work", "Art and video track", steps 3 and 4 of the Oct 8 agreed steps).
The decisions behind it stay in `STATUS.md` (the MVP is Darkness and Light, the 8 rarity tiers, the open decisions O1 to O12). The art-pipeline work is in the other plans.

## The MVP data track

- [ ] **P1 either** R1 G1 Darkness and Light set (the MVP). Only 4 Darkness and 4 Light cards exist (sister, bound hero, dragon, pet each) and no legacy heroes; Fire has 53, Water 46. Define heroes, units and tactics for both in the codex, then art. The best end-to-end test of the card to art to prompt flow, and the beta's content. Card design choices are yours; the assistant writes the data and runs the validators.
- [ ] **P2 either** R2 D3 Starter decks and products. Rebuild `data/decks`, `data/products` and `data/manifests` around Darkness and Light (plus Neutral cards) using the starter-hero decision; include lower-level heroes and decide where bound heroes and dragons enter (O3). This fixes the data debt (26 card ids that do not exist, packs built on the retired elements).
- [ ] **P2 ai** R3 D2 Rule reconciliation. Re-check `combat-calculation-spec.md` and `deck-progression-rules.md` against the 8-tier model and the MVP elements (the Light and Darkness duality, Neutral normal). The docs audit also found the MVP and design docs still carry July 2026 text.
- **[moved 2026-12-16 to [game ideas](ideas/game.md)]** **P3 you** R4 G2 Plan the next cycle (Fire, Grass, Water, Earth) once the Darkness and Light beta has shown what a full element costs.
- **[moved 2026-12-16 to [game ideas](ideas/game.md)]** **P3 either** R5 Art for the 15 legacy heroes that lack art identities, plus full sets for Darkness and Light first, then Grass, Fire, Water and Earth.
- [ ] **P2 you** R6 Answer or deliberately defer the remaining `STATUS.md` decisions O2–O11: one-hero formation after playtest, vision-card acquisition, Transcendent legality, the Neutral deck rule, the angels' spells, the story link angel to sister, `AP-###`, roster page names, Draknara wording, and the Drakn Bound men in the 1_Alpha chain. O12 video format and duration are decided; the finals plan's render test (8.5) was dropped by user decision on 2026-12-03.
- [ ] **P3 ai** R15 When the starter decks are rebuilt around Darkness and Light (R2), recheck `docs/mvp/` and `deck-progression-rules.md`; on Oct 9 they only said "10 elements, cosmetic in the MVP". Transferred 2026-12-03 from finals and MVP.

## Steps 3 and 4 of the Oct 8 agreed steps

- [ ] **P2 ai** R7 Step 3, after 3a: signature items for Angelica and Angelo (element and alignment, wings, pet, signature weapon, armor, gown, circlet, jewelry, elemental drift, the cards that use them), the same as the other twenty angels. Phases 3b to 3d, with a pause after each.
- [ ] **P2 ai** R8 Step 4: one canonical companion piece per Elder Dragon from its identity file, and each sister's piece extends it with only the scene placement (today the sisters' dragon companions are copied text).

## Related art and transferred work

- **[moved 2026-12-16 to [game ideas](ideas/game.md)]** **P3 either** R9 Library gaps: the map in `data/art/README.md` (backgrounds, props, races, creatures, unit, building and tactic art, theme gear). Do them as the sisters' scenes show what is missing, not as one big push.

**Dec 2 transfers, not completion:** R11 scene-engine comparison, R12
underlayer trials and R13 title/key-art/item stages now belong to
[archived finals FMR11-FMR13](_archive/superseded-prompts/2026-10-09-finals-and-mvp.md#deferred-art-and-render-tests).
R12 remains distinct from retiring `1b_Experiments`; R13 is not a substitute
for source-first manual prompt migration. R14's remaining non-decision
documentation findings and launcher verification transfer to
[tooling D13](2026-10-12-tooling-debt.md#steps), with the original
[audit](../audits/2026-10-12-docs-audit.md) retained as dated evidence.
These transfers do not select a render, migration or documentation lane.

Reel/video templates are delivered; their render check (finals 8.5) was dropped by user decision on 2026-12-03, and size or crop problems found later are treated as bugs in the workflow stream's [active plan](2026-12-22-art-base-sets-phase-1a.md).

- **[moved 2026-12-16 to [game ideas](ideas/game.md)]** **P3 you** R16 Later (backlog): game animation and animated cards. A different approach from the reels: PNG sequences that Unity plays, not MiniMax clips. Listed in STATUS Deferred. Transferred 2026-12-03 from finals and MVP (8.7).
