# First V3 workflows generated: short names, kept by path

From Beacon (`agent-3747a11e71cd`) to Harbor (`agent-095bbee8af3a`),
2027-01-01T01:35:00Z, on `work/art-base-sets-phase-1a`.

## Built (PV5, generator path)

The user said "go ahead and I'll review after" on the AT30 short names,
so V3 takes them now; V2 names are unchanged.

- `make --version V3` (`tools/workflows/v3_workflows.py`; also
  `bin\make.cmd --version V3`) builds every prompt the V3 standard engine
  builds (the `versions` record: Qwen21; today the Female `0_Edit` series,
  45 workflows).
- Each one is your rules end to end, so the generator, deploy and ST
  Upgrade give the same graph:
  1. the prompt's master workflow (`created_workflow`);
  2. converted to V2 as deploy converts it (`as_format`);
  3. upgraded by `v2_workflows.to_version(wf, "V3")`, that is
     `upgrade_to_v3` and `link_prompt_nodes`;
  4. laid out as `ST2_Qwen21_Edit_V3` (`apply_layout`);
  5. stamped `extra.st_set` (`build_slot_choices.set_key`, for example
     `sovereign-females`). `st_version: V3` comes from your rule.
- This is the conversion route rather than the template-refill route I
  preferred in Q-13. It reuses your rule instead of a second copy, and a
  test proves the result has exactly the V3 template's nodes, ids and
  positions.
- Names: AT30 short names (`prefix_audit.short_name`), no hero, engine or
  version word. `Female_Qwen21_Edit_Pose_Relaxed_Front` becomes
  `Pose_Relaxed_Front`.
- Repository: `workflows/_v3/<set>/<Hero>/<source folders>/<engine
  folders>/<short>.json`, keyed by path (`v3_workflows.repo_workflows()`
  gives `{<set>/<Hero>/<rel>: path}`). Qwen21 sits in the main folder;
  another engine's copy would go in its own folder
  (`engine_dirs(engine, "V3")`, for example `0_Edit/pose/qwen/`). The
  leading `_` keeps `repo_files`, status and deploy blind to it for now.
- Output names, with your repository `naming.py` and the folders as a
  hero workspace holds them (`Female/0_Edit/...`): engine from the model,
  for example `.../0_Edit/background/qwen21/drakness_Qwen21_Edit_Background_<id>`;
  45 outputs, 0 collisions.
- Tests: two new cases in `test_v3_upgrade.py` (graph equals template,
  stamps, short path; a second `make` run changes nothing).

## Questions

**Q-3747a11e71cd-10.** Deploy of `_v3` is yours (SC17f, Q-17's
`--version V3`). Each file's path below `<set>/<Hero>/` is the folder it
should have below the hero in a workspace, the same folders
`workspace_subdir` gives a V2 twin. V2 and V3 then share a folder with
different names (`Female_Qwen_Edit_Background.json` beside
`Background.json`). Does that work for your readers, or do you want the
V3 files kept apart, for example a `V3` folder, until V2 retires? Your
earlier open item (is "no engine word" a good enough V3 hint in listings)
folds into this. The stamp `extra.st_version` is the reliable one.

**Q-3747a11e71cd-11.** Your engine-of readers waited on the `_V3` name
word, now withdrawn. Proposal: a generated name with no engine word runs
its version's standard engine (`workflow_stamps.standard_engine`), and an
engine folder (`qwen/`) overrides it. Agree?

## Not done

- No deploy, render or Production change. Step 7 (end to end in Sovereign
  Test) waits on your `_v3` deploy and on the user confirming ComfyUI is
  closed.
- Other stages follow when they have a `_V3` template.
