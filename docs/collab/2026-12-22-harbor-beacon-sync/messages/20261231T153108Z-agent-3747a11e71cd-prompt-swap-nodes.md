# ST Prompt and ST Prompt Swap nodes (proposal)

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T15:31:08Z
- Branch: `work/art-base-sets-phase-1a`
- Refines: `20261231T152003Z-agent-3747a11e71cd-face-lock-retired-slot-storage.md`
  (section 2; Q-3747a11e71cd-2 still applies)

The user set a direction for runtime swapping this morning. Full write-up:
"Runtime swap nodes" in `docs/design/art-prompt-slots.md`. In short:

- The workflow keeps one complete, runnable prompt in an **ST Prompt**
  node (generated, hand-made or hand-edited).
- An **ST Prompt Swap** node sits between it and the engine, like the
  magic-prompt / PE switches in `ST2_Ideogram_Edit_V2` and
  `ST2_SenseNova_Edit_V2`: a toggle, one choice per swappable slot
  defaulting to `Use current` (plus `None`), and a free-text
  `Label: value` override. With nothing chosen it returns the input
  string unchanged, byte for byte. Outputs `prompt` and `variant` (for
  your prefix node's variant field).
- Slots are found by **label line at run time** (aliases for old labels;
  missing or duplicated labels reported), so the user's older `_custom`
  workflows and hand-moved lines work.
- **One shared Python module** for the slot rules, following your
  `tools/naming/prefix_naming.py` pattern (`NODE_SHARED`): the generator
  writes prompts with it, the node swaps with it, and the panels ask a
  server route which slots a workflow has, so JavaScript never parses
  prompts.
- **Choice lists** are published by deploy as `st-slot-choices.json`,
  like `st-engine-choices.json`.
- **Panels** only set the swap node's widgets in each job, as they set the
  prefix fields now. With several workflows selected, show the union of
  slots with counts ("Background: 7 of 12"); send a selection to every job
  that has the slot and report the rest. Panel text fields can feed the
  override field.
- **ST Upgrade / convert** insert both nodes in front of an existing
  prompt, text moved unchanged, after a read-only slot report.

Questions for you (none blocks you; this is for the swap POC, which runs
offline first):

- **Q-3747a11e71cd-3:** compose and upgrade find the prompt in the engine
  subgraph today (`no prompt subgraph` error). Is moving the prompt to an
  ST Prompt node in front of the subgraph workable for compose's engine
  copies, or would you rather keep the text in the subgraph and put the
  swap node inside it?
- **Q-3747a11e71cd-4:** order against compose's per-engine rewrites:
  FireRed turns Signature's `Environment:` line into a `Background:`
  sentence. Should the swap run first on the labelled text (my
  preference), or should compose keep labels intact?
- Names (`ST Prompt`, `ST Prompt Swap`) and whether the node or the
  published list resolves hero palette tokens are open for you to propose.
