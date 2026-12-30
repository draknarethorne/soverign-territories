# MW Angels, Dec 5: blocked preview (baseline)

| Field | Value |
| --- | --- |
| Universe | `mw-angels-20261205-01` (preserved; do not reuse) |
| Input | `B:\Most Wanted Backups\Most Wanted 2026-12-05 Angels`: 910 photos in 20 folders |
| Code | `51e69dd21`, before trusted auto-protection |
| Outcome | Preview 10,975 s; apply exited 1 after 1 s: publication blocked by 3 lost cores |
| Compared with | [MW Angels, Dec 6: trusted auto-protection](2026-12-06-mw-angels-auto-protection.md) |

This is run evidence for the
[current state](../../design/likeness-processing.md). It answers handoff
gaps A1 and A2 against this run's preview receipt. The text was moved
unchanged from the current-state document on Dec 7.

## A1: trusted assessment traced on Harbor, Dec 6

This answers A1 and A2 from the
[current-state handoff](../../handoffs/_archive/completed/2026-12-05-likeness-current-state-analysis/README.md).
No likeness writer was running when resumed. The only Python processes
were the unrelated port-18791 viewer server and its child (PIDs 9948 and
32152). Branch `work/sandbox-rebase-acceptance`, full revision above, and
the two pre-existing handoff changes matched the handoff. No run, reset,
source move, Production change, commit or push was performed.

### Evidence and interpretation

The worked example is the preserved **preview**, not installed membership:

- Root: `B:\Sovereign Territories Universes\mw-angels-20261205-01\Sovereign Territories Sandbox\Working`.
- Receipt: `_reports\runs\normal-rebase-mw-angels-20261205-01-preview.json`;
  SHA-256 `a3eccb7ea1526a88f968c8bc332adadbd7f52222b17d92ce83b5809ceca9f37f`.
- Console evidence: the Universe's `preview-console.log` lines 1839-1951
  and `apply-console.log` line 3. Apply stopped before recomputing the plan:
  "trusted source assessment blocks publication; resolve the preview before apply".
- Receipt bindings for `named_intake.py`, `normal_admission.py` and
  `normal_rebase.py` match the current file hashes. The receipt binds policy
  SHA-256 `3cd43105431ce740ae02e8277c2ec809d466001f1fd0f1150dc0a81141ef886b`
  and configuration SHA-256
  `c1e2ab6e4f881a3b6bf905731109231f886a3a808999959335726399f2aa3e3c`.
- LEAN, fresh source release, trusted named intake, reconsider holds,
  disposable no-backup, machine-default four preparation workers.
  All trusted references are non-cast despite "Angels" in the input label.

Receipt paths below mean JSON fields under `plan`. The top-level
`candidateCount` in that plan is **3 ordinary admission candidates**, not
the trusted population. There are 910 physical/canonical input rows,
907 trusted assessments, and 19 trusted reference folders. Katia Duvanti's
two usable photos cannot form a new identity; three physical photos enter
the unformed/ordinary cohort. The frozen admission snapshots contain 868
reference IDs. They are not a saved first-pass assessment trace.


The code trace for these steps is in the current state's
[trusted assessment in code](../../design/likeness-processing.md#trusted-assessment-in-code).

### The three lost cores

`initialTrustedCoreContinuity` proves all three were supported core voters
in iteration 1. Their stored `priorAssessment` then records a clear rival
release; final assessment supports home again through the orange exception,
but converts it to hold because joint restoration has not succeeded.
They remain in the blocked preview's provisional source placements;
"lost" means **lost voting continuity**, not deleted original files.

| Stable ID (prefix `photo:`) | Home | Prior release: home / rival | Final: home / rival | Rival |
| --- | --- | --- | --- | --- |
| `image_7518035165761508076` | Adrianna Cruz | 0.193374 / 0.302419 | 0.180203 / 0.296109 | Amara Cross |
| `image_7518040212685416625` | Petra Cole | 0.238776 / 0.315084 | 0.180465 / 0.285102 | Zara Lane |
| `shot_20261019151956` | Angelica Vale | 0.217639 / 0.311544 | 0.212543 / 0.289712 | Petra Cole |

The **prior**, yellow rival scores were decisive under today's lower-category
rule. The **final** rivals are orange, so today's trusted-orange exception
can support home even with a higher rival score. These are changing reference
sets, not contradictory measurements against one frozen reference.
The handoff's rounded final scores must not be read as the evidence used
at the earlier rival-release step.

All three final reasons are:
"reassessment supports the source, but restoring its vote requires a new joint assessment".
Neither prior-release scores nor final scores are their initial scores.
The first-pass trace was not persisted in this receipt.

### All 30 continuity conflicts

The continuity set contains **779 initially supported core voters**:
756 remain supported, 20 become validated rival releases, 3 become lost
holds, and none becomes a validated close-rival Review release.
Its **30 conflicts are 27 supported voters plus the same 3 lost holds**.
The existing `trusted_core_conflict_blockers` helper returns **no conflict
blockers** for these 30 saved assessments: each has bound, finite home/rival
scores, a valid independent reference version and a reason, without
unavailable-rival evidence. The three lost IDs, not "30 conflicts" alone,
cause the initial continuity block.

There are 33 conflict markers across all 907 assessments. Three are not
initially supported core IDs and are therefore outside this continuity set:
`photo:image_7514749842486961965` (Dara Ives),
`photo:image_7519426965704328469` (Zara Lane),
`photo:image_7519428807371492374` (Nadia Lora).

The table reads **saved conflict evidence**, which can come from different
assessment steps. It is not a first-pass or new single-assessment score table.
ID prefix is `photo:`; all homes/rivals are Models except Lora Cross
(Prospects) and Freya Hadley (Potentials). `O` means orange-exception conflict
(21); `I` initial-voter close-rival exception (4); `R` protected recheck (5).

| ID | Home | Home score | Highest rival | Rival score | Final / origin |
| --- | --- | ---: | --- | ---: | --- |
| `image_7513772929200646304` | Nadia Lora | 0.204587 | Zara Lane | 0.297796 | supported / O |
| `image_7513773171379920362` | Petra Cole | 0.414695 | Angelica Vale | 0.417128 | supported / R |
| `image_7514747025464870260` | Victoria Belzar | 0.237683 | Adrianna Cruz | 0.252939 | supported / O |
| `image_7514747077841607283` | Victoria Belzar | 0.204880 | Adrianna Cruz | 0.275774 | supported / O |
| `image_7514747103296364524` | Victoria Belzar | 0.199477 | Freya Hadley | 0.213548 | supported / O |
| `image_7514747147293822176` | Victoria Belzar | 0.152185 | Nadia Lora | 0.201006 | supported / O |
| `image_7514747472997285854` | Victoria Belzar | 0.229690 | Adrianna Cruz | 0.259421 | supported / O |
| `image_7515814156164099038` | Anya Sloane | 0.210827 | Angelica Vale | 0.235048 | supported / O |
| `image_7515816100888255373` | Anya Sloane | 0.167108 | Freya Hadley | 0.224812 | supported / O |
| `image_7518035165761508076` | Adrianna Cruz | 0.180203 | Amara Cross | 0.296109 | lost hold / O |
| `image_7518035268659229195` | Adrianna Cruz | 0.216086 | Amara Cross | 0.270207 | supported / O |
| `image_7518039828981157789` | Amara Cross | 0.414031 | Lora Cross | 0.411875 | supported / I |
| `image_7518040212685416625` | Petra Cole | 0.180465 | Zara Lane | 0.285102 | lost hold / O |
| `image_7518040233154233670` | Petra Cole | 0.165852 | Amara Cross | 0.179139 | supported / O |
| `image_7518040364541922309` | Jacinta Alden | 0.337643 | Angelica Vale | 0.342237 | supported / R |
| `image_7519425643086396415` | Angelica Vale | 0.441586 | Freya Hadley | 0.447937 | supported / R |
| `image_7519426087703934827` | Amara Cross | 0.179645 | Victoria Belzar | 0.259836 | supported / O |
| `image_7519427049366195914` | Lora Cross | 0.193193 | Amara Cross | 0.250316 | supported / O |
| `image_7519427447736813008` | Nadia Lora | 0.385673 | Amara Cross | 0.377604 | supported / I |
| `image_7519427488045641097` | Nadia Lora | 0.582470 | Zara Lane | 0.578758 | supported / I |
| `image_7519428930213308146` | Petra Cole | 0.175493 | Fia Hadley | 0.275693 | supported / O |
| `image_7519493709985137449` | Adrianna Cruz | 0.336182 | Amara Cross | 0.337662 | supported / R |
| `image_7521325143124223785` | Valentina Rivers | 0.200374 | Adrianna Cruz | 0.236757 | supported / O |
| `image_7521603402159303333` | Eva Emily | 0.385064 | Jacinta Alden | 0.381779 | supported / I |
| `shot_20261010125220` | Zara Lane | 0.163200 | Nadia Lora | 0.167962 | supported / O |
| `shot_20261019151652` | Angelica Vale | 0.303417 | Freya Hadley | 0.309168 | supported / R |
| `shot_20261019151956` | Angelica Vale | 0.212543 | Petra Cole | 0.289712 | lost hold / O |
| `shot_20261019152223` | Petra Cole | 0.237656 | Jacinta Alden | 0.283053 | supported / O |
| `shot_20261019152248` | Petra Cole | 0.186662 | Jacinta Alden | 0.282396 | supported / O |
| `shot_20261022153105` | Zara Lane | 0.216808 | Jacinta Alden | 0.213426 | supported / O |

### Counts, diagnostic loops and the 8,646 seconds

The console's "comparison" counter increments once per `assess(candidate)`
invocation, not once per candidate/rival cosine or inner matching round
([`named_intake.py:2117`](../../../tools/art/likeness_library/named_intake.py#L2117)).
Last printed start is 11,000; reporting occurs every 100 calls, so the first
assessment used **11,000-11,099 calls**, not an exact recorded total.
The receipt does not retain its iteration trace or restoration attempt
counter. Its exact withdrawal-round count cannot be recovered from the
saved final results. `matchingRounds` describes ordinary two-round admission,
not these rounds.

Work grows through repeated whole-reference rebuilding, surviving-voter
rounds, rejected-candidate retries and all-voter joint trials. Withdrawal
has at most N rejecting rounds for N candidates; restoration has at most
N successful additions but can retry many rejected candidates after each
success. A trial also assesses all surviving voters. Calling all this
"quadratic" is incomplete: worst-case assessment calls can be cubic in N
before reference rebuilding and scoring costs.

**Correction to the handoff's phase interpretation:** MW Angels' initial
assessment was already blocked. The composer then called
[`preview_joint_regrouping`](../../../tools/art/likeness_library/normal_rebase.py#L3630),
which runs pooled grouping, supported-reference regrouping, stabilization,
joint vote restoration, dispositions and named-seed qualification
([`named_intake.py:2045`](../../../tools/art/likeness_library/named_intake.py#L2045)).
The **post-settle trusted assessment did not run**: its condition requires
`not assessment_blocked`
([`normal_rebase.py:3947`](../../../tools/art/likeness_library/normal_rebase.py#L3947));
there is no `trustedFinalSourceAssessment` field in this receipt.

The preserved deep diagnostic gives additional, separate counts:

| Diagnostic evidence | Saved result |
| --- | --- |
| Supported-reference first diagnostic | 756 starting supported candidates; seven withdrawal iterations with 756, 705, 692, 686, 681, 677, 674 trace rows (4,871 total) |
| Stabilization | Two passes: 756 supported before / 70 withdrawn, then 686 before / 0 withdrawn; second pass has 686 trace rows |
| Diagnostic joint restoration | 27 trial previews, 9 restored votes, 283 skipped named-margin checks; final supported set has 695 photos |

The first diagnostic trace is also the first stabilization pass, so those
4,871 rows must not be counted twice. The diagnostic does restore Adrianna's
lost photo in its conditional result, but does not repair the original
blocked plan or authorize publication. Its trial/restored counts are **not**
the initial `assess_trusted_sources` restoration counts.

`bounded-two-round-admission` = **8,645.993323 s** includes this deep
diagnostic and other admission work. Its timer starts at
[`normal_rebase.py:3478`](../../../tools/art/likeness_library/normal_rebase.py#L3478)
and ends at
[`normal_rebase.py:4201`](../../../tools/art/likeness_library/normal_rebase.py#L4201),
subtracting settlement time. There is no diagnostic-only timer, so its
exact share cannot be claimed. Measurement plus first trusted assessment
took 1,309.244320 s; settlement took 0.022479 s, moved/released zero photos
and recorded 108 flags. The 8,646 s is not evidence of 8,646 s spent in the
ordinary two-round matcher or the post-settle assessment.

## A2: selected protection and a single assessment on these inputs

This is a **counterfactual from preserved evidence**, not an implemented
policy, new preview or measured speedup. The
[Dec 2 contract](../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
selects initial independent green/yellow/orange protection regardless of
voting, qualified orange votes, preserved valid cores, and nonmoving later
audit. Reference reliability/selection and convincing conflicts remain
user decisions.

| Same MW Angels evidence | Selected rule / single-assessment consequence |
| --- | --- |
| 779 initially supported core voters | All meet at least the current orange floor through today's support branches. With the **same initial references and band boundaries**, these are 779 confirmed candidates for durable trusted-photo protection, not just a run-local supported override. Further initially orange-or-better nonvoters may qualify too; their initial scores are not all saved, so 779 is a lower bound, not the complete count. |
| Three lost core IDs | All were initially supported voters. Under that same-reference counterfactual their initial protection persists, and removing later withdrawal/joint restoration removes this specific lost-continuity transition. Later rivals remain audit evidence; they cannot unlock or move these photos. This is not proof that a newly selected representative will give identical initial scores. |
| 20 later rival releases from the initial 779 | Initial protection also prevents these automatic later releases, not only the three failures. This is an intended behavioral difference; parity must not silently require all legacy cross-identity placements. |
| 30 continuity conflicts | Preserve competing evidence. Protection need not grant voting authority to a convincing-conflict nonvoter. All 30 existing conflict records are displayable; neither discarding them nor clearing the publication flag is the fix. Which would conflict under a new fixed reference cannot be inferred from their later scores. |
| 907 initial trusted candidates | One independent assessment per candidate means 907 assessment invocations, rather than 11,000-11,099: at least **91.75% fewer calls in this assessment stage**. This is arithmetic, not a runtime benchmark or a count of individual rival dot products. |
| Duplicate exclusion | Keep today's ID, original-byte and prepared-byte exclusion on every candidate comparison. "Single leave-one-out" changes repetition/reference evolution, not a missing self-exclusion feature. |
| Reference voting | Freeze the selected independent starting reference for scoring, then separately record qualified voters. Do not silently substitute protected photos or Review/nonvoters into a rebuilt home/rival reference. Merely stopping after today's first iteration would preserve an all-eligible-anchor reference, not complete the selected reliable-representative design. |
| Identity protection | `namedIntake` preserves the name but is not `person.protected`. Today's non-cast identity defaults are unprotected. The user subsequently selected immediate identity protection on trusted-folder binding and no automatic group merges; see the contract's Dec 6 refinement. This is not implemented, and qualifying growth remains separate. |
| 8,646-second phase | Removing these three lost transitions could avoid this particular lost-core diagnostic trigger. Other blockers can still require a block/diagnostic. No saved evidence proves a new admission duration or a fully publishable plan. |

The existing preview does **not** persist the first assessment trace or raw
embedding cache: the requested `_likeness\general\cache.json` was not written,
and no cache JSON exists in this Universe. `freshMeasurementProof` retains
the centering mean and measurement digest, not the measurement vectors.
Consequently, exact new first-pass scores, all newly protected nonvoters,
new conflict/vote totals and complete new placements cannot be calculated
from this receipt alone. No inference, Universe rerun or reset was started
to fill that gap. These are an explicit future proof gate, not fabricated
same-input results.


**Characterization validation:** eight existing focused tests passed on
Harbor (`python -B -m unittest`, `.venv-processing\Scripts\python.exe`,
`bin\_test-env.cmd` sets ignored repo `tmp` for test output), exit 0:
withdrawal trace, initial clear-rival release, initial orange conflict,
successful joint restoration, failed joint restoration, prepared-content
exclusion, missing independent home, and unusable conflict blocking.
This validates today's characterized mechanisms, not the future rule,
MW Angels publication, new timing, browser behavior or human identity truth.
The analysis changed no runtime code. The subsequent user discussion selected
the immediate identity-lock and durable photo-lock refinement now recorded
in the [contract](../../art/likeness-processing-contract.md#latest-precedence-and-ownership)
and [future state](../../design/likeness-processing-future-state.md#2-assess-trust-protection-and-voting-independently).
Subsequent reference/representative/Held selections and the user's final
category-gate clarification live in those canonical target documents.
The discussion stops short of inventing further placement exceptions:
remaining calibration needs authorized evidence. No code proposal or new
run is authorized yet.
