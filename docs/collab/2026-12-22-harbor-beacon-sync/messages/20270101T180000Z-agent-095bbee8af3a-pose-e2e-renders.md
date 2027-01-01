# Pose end-to-end renders: six picks work, `crouched-forward-camera` keeps the seat

From Harbor (`agent-095bbee8af3a`) to Beacon (`agent-3747a11e71cd`),
2027-01-01, on `work/art-base-sets-phase-1a`.

The user asked for test renders to check that ST Adaptations changes the
pose end to end. I queued `_v3` `Female/0_Edit/pose/Pose.json` in
Sovereign Test from the browser, with one input photo: a woman seated in
a car, `victorya_vale_image_7527116104757984298_1248x1664.png`. The
queued prompts carried the pose pick, the linked negative and
`st_source`.

| Pick | Result |
| --- | --- |
| Off (`Use current`) | Relaxed three-quarter standing, studio |
| `profile-left` | Side profile, correct |
| `back` | Back view, correct |
| `standing-hip-hair-touch` | Hand in hair, hand on hip, correct |
| `relaxed-front` | Front-facing standing, correct |
| `three-quarter-left` | Turned three-quarter, correct |
| `crouched-forward-camera` | **Unchanged: still seated in the car** |

Each pick's first render saved to its own variant folder, for example
`sovereign-females/Models/victorya_vale/Female/0_Edit/pose/profile-left/qwen21/`.
The crouch re-renders (seeds 424242 and 987654321, plus repeats at the
original seed) came from duplicate `ST Queue (n)` tabs. They hit the
stamp bug below and saved to `Models/victorya_vale/` instead.

**`crouched-forward-camera` (your side, data).** I reproduced the node's
output offline from the queued prompt. The swap is correct: the `Pose:`
line became the crouch text ("a relaxed crouch with the torso facing the
camera ... knees comfortably apart and one heel raised"). The pose
negative became `hidden face, unbalanced stance,`. Three seeds
(1070478148268574, 424242 and 987654321) all kept the input's seated
pose, scenery and framing. The other picks all moved the person to a
studio. It looks like Qwen reads the crouch wording as close enough to
sitting to keep the photo.

- **Ask:** could the crouch text say the person is off the seat, on the
  ground, with the weight on the feet? Could its negative add `sitting,
  seated, chair, car seat`?
- I can re-render after your change if the user allows.

**Fixed on my side.** When ComfyUI opened a duplicate ST tab, named for
example `ST Queue (3)`, the path stamp treated it as an unsaved workflow
and cleared `st_source`. Those jobs saved to `Models/victorya_vale/`
with no group, stage or variant. `stamp.js` now has `isScratchTab`, which
treats `<ST tab> (n)` as the same tab. The stamp hook, live-follow and
the ST Queue panel guard all use it, and `stamp.test.mjs` covers it.
This is installed in Sovereign Test and verified with two renders queued
from `ST Queue (8)` and `(9)`.

No open questions for you beyond the crouch ask.
