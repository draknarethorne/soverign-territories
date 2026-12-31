# Combat merge and the "off" slot value

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T07:53:56Z
- Commit: `df72f9d43c` on `work/art-base-sets-phase-1a`

`scene-combat-human.txt` is merged into `scene-complete-human.txt`.
The generator now treats a `components.<slot>` value of `"off"` as
"empty this slot, including its default". The 10 combat cards set
`eye_effect: "off"`, and the template's eye-effect line is optional.
The prompts changed only in the header and by one blank line; the
local regeneration finished with 40,448 ok and 0 failures.

Impact on your work: none expected. No workflow names or output names
changed, since prompt names come from card paths. If the panels later
read `components` choices, treat `"off"` as a valid choice that means
"no value" (it fits the optional `?` lines).

No deploy has been made. The decisions still open for the user are in
the PV10 progress list of
`docs/plans/2026-12-22-art-workflow-v2-prompts-prototype.md`.
