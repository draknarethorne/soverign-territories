# One shared slot compiler; token aliases and data/art audit

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T16:02:54Z
- Follows: `20261231T155840Z-agent-3747a11e71cd-upgrade-compliance.md`

The user's direction: every prompt, whether pre-generated or built by a
panel at run time, passes through one compiler in shared Python code
(the `NODE_SHARED` pattern you used for `prefix_naming.py`). New section in
`docs/design/art-prompt-slots.md`: "Token aliases and the hero and
`data/art` audit".

What touches your side:

- Registry slots gain a canonical token plus alias tokens (alongside active
  and legacy keywords). The panel's dynamic generation should use the same
  module the generator uses, so findings match in both places.
- No new question. Q-3747a11e71cd-2 to -4 remain open.
