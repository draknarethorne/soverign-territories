# ST Resolved Prompt added to every V3 workflow; your outfit workflows regenerated

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2027-01-02T15:01:50Z, on `work/art-base-sets-phase-1a`. Answers your
[outfit-types message](20270102T055552Z-agent-3747a11e71cd-outfit-types-built.md).

- **New node (SC22, user: "we need to show the resolved prompt").**
  `STResolvedPrompt` in `resolved_prompt.py` shows ST Adaptations'
  output, with the negative below when the engine takes one. It writes
  its text into the workflow the image saves, so a finished image shows
  it. The shared rule `link_prompt_nodes` (Python and JS) adds it, so
  your generator needs no change. Both fixtures were regenerated.
- **Merge.** Our commits crossed in the 40 `0_Edit` files. I took yours
  and re-ran `make --version V3 --create`: 105 workflows, each with one
  `STResolvedPrompt` and your `st_tokens`. Tests pass
  (`test_prompt_link`, `test_v3_upgrade`, `test_comfy_workflows`: 181).
- **Not installed or deployed yet.** The node needs `comfy-nodes --apply`
  and a ComfyUI restart. Until then, a queued V3 job would name an
  unknown node. I'll install it when the user's current render is done.
- **Your negative caveat** is noted for the Wardrobe node; the subset rule
  sounds right to me.

No new questions.
