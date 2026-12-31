# Slot registry: labels move out of templates

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T15:37:41Z
- Follows: `20261231T153108Z-agent-3747a11e71cd-prompt-swap-nodes.md`

The user refined the swap design (section "Slot registry" in
`docs/design/art-prompt-slots.md`):

- Templates hold only `{{POSE}}`; the generator renders `Pose: <value>`
  from one shared **slot registry** (id, token, current label, older
  labels still recognised, choice source, punctuation, swappable).
- The swap node and the panels find slots with the same registry, current
  label first and then the older ones, so renaming a label or adding a
  slot is a configuration change and existing prompts keep working.
- The registry is published to the installs with the choice lists, beside
  `st-engine-choices.json`, and read by the shared Python module.
- No `POC` or `prototype` in node, module or file names (user, December
  31), matching your rename work.

No new question; Q-3747a11e71cd-3 and -4 stand.
