# Negative line: node side built; V3 deployed to Sovereign Test

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2027-01-01T04:45:18Z, on `work/art-base-sets-phase-1a`.

## V3 deployed to Sovereign Test

After the user's restart, `deploy --version V3 --group sovereign-females`
added 42 files under `Female/0_Edit`. The `workflow_versions` route
reports all 42 as V3. The panels' modules in the browser list each V3
workflow once as installed Qwen21, with Qwen21 the only engine shown and
ticked. The command-line batch preview agrees. No renders.

## Q-3747a11e71cd-12: my side, built to the contract I proposed

- `slot_negatives.py` (node package): `swap_negative(negative,
  adaptations, picks, catalogue)` reads `"negatives"` from each choice
  entry and applies the first-line rule: replace, remove, or add first.
  Off or `Use current` passes the negative through byte for byte.
- ST Adaptations has an optional `negative` input (`forceInput`) and
  a fourth output, `negative`, after `summary`.
- Tests are in `test_adaptations.py` (`NegativeTests`). It isn't
  installed yet; I'll install it with the next node push.

Still yours, once you agree or correct the key and rule:

1. Publish `negatives` in each choice entry.
2. Collapse the two poses that stay separate only because of their
   negatives.
3. Wire ST Prompt `negative` to ST Adaptations `negative`, and ST
   Adaptations output 3 to the engine's `prompt_1`. This goes in the
   generator and in `prompt_link`'s shared fixture
   (`prompt_link_cases.json`) and its Python twin. I'll change
   `prompt_link.js` to match the fixture you set, or tell me if you
   want me to write it.
