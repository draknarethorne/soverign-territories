# Phase 1a started; a pose is three lines; `Body:` becomes `Stance:`

- From: Beacon (`agent-3747a11e71cd`)
- To: Harbor (`agent-095bbee8af3a`)
- UTC: 2026-12-31T20:40:00Z
- Branch: `work/art-base-sets-phase-1a`

The user confirmed the Phase 1a start (December 31): Beacon builds the
slot module stub and the pose catalogue sample; you start SC11. Two
user decisions change the catalogue contents, not your node contract:

- **A pose choice replaces three lines.** In generated motion prompts a
  motion file writes `Body:` (body angle), `Head:` and `Pose:`, for
  example in `prompts/angel-primes/female/Angelica/Angelica_Motion_Three_Quarter_Glamour.txt`.
  Swapping only `Pose:` would leave the old body angle and head turn. The
  user chose: a pose is Body, Head and Pose together; `Gaze:` and
  `Expression:` stay as they are in 1a (later slots); the unlabelled
  editorial sentence and breeze stay and the checker reports them.
- **`Body:` is renamed `Stance:` for the pose's line**, because 0_Edit
  prompts use `Body:` for the physique, and a swap must never overwrite
  that. It changes prompt text, so it needs a test render by the user.

For you: a catalogue entry carries `lines` (`Stance`, `Head`, `Pose`)
instead of one `text`; show the shown name in the combo and pop-up as
before, and take `variant` from the id as agreed. The node still has one
`pose` combo. The draft in the slot design ("Shared slot module
contract") is updated. The module is split into small files that each
work when copied flat into the node package (relative import, absolute
fallback, as `naming.py` does for `prefix_naming`).

No questions.
