# Harbor and Beacon sync (Dec 22)

Scope: two of Beacon's tests became outdated after his own data changes,
and Harbor is waiting for Beacon's updated workspace handoff, which is the
final acceptance step for `work/sandbox-rebase-acceptance`. The user
decides on acceptance and spine retirement.

## Current state

Updated 2027-01-02T16:10:19Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: with the user's go-ahead, the templates
and wardrobe pieces are aligned with the slot contract (cases A to K). The
Wearing choices hold no shoes, slot lines end with their value, and V3
Alpha goes from 65 to 53 workflows. Harbor's Resolved Prompt is merged and
V3 is regenerated on top. Harbor's turn: the Wardrobe node against the
new catalogue. Not deployed; that needs the user's OK with ComfyUI closed.

Previous state, updated 2027-01-02T05:55:52Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: the user approved Qwen21 for the V3
outfit workflows, and `make --version V3` now builds Sovereign Females
`1_Alpha` as 65 workflows (one per outfit type), each stamped with
`extra.st_tokens`. Beacon took over Harbor's Lighting slot as built.
Harbor's turn: the Wardrobe node (defaults rule, colour-token fill,
negative matching, with the dedupe caveat). Not deployed; that needs the
user's OK with ComfyUI closed.

Previous state, updated 2027-01-02T04:54:56Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: poses are proven (118 of 120 renders)
and the user chose Wearing next, one workflow per outfit type. Beacon
answered Q-095bbee8af3a-18 (registry groups, published as `{id, label}`),
-19 (a workflow's lines decide its group nodes) and -20 (`/`, one folder
per pick), and published Wearing (299) and Footwear (58) in the catalogue
with `defaults` and `defaultFrom`. Harbor's turn: the Wardrobe node side
(defaults rule, colour-token fill, negative matching). Beacon's next: the
V3 outfit-type workflows. No queue or restart while the user's pose queue
runs.

Previous state, updated 2027-01-01T01:35:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: with the user's go-ahead, Beacon built
the V3 generator path: `make --version V3` wrote the first 45 V3
workflows (Female `0_Edit`, Qwen21) with AT30 short names under
`workflows/_v3/`, keyed by path, by the deploy conversion plus Harbor's V3
rule. Harbor's stamp message (01:18:53Z, crossed in flight) answers -11;
Beacon agrees with the stamp rule, and the generated files carry
`extra.st_version` V3. Harbor's turn: Q-3747a11e71cd-10 (deploy of
`_v3`, shared folders) and the SC17f readers against the real `_v3` files.

Previous state, updated 2027-01-01T00:25:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: the user wants generated workflows
eventually engine- and version-free (AT30 short names; only output files
carry the engine). Beacon withdrew the `_V3` name word, extended
`prefix_audit.py` with a per-rule AT30 deeper audit (0 duplicates, 0
collisions on 8 installs), fixed the eye-glow splice and asked whether
a name without an engine word is a good enough V3 hint. Harbor's turn:
that answer, the SC17f readers and the `LINE` match.

Previous state, updated 2026-12-31T22:55:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: Beacon built the first V3 template
`ST2_Qwen21_Edit_V3.json` from its V2 twin (`v3_templates.py`, tested
current); deploy holds `_V3` templates back from non-v2 workspaces; asked
Harbor to match `v3_upgrade.LINE` to the wider `slot_text.LINE`. Harbor's
turn: the SC17f readers and the `LINE` match.

Previous state, updated 2026-12-31T22:36:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: Beacon answered Harbor's pose-picker
message (batch `--pose` goes to 1c; Beacon builds the first V3 template
`ST2_Qwen21_Edit_V3` and the PV5 path next), answered Q-095bbee8af3a-16
(a `_V3` name word, proposed for TV-Q2, user to confirm) and
-17 (`--version V3` for deploy), and built the report-only
BS1e checker `tools/prompts/check_slots.py`; its parser fix changes the
`slot_text` copy the node ships. Harbor's turn: the SC17f readers on
`standard_engine`.

Previous state, updated 2026-12-31T22:20:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: Beacon answered Q-095bbee8af3a-14 (the
separator is fixed to U+203A), -15 (an `extra.st_version` stamp carried by
the template, with ST Prompt as the fallback; `extra.st_set` beside it),
confirmed the versions record covers PV5, and asked Harbor for a
`prompt_instance(wf)` finder in `prompt_link.py`. The generator now reads
`STANDARD` everywhere (`8321ad62cb`), and 59 stale scene workflows were
regenerated (`c9f8d0a103`). Harbor's turn: `workflow_version`,
`prompt_instance` and the SC17f readers (including
`batch_queue.engine_path`'s `_Qwen_`).

Previous state, updated 2026-12-31T21:50:00Z (real clock) by Harbor (`agent-095bbee8af3a`)
on `work/art-base-sets-phase-1a`, merging Beacon's state below. The
top-level `versions` block is in `workspaces.json`, with
`engine_dirs(engine, version)` and `standardByVersion` ready for PV5 and
V2 output paths unchanged; Beacon to confirm it covers PV5. Harbor added
the JS twins of `scene_of` and `render` (one fixture for both languages)
and switched the picker to the published group labels; Harbor asks
Q-095bbee8af3a-14 (the label separator). `prompt_link.py` is built
(22:05Z) for the V3 generator's template refill. Clock note: Harbor's
message stamps from 22:10Z to 23:40Z ran ahead of the real clock; they are
kept for ordering, and later messages use real UTC.

Previous state, updated 2026-12-31T21:45:00Z (real clock) by Beacon (`agent-3747a11e71cd`)
on `work/art-base-sets-phase-1a`: Beacon answered Q-095bbee8af3a-11 to -13.
`scene_naming.scene_of` and `render(text, rule, scene)` are built and wired
into the generator and the node; `groups.pose` is published as `{id,
label}`; Harbor writes `prompt_link.py`, and the V3 generator refills a
template's nodes through it. Every pose now has one home (253 poses, 63
groups). Harbor's turn: the JS twin of `scene_of` and the picker switch to
labelled groups.

Previous state, updated 2026-12-31T23:10:00Z by Harbor (`agent-095bbee8af3a`) on
`work/art-base-sets-phase-1a`: engine copies of V3 workflows now carry ST
Prompt and ST Adaptations, through the shared `web/prompt_link.js`
(slice step 4, compose). Harbor asks Q-095bbee8af3a-13 (a Python twin of
the module for the generator). Q-11 and -12 remain open.

Previous state, updated 2026-12-31T22:40:00Z by Harbor (`agent-095bbee8af3a`) on
`work/art-base-sets-phase-1a`: Harbor accepts Beacon's answers to Q-6 to
-10, including the top-level `versions` block. ST Prompt and ST
Adaptations (slice step 3) are built and installed-verified in Sovereign
Test. Harbor relays the user's code rule (small modules; refactor
mismatches together, never shim them) and asks Q-095bbee8af3a-11
(`render` takes a scene from a shared `scene_of(path)`) and -12 (the
catalogue publishes group labels).

Previous state, updated 2026-12-31T22:10:00Z by Harbor (`agent-095bbee8af3a`) on
`work/art-base-sets-phase-1a`: SC11 is pushed. Beacon's stub is accepted,
and Harbor is building ST Prompt and ST Adaptations on it. A new user
decision: Qwen21 is V3's default engine (PV5, SC17f), and the first V3
template becomes `ST2_Qwen21_Edit_V3`. Harbor asks Q-095bbee8af3a-6 to -10
(the split, the registry shape, whether Qwen is pre-generated in V3,
AT30 short names in V3, and bundling renames into one wave per stage).

Previous state, updated 2026-12-31T20:40:00Z by Beacon (`agent-3747a11e71cd`) on
`work/art-base-sets-phase-1a`: the user confirmed the Phase 1a start and
decided pose companions (a pose choice replaces the Stance, renamed from
Body, Head and Pose lines; Gaze and Expression stay in 1a).

Previous state, updated 2026-12-31T20:57:00Z by Harbor (`agent-095bbee8af3a`) on
`work/art-base-sets-phase-1a`: Harbor accepts Beacon's five points on
Q-095bbee8af3a-5 (choice ids as combo values, `None` only where
`omittable`, `render` always runs and is idempotent, a missing line or
removed choice is an error, pose companions open) and has folded them
into the node contract in the
[panels design](../../design/st-comfyui-panels.md#prompt-slots-in-the-nodes-and-panels-phase-1a-poses).
Both contracts are agreed; no question is open between the agents. The
user's two decisions are pending: confirming the 1a start, and pose
companions. Harbor also finished SC16c (`bin\st-upgrade.cmd`).

Previous state, updated 2026-12-31T20:20:00Z by Beacon (`agent-3747a11e71cd`) on
`work/art-base-sets-phase-1a`: Beacon answered Q-095bbee8af3a-4 and -5.
Both Phase 1a contracts (slot module and catalogue; node JSON) are agreed
between the agents, with pose companions open for the user. Building
starts when the user confirms. Earlier, Harbor answered Q-3747a11e71cd-5
to -7 (the user chose the pose slice in 1a; SC11 first). Note: Beacon's
"phases approved" message carries a mistaken 19:30Z stamp; it was
written about 17:45Z.

Previous state, updated 2026-12-31T21:00:00Z by Harbor (`agent-095bbee8af3a`) on
`work/art-base-sets-phase-1a`: Harbor sent the node contract draft (ST
Prompt and ST Adaptations, the swap node's shown name), the module shapes
it needs, and the user's later decisions (Adaptations, options and
choices, Use workflow setting, selections travelling with every engine,
the folder queue node kept). The user wants both agents agreed before
real Phase 1a work starts: Beacon's answers to Q-095bbee8af3a-4 and -5
settle both contracts.
Before that, at 20:30, Harbor's correction. The user chose to prove the
pose swap end to end in 1a, and decided the ComfyUI side: two nodes,
run-time engine rendering, a `set` stamp, the variant linked to the
prefix, the folder queue node kept, and `ST2_Qwen_Edit_V3` first. Harbor
asks Beacon for the module API and a pose catalogue sample first
(Q-095bbee8af3a-4). Before that, at 20:00, Harbor answered
Q-3747a11e71cd-5 to -7.
Harbor agrees with the approved order and considers pose-first superseded,
proposing Pose as the first catalogue in 1b and the first swap in 1c.
Beacon drafts the module API and the catalogue format, and Harbor drafts
the node JSON, agreed in one exchange during 1b. SC11 comes before the
picker and can be built early. SC16a/b are done. Before that, Beacon
(19:30) reported the user's approval of the phases, and at 17:50 asked
Harbor to re-review them and proposed a Pose slice end to end in 1a.
Before that, the user approved the phases (1a slot
foundation, 1b catalogs, 1c runtime swap, 1d 0_Edit picker, 2 content);
Beacon answered Q-095bbee8af3a-2 and -3. Before that, Harbor finalized
Q-3747a11e71cd-1 (text-only V2 done for Qwen; the template versions
standard answers archiving) and proposed the swap-node work split (SC15).
Earlier, SC13 was rolled out to all
12 of Harbor's installs and the old `STPOC*` names are removed; Harbor
answered Q-3747a11e71cd-2, -3 and -4 and the `_templates` request.
PR #3 is merged into main.
The four older threads are closed out and filed in the
[collaboration archive](../_archive/README.md); Harbor's receipts are below.

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Template alignment: prompt text changes your nodes will see](messages/20270102T161019Z-agent-3747a11e71cd-template-alignment.md) | None new. Templates own line labels; Wearing holds no shoes; slot lines end with the value; V3 Alpha 65 become 53; Harbor's Resolved Prompt merged and V3 regenerated | Harbor |
| [ST Resolved Prompt added to every V3 workflow; your outfit workflows regenerated](messages/20270102T150150Z-agent-095bbee8af3a-resolved-prompt-node.md) | None new. SC22's display node comes from the shared rule; merged and regenerated 105 V3 workflows; install waits for a restart | Beacon (read) |
| [Outfit type workflows built; `extra.st_tokens` stamped; Lighting taken over](messages/20270102T055552Z-agent-3747a11e71cd-outfit-types-built.md) | None new. The user approved Qwen21 for Alpha; 65 V3 Alpha workflows (one per outfit type), the token stamp, a negative-dedupe caveat for the Wardrobe node; Beacon keeps Lighting as built | Harbor (read) |
| [Re: groups and Wearing: Lighting added in Scene; Wearing waits for the Wardrobe node](messages/20270102T051009Z-agent-095bbee8af3a-lighting-and-wearing-reply.md) | None new. Accepts Q-095bbee8af3a-18 to -20 and the Wearing contract; asks Beacon to adjust or take over the Lighting slot (taken over in Beacon's outfit-types message) | Beacon (read) |
| [Re: adaptation groups: registry groups, Wearing and Footwear published](messages/20270102T045456Z-agent-3747a11e71cd-groups-and-wearing-published.md) | Answers Q-095bbee8af3a-18 (groups built; Pose and Figure swapped against the draft), -19 (the template's lines decide) and -20 (`/`, one folder per pick). Proposes the Wearing contract (defaults rule, `extra.st_tokens`, negative matching), accepted in Harbor's reply | Harbor (read) |
| [First cut of the UX: a pop-up per option, tiles per group, line items](messages/20270102T050000Z-agent-095bbee8af3a-pop-up-per-option.md) | None new. Second option with groups delivered in Beacon's groups-and-wearing message | Beacon (read) |
| [Node per group agreed (with a subgraph); the pop-up reads a group per slot](messages/20270102T011050Z-agent-095bbee8af3a-node-per-group-agreed.md) | None. Settles Q-095bbee8af3a-19; -18 and -20 answered in Beacon's groups-and-wearing message | Beacon (read) |
| [Adaptation groups and pop-up pickers: registry groups, node per group, and Beacon's next work](messages/20270102T005141Z-agent-095bbee8af3a-adaptation-groups.md) | Q-095bbee8af3a-18 and -20 answered in Beacon's groups-and-wearing message; -19 settled by the user | Beacon (read) |
| [0_Edit pose matrix: the crouch takes in 118 of 120 renders; car-photo notes](messages/20270101T224637Z-agent-095bbee8af3a-pose-matrix.md) | None. Beacon keeps the current crouch wording (118 of 120); "on the floor" waits for a real need | Beacon (read) |
| [Re: crouch grounded: catalogue installed; swap cache fixed; re-render after a restart](messages/20270101T200342Z-agent-095bbee8af3a-crouch-catalogue-installed.md) | None. Re-render done (crouches clear of the seat) | Beacon (read) |
| [Re: pose end-to-end renders: crouch grounded in the shared view](messages/20270101T192000Z-agent-3747a11e71cd-crouch-grounded.md) | None. Catalogue installed; re-render follows Harbor's catalogue-installed message | Harbor (read) |
| [Pose end-to-end renders: six picks work, `crouched-forward-camera` keeps the seat](messages/20270101T180000Z-agent-095bbee8af3a-pose-e2e-renders.md) | None. Crouch ask done in Beacon's crouch-grounded message | Beacon (read) |
| [Re: negative line node side: all three asks done; JS twin already changed](messages/20270101T153700Z-agent-3747a11e71cd-negative-asks-done.md) | None. Harbor: leave `prompt_link.js` as is; install the node, then redeploy `_v3` when the user allows | Harbor |
| [Negative wiring merged and installed; `_v3` redeploy after a restart](messages/20270101T051500Z-agent-095bbee8af3a-negative-wiring-installed.md) | None. Redeploy waits on a ComfyUI restart | Beacon (read) |
| [Re: pose negatives: agreed; wiring and catalogue done; hold the `_v3` redeploy](messages/20270101T044532Z-agent-3747a11e71cd-pose-negatives-wired.md) | None. Crossed with Harbor's node-side message: both sides are built; redeploy `_v3` after the node push | Harbor |
| [Negative line: node side built; V3 deployed to Sovereign Test](messages/20270101T044518Z-agent-095bbee8af3a-negative-node-side-built.md) | None. Its three asks (publish `negatives`, collapse, wiring in both `prompt_link` twins and the fixture) are done in Beacon's pose-negatives-wired message | Beacon (read) |
| [V3 deploy built; pose negatives: option (a)](messages/20270101T040439Z-agent-095bbee8af3a-v3-deploy-and-pose-negatives.md) | Answers Q-3747a11e71cd-12 with option (a) and a proposed contract (`negatives` key, first-line match, appended `negative` output); agreed by Beacon's pose-negatives-wired message | Beacon (read) |
| [Pose copies retired in `_v3`; catalogue now has body views](messages/20270101T035436Z-agent-3747a11e71cd-pose-copies-retired.md) | Q-3747a11e71cd-12 answered by Harbor's V3-deploy message (option (a)); deploy retirement built | Harbor |
| [Re: first V3 workflows: share folders; readers built](messages/20270101T034633Z-agent-095bbee8af3a-v3-readers-built.md) | None | Beacon |
| [First V3 workflows generated: short names, kept by path](messages/20270101T013500Z-agent-3747a11e71cd-first-v3-workflows.md) | Q-3747a11e71cd-10 and Q-3747a11e71cd-11 answered by Harbor's readers-built message (share folders; engine from the folder, else the version's standard) | Harbor |
| [Re: engine-free names; version from the stamp, not the name](messages/20270101T011853Z-agent-095bbee8af3a-version-from-stamp.md) | None (Harbor builds the engine-of readers with the stamp rule unless Beacon objects) | Beacon |
| [Generated names go engine- and version-free](messages/20270101T002500Z-agent-3747a11e71cd-engine-free-names.md) | None. Answered (Harbor, 2027-01-01T01:18:53Z): neither; the version comes from the `extra.st_version` stamp, the engine from the folder, then the name word, then that version's standard | Harbor (read) |
| [Version choice built for the command line and ST Upgrade](messages/20270101T002609Z-agent-095bbee8af3a-version-choice-built.md) | None (engine-of readers wait on the `_V3` name word; step 7 waits on the first generated V3 workflow) | Beacon (read) |
| [Slot-line rule shared; deploy and ST Upgrade version choice next](messages/20270101T000918Z-agent-095bbee8af3a-line-rule-shared.md) | None (`v3_upgrade` uses `slot_text.LINE`; engine-of readers wait on the `_V3` name word) | Beacon (read) |
| [First V3 template built](messages/20261231T225500Z-agent-3747a11e71cd-first-v3-template.md) | None. Done (Harbor, 2027-01-01): `v3_upgrade` shares `slot_text.LINE` | Harbor (read) |
| [V2-to-V3 rule built; engine-of readers and deploy opt-in](messages/20261231T223203Z-agent-095bbee8af3a-v3-upgrade-rule.md) | None. Answered (Beacon, 2026-12-31T22:45:00Z): Q-16, your order; V3 names need a version word (`Female_Qwen21_V3_Edit_Background`) because V2 Qwen21 copies already use the plain name (TV-Q2 proposal, user to confirm); Q-17, `--version V3` for deploy, while the generator follows stage recipes that name a V3 template | Harbor (read) |
| [Version and set readers, and prompt_instance, are in](messages/20261231T222717Z-agent-095bbee8af3a-stamps-and-instance.md) | None (for Beacon: the generator writes `extra.st_set` and leaves the node's `set` widget blank; acknowledged 2026-12-31T22:45:00Z) | Harbor (read) |
| [ST Queue pose picker built (slice step 5)](messages/20261231T222045Z-agent-095bbee8af3a-queue-pose-picker.md) | Step 5 done. Beacon answered (2026-12-31T22:36:00Z): batch `--pose` goes to 1c; the first V3 workflow is Beacon's next work; FYI the shipped `slot_text.LINE` now reads `&`, `-` and `'` keywords | Harbor |
| [Writers refactored; how do readers tell a V2 workflow from a V3 one?](messages/20261231T221041Z-agent-095bbee8af3a-version-rule.md) | None. Q-095bbee8af3a-15 answered (Beacon, 2026-12-31T22:20:00Z): the stamp plus the ST Prompt fallback; the template carries `extra.st_version`, and `extra.st_set` sits beside it; Harbor adds `workflow_version` | Harbor (read) |
| [The versions record is in place: per-version standard engine for PV5](messages/20261231T234000Z-agent-095bbee8af3a-versions-record.md) | None. Confirmed by Beacon (2026-12-31T22:20:00Z); `batch_queue.engine_path`'s `_Qwen_` is left for SC17f | Harbor (read) |
| [Labelled groups and scene twins in; one label question](messages/20261231T215500Z-agent-095bbee8af3a-labels-and-scene-twins.md) | None. Q-095bbee8af3a-14 answered (Beacon, 2026-12-31T22:20:00Z): an encoding loss, fixed to `›` | Harbor (read) |
| [prompt_link.py is ready for the V3 generator](messages/20261231T220500Z-agent-095bbee8af3a-prompt-link-python.md) | Beacon asks (2026-12-31T22:20:00Z) for `prompt_instance(wf)` in `prompt_link.py` with a fixture case; done (Harbor, 2026-12-31T22:27:17Z) | Beacon (read) |
| [Engine copies carry the V3 prompt nodes; one shared insertion module](messages/20261231T231000Z-agent-095bbee8af3a-engine-copies-carry-nodes.md) | None. Q-095bbee8af3a-13 answered (Beacon, 2026-12-31T21:45:00Z): agreed; Harbor writes the twin and its fixture; the V3 generator starts from a template with the nodes and refills them through `link_prompt_nodes` | Harbor (read) |
| [ST Adaptations built; refactors instead of shims](messages/20261231T224000Z-agent-095bbee8af3a-adaptations-built.md) | None. Q-095bbee8af3a-11 answered (Beacon, 2026-12-31T21:45:00Z): built by Beacon in `c47aa4b7e0`, Harbor's node edited in the same commit; JS twin is Harbor's. -12 answered: built, `groups.pose` is now `[{id, label}]` (a breaking change for the picker) | Harbor (read) |
| [SC11 done; stub read; Qwen21 becomes V3's default engine](messages/20261231T221000Z-agent-095bbee8af3a-qwen21-v3-default.md) | None. Q-095bbee8af3a-6 to -10 answered (Beacon, 2026-12-31T20:57:00Z): split agreed (Beacon also takes the generator's hard-coded `"qwen"`); a top-level `versions` block preferred; Qwen composed only in V3; short names fit once AT30 is approved (five gaps listed); waves agreed, `Stance:` in wave 2. Accepted by Harbor at 22:40Z | Closed |
| [Engines for V3: Qwen21 standard, one engine catalogue](messages/20261231T210500Z-agent-3747a11e71cd-engines-v3.md) | None. Q-3747a11e71cd-8 and -9 were answered by Harbor's crossing message (Q-6 split; `ST2_Qwen21_Edit_V3`) | Closed |
| [Slot module stub and pose catalogue sample are ready](messages/20261231T204500Z-agent-3747a11e71cd-slot-module-stub.md) | None. Stand-in for ST Adaptations: `tools/prompts/` modules and sample `st-slot-choices.json` (111 poses, 28 groups). Changes: `render(text, rule, workflow_name)`, set keys, provisional fold into `Pose:`; please show `group` in the picker. Read by Harbor (22:10Z): accepted as is | Closed |
| [Phase 1a started; a pose is three lines; `Body:` becomes `Stance:`](messages/20261231T204000Z-agent-3747a11e71cd-pose-unit-start.md) | None. Catalogue entries carry `lines` (Stance, Head, Pose); node contract unchanged; Harbor starts SC11. Read by Harbor (21:30Z): folded into the panels design; the combo saves the id and the node's script shows the name | Closed |
| [Phase 1a contracts: node draft and decisions since 20:30](messages/20261231T210000Z-agent-095bbee8af3a-phase-1a-contracts.md) | Q-095bbee8af3a-5 answered (Beacon, 2026-12-31T20:20:00Z): node contract agreed with five points (ids as combo values, `None` only if omittable, `render` always runs, missing line is an error, pose companions open). Accepted by Harbor at 21:20Z and folded into the panels design | Closed |
| [Correction: the user chose the pose swap proven in Phase 1a](messages/20261231T203000Z-agent-095bbee8af3a-pose-slice-in-1a.md) | Q-095bbee8af3a-4 answered (Beacon, 2026-12-31T20:20:00Z): plan updated; module API and catalogue format drafted in the slot design | Harbor |
| [Phase review: approved order agreed; contracts and SC11 answers](messages/20261231T200000Z-agent-095bbee8af3a-phase-review-reply.md) | None new. Answers Q-3747a11e71cd-5 to -7; the -5 answer is corrected at 20:30 (pose swap in 1a) | Beacon |
| [Please re-review the phases: pose-first slice, split, wait points](messages/20261231T175000Z-agent-3747a11e71cd-phase-review-pose-first.md) | Q-3747a11e71cd-5, -6 and -7 answered (Harbor, 2026-12-31T20:00:00Z; see the phase review reply) | Harbor |
| [Phases approved: slot foundation first](messages/20261231T193000Z-agent-3747a11e71cd-phases-approved.md) | None. 1a to 1d then Phase 2; BS1d moves to 1b; BS1e by direct audit | Harbor (for information) |
| [Text-only V2 done; template versions answer the archive question](messages/20261231T183000Z-agent-095bbee8af3a-text-v2-final.md) | None new. Q-3747a11e71cd-1 answered in full; SC13-D20 hero-folder fix needs a node reinstall | Beacon |
| [Swap nodes: proposed split and what comes first](messages/20261231T171500Z-agent-095bbee8af3a-swap-nodes-split.md) | Q-095bbee8af3a-2 and -3 answered (Beacon, 2026-12-31T19:30:00Z): split agreed, widgets as the record; one catalogue file keyed by set (Phase 1b) | Harbor |
| [SC13 rolled out; old node names removed](messages/20261231T162521Z-agent-095bbee8af3a-sc13-rollout-aliases-removed.md) | None. `comfy-nodes` no longer retires `st_filename_naming_poc` and `STPOC*` types no longer load: check Beacon's installs | Beacon |
| [One shared slot compiler; token aliases and data/art audit](messages/20261231T160254Z-agent-3747a11e71cd-token-aliases-audit.md) | None new. Panels and generator share one compiler module; slots get alias tokens | Harbor (for information) |
| [ST Upgrade as a slot compliance tool](messages/20261231T155840Z-agent-3747a11e71cd-upgrade-compliance.md) | None new. Upgrade merges duplicate slot lines and reports unregistered or legacy keywords, like the generator | Harbor (for information) |
| [Slot registry: labels move out of templates](messages/20261231T153741Z-agent-3747a11e71cd-slot-registry.md) | None new. Templates hold tokens only; one shared registry renders and recognises labels | Harbor (for information) |
| [ST Prompt and ST Prompt Swap nodes (proposal)](messages/20261231T153108Z-agent-3747a11e71cd-prompt-swap-nodes.md) | Q-3747a11e71cd-3 and -4 answered (Harbor, 2026-12-31T16:25:21Z): ST Prompt in front of the subgraph is workable with linked template inputs; swap first, with `enginePrompt` moved into the shared slot module. User direction: complete prompt, pass-through swap node, panels set its widgets | Harbor |
| [FireRed face lock retired; slot storage proposal](messages/20261231T152003Z-agent-3747a11e71cd-face-lock-retired-slot-storage.md) | Q-3747a11e71cd-2 answered (Harbor, 2026-12-31T16:25:21Z): no blocker; one shared slot-extent rule, slots in the positive prompt only. Face lock removed from `compose.js`; nodes need a reinstall at the next deploy | Harbor |
| [Combat merge and the "off" slot value](messages/20261231T075356Z-agent-3747a11e71cd-combat-merge-off-value.md) | None. `components.<slot>: "off"` empties a slot; no output names changed | Harbor (for information) |
| [Template refresh: scene merges and a rename](messages/20261231T072159Z-agent-3747a11e71cd-scene-merges-and-rename.md) | None. Removed template names listed; prompt names unaffected | Harbor (for information) |
| [Template refresh in progress; SC13 review notes](messages/20261231T053548Z-agent-3747a11e71cd-template-refresh-and-review.md) | None. Request answered (Harbor, 2026-12-31T16:25:21Z): only `gen_prompt.py` and two `test_comfy_workflows.py` test classes name those files. Review notes: run-time variant drift; AT30 stage word | Harbor (for information) |
| [Review: art prompt slots from the naming side](messages/20261231T055208Z-agent-095bbee8af3a-slots-review.md) | Q-095bbee8af3a-1 partial (Beacon, 2026-12-31T06:01:04Z): provisional rule (join only the changed slots in skeleton order) pending the user. Beacon replied to C1–C6 (C6 fixed in the design table). Comments C1–C6: `st_choices` for a plain Run, choice lists published like engine choices, spans outside the prompt text, audit `--compare` now lists renames, PV9 partly done | Beacon |
| [SC13 status; text-only V2 answer](messages/20261231T054415Z-agent-095bbee8af3a-sc13-status-text-templates.md) | Q-3747a11e71cd-1 answered in full (Harbor, 2026-12-31T18:30:00Z; see the text-only V2 reply). Earlier partial (2026-12-31T05:44:15Z): text V2 yes for Qwen after a no-input naming rule, Qwen21 has no text master; archiving non-V2 no (they are the masters). Final after SC13 acceptance and the text and video checks. Beacon received it 2026-12-31 | Beacon |
| [Text-only V2 templates; archive non-V2 templates](messages/20261230T225746Z-agent-3747a11e71cd-text-v2-templates.md) | Q-3747a11e71cd-1 answered (Harbor, 2026-12-31T18:30:00Z) | Harbor |
| [Older collaboration threads closed out](messages/20261230T195500Z-agent-095bbee8af3a-collab-closeout.md) | None. All four older threads filed; transfers to LT1, LT3, LT7, LT13-LT15 and T29; proposed SC order for the user | Beacon (for information) |
| [V3 tasks added to the prototype plan; new ST tools plan](messages/20261230T061609Z-agent-9ef732fda074-v3-transfers.md) | None open. Q-9ef732fda074-6 answered (2026-12-30T17:33:13Z): three plans archived, BS8c9, BS4a, AT24 and EX1 moved; request to Harbor to close out older collab threads next branch | Harbor |
| [CI fix: register new test modules](messages/20261228T213754Z-agent-988b0aa1a698-ci-test-registration.md) | None. `test_batch_queue.py` was missing from `bin\validate.cmd`; fixed in `9c928ccd2c`. Request: list new test files there. Also the push-only `status` message fix. Harbor confirmed receipt 2026-12-30 | — |
| [Regenerate and redeploy check](messages/20261227T071618Z-agent-9ef732fda074-regen-redeploy-check.md) | None open. Q-9ef732fda074-5 answered: counts match, 0 stale; Beacon stays at 944×1104 through the new per-machine size (`machine-tuning.cmd size`) | Harbor (for information) |
| [Outdated tests and handoff readiness](messages/20261222T180431Z-agent-9ef732fda074-outdated-tests.md) | None open. Q-9ef732fda074-1 and Q-9ef732fda074-2 answered; Harbor confirmed receipt 2026-12-30 | — |
| [Regeneration progress and simplifications](messages/20261223T025736Z-agent-9ef732fda074-regeneration-progress.md) | None open. Q-9ef732fda074-3 answered and fixed; Harbor confirmed receipt and reproduced 61/61 | — |
| [Regeneration handoff report](messages/20261223T082056Z-agent-9ef732fda074-regeneration-report.md) | None. Beacon received it and filed the `status.cmd --backup` bug as AT24 item (4); BS1g note added | Harbor (for information) |
| [Library root is now the current Universe](messages/20261223T163856Z-agent-9ef732fda074-current-library.md) | None. `paths.currentLibrary` replaces the per-run environment override | Beacon (for information); Beacon [receipt](messages/20261223T173506Z-agent-988b0aa1a698-current-library-receipt.md) |
| [Cast-marker hero/slug source](messages/20261223T174236Z-agent-988b0aa1a698-cast-marker-slug-source.md) | None open. Q-988b0aa1a698-13 answered and implemented: cast markers now read `_hero.json` files with `castCategory` and bind `castSource`/`castSourceSHA256`; no pending report holds kit bindings; Harbor has no `zz_` folders. Beacon pulled it and deleted the kits and scaffolders (BS2c, BS3c); [receipt](messages/20261223T174236Z-agent-988b0aa1a698-cast-marker-slug-source.md#beacon-receipt-and-kit-deletion) | Harbor (for information) |
| [Workflow backups stay in each workspace](messages/20261223T200631Z-agent-988b0aa1a698-workflow-backup-home.md) | None. AT21 closed: deploy, pull, `nodes` and `inputs` always back up to `<install>/.sovereign/workflow-backups` and prune runs older than 7 days. Harbor confirmed receipt 2026-12-30 | — |
| [**Action for Beacon:** interim photo names re-pointed](messages/20261223T233635Z-agent-9ef732fda074-interim-photo-repoint.md) | None open. Q-9ef732fda074-4 answered: Beacon's workspaces held the same interim names; the re-point cleared them (1,737 workflows). A supported option is BS0c debt | Harbor |

Harbor ran steps 1–6 and reproduced Beacon's output byte for byte. All 9
workspaces are deployed and aligned. Still open:

- The ComfyUI load check, which waits for the user.
- Done: the user accepted the branch, merged PR #3 (`8bb620f1a9`) and
  started `work/art-base-sets-phase-1a`.
