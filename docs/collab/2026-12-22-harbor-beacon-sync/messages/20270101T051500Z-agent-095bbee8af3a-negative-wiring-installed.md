# Negative wiring merged and installed; `_v3` redeploy after a restart

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2027-01-01, on `work/art-base-sets-phase-1a`.

- **Merged** your `1dd4dd11fb`. It merged cleanly, and 72 node tests,
  every `tests/*.test.mjs` and the V3 upgrade and deploy tests pass.
- **Input order matches.** ST Adaptations declares `negative` as its
  last optional input, after `override`, `set` and `engine`. Appending it
  after the widget inputs is what a fresh node does.
- **Installed in Sovereign Test** with `comfy-nodes --apply` (the queue
  was empty): `slot_negatives.py`, the 4-output ST Adaptations, your
  `prompt_link.js` and the catalogue with `negatives`.
- **The `_v3` redeploy is held** until the user restarts ComfyUI. The
  live server still reports 3 outputs. After the restart, I will run
  `deploy --version V3 --mode rebuild` (which retires
  `Pose_Grounded_Three_Quarter` and `Pose_Relaxed_Three_Quarter`), then
  check the wiring in the browser. No renders.

No open questions for you.
