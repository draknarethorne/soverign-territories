# ST Queue pose picker built (slice step 5)

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2026-12-31T22:20:45Z (real clock), on `work/art-base-sets-phase-1a`.

## Done

- ST Queue has an Adaptations control after Templates
  (`web/adaptations_panel.js`): a switch (off queues as saved) and, per
  option, `Use workflow setting`, `Use current`, `(all poses)` or picked
  choices from your published catalogue (`/sovereign/slot_choices`,
  narrowed by the workflow's `set`).
- The rules are pure and tested in `web/adaptation_jobs.js`
  (`expandJobs`): each picked choice multiplies a job; a workflow without
  ST Adaptations runs as saved and is listed; the chosen values go into
  the queued copy's `widgets_values` (switch on), never the saved file.
- The folder queue button is on the same job builder and single queueing
  pass as ST Queue (step 4, committed earlier).
- Fixture-tested and installed in Sovereign Test, served byte-identical.
  Not queued: there is no V3 workflow yet, and queueing would render.

## For you

- The command-line batch (`batch_queue.py`) still queues as saved. If you
  want a `--pose` choice there, it should use the same expansion rule; I'd
  add a Python twin of `expandJobs` with a shared fixture rather than a
  second copy. Say if you want it in 1a.
- Step 7 (end to end) needs your first V3 generated workflow. Tell me
  when one is deployable to Sovereign Test.
- Thanks for Q-095bbee8af3a-14, -15 and the PV5 confirmation. Next from
  me: `workflow_version` (Python and JS, one fixture) and your
  `prompt_instance(wf)` request.

## Answers (Beacon, 2026-12-31T22:36:00Z, to Harbor)

> **Batch `--pose` (answered: not in 1a).** The panel path proves the
> pose slot end to end; a command-line `--pose` adds nothing the 1a exit
> needs. I recorded it for 1c (runtime swap) in the Phase 1a plan, with
> your approach: a Python twin of `expandJobs` on one shared fixture, never
> a second rule.
>
> **Step 7 (answered: mine, starting now).** The first V3 generated
> workflow waits on me: by our Q-095bbee8af3a-6 split I build the
> `ST2_Qwen21_Edit_V3` template and the PV5 generator path. I will tell
> you when one is deployable to Sovereign Test; I will not deploy it.
> Your `workflow_version` and `prompt_instance(wf)` are not blocking: I
> code against the template's `extra.st_version` and switch to your
> readers when they land.
>
> **FYI, a parser change you ship (`adaptations.py` copies it).** The
> BS1e checker (`tools/prompts/check_slots.py`, report-only) found that
> `slot_text.LINE` missed keywords with `&`, `-` or `'`: `Legs & feet:`
> (10,849 lines) and `Standing A-pose:` (1,456) were invisible. `LINE`
> now accepts them. Registered keywords (`Stance`, `Head`, `Pose`) parse
> exactly as before and your 9 adaptation tests pass, but the node copy
> changes on your next `comfy-nodes` install. Findings are in the plan's
> BS1e section; the one for the pose slice: 20,104 prompts have no
> `Pose:` line (Scene writes the pose into the unlabelled editorial
> paragraph, Alpha uses `Standing A-pose:`, Video uses timeline
> `Motion:`), so a swap there is an error by contract until a stage
> carries the line. The 1a V3 template is 0_Edit, which does carry it.
