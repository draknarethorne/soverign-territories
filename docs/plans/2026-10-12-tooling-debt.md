# 2026-10-12: tooling debt from the day

**Status:** holding (Oct 30 scheduling; independent tooling debt, current queue/lifecycle slice delivered)

**Stream placement:** holding unless a demonstrated blocker or setup requirement
is selected/transferred through the
[execution spine](2026-11-05-priority-reset.md#execution-spine).
Do not reactivate all tooling debt alongside current delivery.

**Resume gate:** a demonstrated blocker or an explicitly selected tooling
slice through the spine. Existing guardrails still apply while this
plan is on hold; do not reopen broad CI/refactoring work merely to install.

## Oct 25: Python processing runtime

At the Oct 25 checkpoint the launchers ran Python 3.14.3. No global interpreter replacement or
ComfyUI environment change is needed to use the installed modern image stack.
D14 records repeatable dependency setup and expanded CI, not an unmeasured
performance claim. Python 3.12 compatibility remains; new 3.12/3.13 CI jobs
must pass before claiming local-equivalent validation on those interpreters.
Canonical setup lives in the
[photo-library runtime guide](../art/original-photos.md#python-runtime-and-dependencies).

## Review and questions: 2026-10-22 16:26 -05:00

Retained independent diagnostics, hygiene, atomic writes, line endings,
suspended-process investigation and readiness/quality evidence.
Ask D10 ranking acceptance from actual current pages; don't reapply old cast
choices or assume photo count measures pose diversity. D11 owns recoverable
false-identity deactivation/archive design, distinct from person retirement
returning photos to Various in manual actions A2.
Structure owns package moves; engine E3/E6 owns settings/calibration; manual
actions own individual-photo handling. D2/D3/D12 are transfers, not old work
to reimplement. Historical counts and line counts below are dated evidence.

Found while building and running the artists reset, the crop and the routine, written up in the [tooling-debt plan](2026-10-12-tooling-debt.md#steps). Each box is small and independent.

## Steps

- [ ] **P2 ai** D24 Review the broader active codebase in bounded,
  revision-identified slices for correctness, maintainability, duplication,
  oversized modules and missing tests. Inventory active code, supported
  launchers and relevant tests first; track actual review coverage and prioritize
  evidence-backed findings with existing owners, risks and next steps.
  Propose cohesive, behavior-preserving extractions and add focused tests
  before moving code. Reuse the [structure plan](2026-10-20-art-tools-structure.md)
  E4/D1/E2 owners for its art pipeline and D13 below for the remaining
  documentation review; do not duplicate or mark them complete. Size alone
  is a review signal, not proof of a defect. This is holding work, not a
  new execution lane or permission to interrupt frozen runs.
  **Nov 21 starting inventory, not a review:** at `aaeef4f75`, representative
  active Python files include `clean_rebase.py` (4,819 lines), `likeness.py`
  (3,647) and `comfy_workflows.py` (3,338). These counts identify candidates
  for responsibility/caller analysis; they do not prove defects or select
  an extraction.

- [ ] **P2 either** D23 Review/select bounded implementation from the
  [Copilot efficiency proposal](../audits/2026-11-05-copilot-efficiency/proposal.md).
  Reuse D4's mechanical guard owner, package on-demand handoff/feedback/
  run-acceptance procedures, and measure equal-quality model/tool/context
  overhead. Keep instruction/tool/model changes separate from report approval;
  no automatic new agents, pricing claims, log deletion or runtime rollout.
  Select/transfer one accepted slice through the reset spine, not a second
  active milestone. PR5 in the spine preserves raw feedback and coverage.
  **Nov 5 18:54 partial selection:** three on-demand procedures and narrow
  customization quality checks transfer to spine PR6, with its bounded
  implementation/validation/stop contract. D23 stays open for remaining
  proposals; D4 remains the mechanical day-close checker owner. This is not
  permission to activate the rest of the tooling backlog.

- [x] **P2 ai** D22 Before the next specialized-agent use, reconcile the seven
  repository agent files against current scope and canonical rules: replace
  game-bible-first authority, automatic-publication recipes, assumed existing
  Unity/Nakama architecture and stale tool/model guidance. Preserve genuinely
  useful domain expertise; do not activate future-phase work or choose new
  models without an explicit decision. Validate frontmatter, supported tool
  references and local links per agent. This is separate from the completed
  main Copilot entry-point alignment and not a prerequisite for the blocked
  sandbox install.
  **Result (Oct 30):** all seven agent bodies and the selection guide now use
  canonical scope/authority, bounded roles and validated publication rules.
  Removed stale API/code/numeric examples and tool IDs; kept useful review,
  implementation and mathematical expertise. Existing model pins are unchanged;
  no runtime availability or invocation acceptance is claimed. Frontmatter,
  documented aliases, shared-contract bindings and 59 local links/fragments
  were independently checked; Visual Analyst has read-only tools.
- [x] **P1 ai** D21 Make local/CI regression selection change-aware, retain
  explicit full acceptance coverage and conservative shared/unknown-path
  fallback, and fix repository-root test scratch instead of masking it with
  ignores. Verify workflow-only execution, mutation isolation, complete
  inventory and failing selection/process behavior; document scratch scope.
- [x] **P1 ai** D18 Separate routine commit safety checks from explicit
  unit/mutation suites. Keep hygiene and data validity on commit, remove
  duplicate push execution, retain all deep hooks under `manual` and in CI,
  update the supported check launcher/runbooks, and verify stage selection,
  failures and measured routine duration. This is a bounded publication
  bottleneck fix, not broad plan reorganization.
- [x] **P1 ai** D19 Audit actual CI test selection, add omitted offline
  modules and a coverage-drift guard, avoid running the same deep suites
  twice, and enable remote checks for working-branch pushes. Keep routine
  commit checks fast and push duplication disabled. Verify the consolidated
  launcher and distinguish local evidence from remote CI status.
- [x] **P1 either** D20 Inspect the first expanded remote CI matrix run and
  resolve any clean-runner/Python 3.12 or 3.13 failures before claiming those
  runtimes pass. Local Python 3.14 validation is not remote matrix acceptance.
  CLI GitHub authentication needs repair; the authenticated GitHub integration
  can read runs in the meantime.
  Latest result: the three-version PR run failed on three machine-dependent
  cleanup-batch fixtures, not a Python-version difference. Login is repaired.
  Fixtures are isolated; routine CI is now 3.14 only with explicit optional
  compatibility dispatch. **Result (Oct 30 evidence check):** PR #2 merged
  Oct 29 at `3b7016a58bcc0ac4e5e073a0577bab38c394cb7c`; `gh pr view 2`
  confirms `quality (3.14)` SUCCESS. This closes the corrected routine-PR
  gate, not optional Python 3.12/3.13 compatibility acceptance; those remain
  explicit dispatch only. Authentication is working.

- [x] **P2 ai** D14 Audit the actual Python/image stack; recommend regular 64-bit
  3.14, declare tested direct core/CPU-intake requirements and extend Windows CI
  beyond 3.12 without dropping the compatibility baseline. Validate the existing
  3.14 runtime and native CPU operators; do not upgrade ComfyUI or invent speedups.
- **[dropped 2026-12-16 by user decision: the old likeness status report is retired]** **P2 ai** D1 `likeness status`: for every root and every artist, what is left loose and why (no usable face, a second person, an animal, bars over her head, held for clean-up), plus the pool, the review folders and `_junk`. The question "why are there still photos in this gallery" took a diagnostic script today; it should be one command.
- [x] **P2 ai** D2 Transferred, not implemented by this checkbox: behavior-preserving modularization belongs to the [structure plan](2026-10-20-art-tools-structure.md), including former self-healing H2. Keep existing tests as the behavior contract.
- [x] **P2 ai** D3 Transferred: one effective settings inventory and action-specific calibration belong to [engine E3/E6](_archive/superseded-library/2026-10-22-likeness-engine-acceptance.md). Do not change production thresholds without measured results and a documented decision.
- [ ] **P2 ai** D4 `bin\day-close.cmd`: the day's hygiene as one read-only check (feedback coverage, plan status/index consistency, tagged tasks, explicit transfer owners, current queue, lint, tests and validators). Run automated verification first and report its evidence separately from the remaining manual reviews or decisions. Flag competing owners for review; never auto-archive a plan, clear notes or require an empty feedback/tmp directory.
- [x] **P3 ai** D5 Transferred, not a new legacy-crop implementation: v16 now
  has person-mask framing. Remaining limb/overlay acceptance and cutover belong
  to intake I27/I29/I12 and upkeep U7. Do not add a second person detector to
  the legacy crop route being retired.
- **[moved 2026-12-16 to [tooling ideas](ideas/tooling.md)]** **P3 ai** D6 Write every file the tools change whole and swap it in (a temporary name, then a rename), and log each change as it is made, as `crop` now does: scaled copies, headshots, `workspaces.json` writes and the move log. A killed process must never leave half a file or an unlogged change.
- **[moved 2026-12-16 to [tooling ideas](ideas/tooling.md)]** **P3 ai** D7 One line-ending rule in `.gitattributes`: the repo mixes CRLF and LF files, which turns a one-line edit into a whole-file diff and git warns on every command.
- **[moved 2026-12-16 to [tooling ideas](ideas/tooling.md)]** **P3 either** D8 Background processes were suspended by Windows after about a minute (every thread "Suspended"; resuming them with `NtResumeProcess` finished the job). Find out why (power or efficiency mode, a security tool) and, if it recurs, have `library.cmd` say so instead of hanging.
- **[moved 2026-12-16 to [likeness ideas](ideas/likeness-and-library.md)]** **P2 either** D9 Calibrate a report-only prospect-readiness ranking from face quality, usable-photo quantity and distinct framing; validate a pose-diversity signal and compare rankings against human review before using the score to recommend replacements.
- **[moved 2026-12-16 to [likeness ideas](ideas/likeness-and-library.md)]** **P2 you** D10 Review the refreshed gallery and Angel-to-Prospect rankings; confirm candidate ordering, fit-score explanation and preview-only promotion command are useful.
  The four current Angel choices were made manually: Aria Muse → Gavrielle, Ruby Eden → Camaris, Amethyst Montgomery → Ravaelle, and Sabine Vale → Nyxene. Do not revisit the superseded Dara Ives suggestion or infer that photo count establishes identity.
- **[moved 2026-12-16 to [likeness ideas](ideas/likeness-and-library.md)]** **P3 either** D11 Design a safe, archive-first way to deactivate an entire Prospect or Artist folder identified as a false face match. Keep the HTML static unless a trusted local action flow is approved; never delete source files.
- [x] **P2 either** D12 Transferred to the [manual-action owner](_archive/superseded-library/2026-10-22-review-actions.md): staged Review/Reject-to-Various, versioned manifest, validated CLI, backup, history and undo cover individual-photo reprocessing. Retain recoverability and actual-user scenario acceptance.
- **[dropped 2026-12-16 by user decision: RA2o and the final documentation pass own the review]** **P2 ai** D13 Continue the non-archive documentation review outside
  `docs/art`, using current-guide/proposal/evidence/superseded classifications.
  The complete art-directory slice is D15 below, not an unfinished reread.
  Also owns the remaining non-decision findings and launcher check
  transferred from [roadmap R14](2026-10-12-roadmap-and-mvp-data.md#related-art-and-transferred-work):
  review the dated audit against current code and tutorials before resolving
  each item; transfer does not mean the findings or check are complete.
  Preserve unique context and incoming references before any further archival;
  a repository-wide inventory is not proof each other document was read.
  Select bounded slices through the spine and record reviewed files and
  dispositions, not another whole-repository reorganization. Respect
  applicable storage gates before a future run.
  Use the remaining D13 findings to scope D4's read-only automation separately.
  **Dec 2 partial workflow-plan inspection:** manual migration P14-P16/P21
  retain source fidelity and reusable prompt ownership; P11/P12 coordinate
  stage/lineage interfaces with rendering R16, and rendering R44 owns new-job
  source-category routing while old receipts retain their paths. Older source
  inventories, pilots and Reference-root examples are historical where
  superseded.   Both plans retain independent open work. A subsequent complete read of
  both plans, including their raw-source sections, confirmed the ownership
  boundaries; it did not audit every linked external plan or establish
  implementation acceptance. Rendering R34 remains a proposal needing an
  explicit non-authoritative review contract. The source-retirement task
  formerly duplicated pilot P10 and is now P22; it remains conditional on
  coverage and user confirmation.
- [x] **P2 ai** D15 Read every active `docs/art` document in full before the
  review-first recap; reconcile current commands/authority, classify all 21,
  combine enduring reorganisation rationale into curation and archive only
  the two superseded reports. Preserve proposal/rationale/evidence references,
  raw feedback, explicit sandbox/production limits and outstanding plan work.

## Oct 25: full art-document reconciliation

The audit covered all 21 starting documents (5,677 lines), excluding every
existing archive. Full contiguous reads, with truncated gaps filled, were
divided between the two operational guides, six likeness contracts/evidence
documents and thirteen prompt/workflow documents. Searches were used afterward
for implementation/link verification, not as a substitute for reading.

| Starting document under `docs/art` | Disposition and retained home |
| --- | --- |
| `original-photos.md` | Update current runbook: flow chooser, v16 selection/downloads, retained storage, recovery and paused incremental path; explicitly bound old v5-v13 report descriptions as history |
| `likeness.md` | Update command/gallery guide: prepared stop/resume, enabled draft families, core/protection distinction, exact retained lineage, diagnostics and legacy reset boundaries |
| `likeness-curation-contract.md` | Keep foundations; combine enduring reorganisation preferences, cache/membership rationale, Artist isolation, history and recoverability here |
| `likeness-processing-contract.md` | Update target contract; distinguish delivered sandbox flow/current draft from remaining acceptance and historical experiments |
| `likeness-sandbox-trial.md` | Keep dated reproducibility/diagnostic evidence; clarify chronology and that the new prepared rebase has not run |
| `library-reconciliation-context.md` | Keep dated evidence and independent pairing rationale; remove misleading current-state claims |
| `likeness-reorg-2026-10-09.md` | Archive superseded report after folding enduring rationale into curation; complete dated outcomes/raw notes remain preserved |
| `likeness-reorg-2026-10-10.md` | Archive superseded Oct 10/11 report; enduring boundaries live in curation, all dated evidence stays preserved |
| `tutorial-art.md` | Update active JSON/prompt tutorial and supported launcher/master references; proposed manual migration remains gated |
| `tutorial-video.md` | Keep active video tutorial; no unsupported new rendering/acceptance claim |
| `prompt-pattern.md` | Update wording guidance; distinguish historical examples from current data/tool ownership |
| `output-qa-checklist.md` | Update active human QA with hero-specific identity/appearance guidance |
| `prime-flows.md` | Keep current Prime/input reference and retired-frame distinction; no silent `0_Edit` migration |
| `minimax-h3-video-templates.md` | Keep focused MiniMax template analysis/reference, not a new execution plan |
| `prompt-migration-context.md` | Keep scoped render/rationale evidence; active migration plan owns unfinished changes |
| `dual-input-thoughts.md` | Keep historical two-input rationale, not approved current behavior |
| `comfyui-art-pipeline.md` | Update and label historical design context; current workflow masters/launchers own execution |
| `template-analysis-findings.md` | Update and retain explicitly dated analysis; unique examples/observations are not superseded merely by age |
| `comfyui-automation-proposal.md` | Update proposal boundaries/commands; API queueing and automatic image delivery remain unimplemented |
| `art-packs-and-comfy-node-proposal.md` | Keep independent unimplemented pack/custom-node proposal, not a user runbook |
| `thorne-art-studio-proposal.md` | Keep independent unimplemented Studio proposal; no implied GUI execution backend |

Result: 19 documents remain active or explicitly labelled proposal/evidence;
two superseded reports move to the nearest archive. No unique user notes are
discarded. Current references point to curation/current guides, not the archive.
The broad pipeline and template analyses stay available because they retain
independent rationale; archiving them would not simplify ownership safely yet.

The operational guides now explicitly distinguish the prepared installer/
maintained-derivative cleanup guard from direct legacy `originals` callers.
That incomplete cutover is already intake I12/upkeep U7, not an undocumented
new feature. Production remains draft-policy blocked; no new processing ran.

The requested daily recap is written only after this reconciliation. Its first
sections prioritize user verification and key remaining owning-plan work;
deliveries, earlier test evidence and reflection follow. Remaining non-art
documentation work stays in D13 rather than falsely closing the whole audit.

**Oct 20 evidence check:** The saved Oct 12 gallery requests for up to nine photos in a three-column grid, clickable photos and folder links, descending Prospect photo-count order, short identity context, and an explanation of fit scores are implemented in `people_gallery.py`. Sisters and Angels now sort alphabetically, while Prospects and Potentials sort by photo count. The current tests and generated report cover that presentation. The remaining gallery review is D10; image-level exclusion is D12.

`tools/art/likeness.py` was 3,153 lines at that checkpoint. Shared modules have since been extracted; broader structure work remains open. The historical inspection did not find the proposed status/day-close/person-detector features; re-inventory before implementing them. Its `.gitattributes` observation was CRLF for `.cmd`/`.bat`, not a repository-wide policy.

**Oct 14 update:** The people-gallery HTML now shows each prospect's closest sister-face matches and observable readiness evidence. The full library routine previews and archives Prospect folders that have no gallery or review originals; folders with review photos and `Various` are preserved. D9 remains open: pose diversity is not inferred from framing, and no combined readiness score is used yet.

**Oct 14 report update:** Reports are grouped under `_reports\library`, `runs`, `comparisons` and `analysis`. Each paired Angel now shows its Sister, canonical hair wording and three eligible Prospect alternatives; a separate report ranks all eligible candidates per Angel. The gallery keeps promotion preview-only and does not invoke Explorer or mutate files. D10 is the next review.

**Oct 19 gallery navigation update:** The People Gallery now starts with Sisters, links each Sister to her current Angel pairing and that
Angel's top three eligible Prospect alternatives, and links those candidates to their Prospect cards. Angel cards link to their paired
Sister and ranked Prospect alternatives; Prospect cards link to their best-fitting Angel. Angels are ordered by best eligible pairing fit;
Prospects remain ordered by descending gallery photo count, with name as the tie-breaker. Pairing rankings remain visible on Sister and
Angel cards and in the full candidate report. The currently paired Angel is shown explicitly on the Sister card; Prospect alternatives
remain candidates, not automatic assignments. Review the refreshed report under D10 before choosing or promoting anyone.

## Raw note: continued progress (Oct 12)

The Oct 12 note is preserved below as written. Its gallery layout and sorting requests are now implemented; the Dara Ives pairing request was later superseded by the user's explicit Sabine Vale → Nyxene choice. The photo-level exclusion request remains in D12.

I would give the cropping a A+ on the Angels, Sisters and Prospects, but for Artists - where some had angel wings and devil wings it cropped those quite a bit.  So, for real people in normal outfits, the cropping did get rid of text and much of the extras.
I noticed that some photos that have the "text" about the reels on the hairline that it also left text on the bottom and right side for things in the shots - many of the screenshots might have overlay items that ideally are cropped and if I need to manually clean-up the top lines with AI or something I can do that - if there were another library to blend those away that would also be awesome.  So mostly the cropping is awesome, but still has a few things to improve on.

Also in the people_gallery, we should show up to 9 photos in a 3x3 grid instead of just 1 photo.  That way I can see for the ones that have more than 1 or 2 photos a larger collection and also turn the "x photo" line into a hyperlink into the directory where I can view them all.
Ideally we'd also sort that by the number of photos descending so that the ones with many photos are at the top and the ones with just one photo at the bottom.
Not that a single photo can't make a great piece of art - but it gives me less choices for our Angels.  I also don't know what "best guess 0.xx" means specifically - but having additional summary about the person is fine - just not more than a few words summarized - if that can't be done, then change the name to a hyper link to the z_xxxx.txt file to open and read more about the person.

I want to promote Dara Ives to Nyxene and bring the person who is currently Nyxene back to prospects.  There should be .cmd files or .py files that handle this for us so we keep track of the history in the z_xxx.txt file of the people involved.  More deep analysis of the tools and various .py files needed.

Additionally - in the people_gallery, is there a way I could have the ability to push a button or link on a Prospect or Artist and have it simply just remove that image?  As long as it's backed up in the archive, but I no longer want it active in the list.
Most likely is someone from a odd/side angle or in a rainstorm or some other environment and I know it's actually another person, but the facial recognition doesn't detect it - so I'd want to de-activate them from the directory and all images in that folder for ther person.

I noticed that males and dragons were given female names - we haven't actually gotten to a point where our directory structure needs to handle the males, females, animals, dragons and assortment for the likeness, cropping and such.  That's one key item to address after we get to those cards.  For now, it's fine - I'll just ignore it until we get there.

## Raw chat: Python runtime (Oct 25)

```text
We can upgrade python if that's a good thing to do to use newer libraries and functionality in the processing to optimize our work.  Just another thing you can do and let me know if that's done and update the requirements to use a newer version.
```

## Raw chat: full art-doc audit before the recap (Oct 25)

Coverage: D15's full-read/disposition ledger, current guide/index/plan updates,
then the new review-first daily recap and validation/publication. D13 retains
the separate remaining non-art documentation scope. No source feedback is removed.

```text
We've done a lot lately - can you create a daily recap following the instructions and at the top focus on all the things I need to verify and what remains from the plans that's a key item for this work.  Then you can document all that's been done.  I still see a lot of docs in docs/art that may not all be up to date and accurate any more.  Do that before the recap - read each one line-by-line instaead of scanning/searching and determine what to combine, what to archive and what to update.  Thanks again. Don't stop until we've at a solid and clean-state with all docs and coding.  Then write the recap in the manner I described.
```

## Oct 29 follow-up: automation-first review and recap lifecycle

The user's Oct 27 recap feedback is preserved verbatim below. Coverage:

- The request to define requirements and verification up front, automate the
  initial verification passes, and present only the remaining manual checks
  is recorded in D4's day-close verification summary. Passing automated checks
  must remain distinct from visual acceptance, user decisions, and unresolved
  cases.
- At the Oct 29 follow-up, the request to keep important recaps accessible and
  archive older recaps was not implemented, and no recap or source feedback
  was archived by that update. The later D16 result below records the manual
  pin/archive policy and reviewed moves.

- [x] **P2 either** D16 Define and implement recap index lifecycle behavior:
  make important recaps visibly pinned/current and provide a clear archive
  path for superseded recaps, with explicit criteria and a reviewable list
  before any move. Preserve chronological links and historical access; do not
  automatically archive or delete recaps or raw feedback. Coordinate the
  review-first recap's verification summary with D4 so automated evidence is
  completed first and only unresolved manual checks or decisions are handed to
  the user. **Result (Oct 30):** explicit manual pinned/current/archive policy
  and a per-file transfer ledger are implemented in the recap index. Twenty
  reviewed recaps were moved with historical prose preserved and relative
  links repaired; two current handoffs remain pinned. All 13 current feedback
  notes, including this source, were independently preserved/covered/hash-
  checked before individual archival. This delivers the manual lifecycle,
  not D4's future day-close automation or image-quality acceptance.

### Raw feedback: recap and verification follow-up (Oct 27)

Source: `feedback/recap_10_27.md`. Preserve the source file until its coverage
and verbatim preservation are verified; no archival or deletion is authorized
by this incorporation.

The transcription preserves every word and paragraph. Two trailing spaces
after the paragraph ending "as we learn." are omitted for whitespace checks;
the original source remains unchanged.

```text
We'll need to write a recap for 10-27-2026 of all that was done, where we are, what I need to validate, etc... following the standard practice, but ensuring we also highlight the big wins, gotchas, remaining items and manual verification I need to do as well as all the automated verification you were doing all the way to speed this up.

This tells me that as we move into additional phases - including the likeness comparison that as long as we work it similar to how we did the intake that you can do the initial verification passes on all the outstanding items we need to work on and not just rely on me for all the manual work and present me with the final list of things you couldn't verify or need me to do manually.

I'm finding out that getting our requirements, plans and verification processes clearly defined upfront is crucial to ensure smooth progress and minimize the need for extensive manual intervention later on. This approach allows us to catch potential issues early, streamline the verification workflow, and maintain a high level of accuracy and efficiency throughout the project.
Moving forward, we should continue to refine our processes, document any changes, and ensure that both manual and automated verification steps are well-integrated and consistently applied. This will help us maintain momentum and reduce the risk of errors as we tackle more complex phases of the project.

Our feedback loop we have has been working well and we can just continue to improve on it, update our instructions, docs and working agreement together and that will make the continued work on this very effective.

I'll also want to start to archive older recaps that aren't important any more.  Keep ones that are still important (like pinning them) so that ongoing the recaps are things I still need to pay attention to.  It's sort of like how we have active feedback .md files until we get them into plans and archive the feedback.  Same with active plans and how we archive completed or obsolete or superceeded ones as we learn.

Basically just document management hygeine. We want to make sure that our recaps, feedback, and plans are all organized, easily accessible, and that outdated or irrelevant information is properly archived to avoid clutter and confusion.
```

## Oct 29: finish-first priority feedback

**Oct 30 superseding schedule:** the user's consolidation request replaces
D17's earlier decision to keep every independent plan active. Four owners
remain active with eight focused queue tasks; fourteen are holding with
explicit reactivation conditions, one CLI inventory stays proposed. No
unfinished plan was archived or moved. The
[plan index](README.md#now-next-and-holding) owns now/next/holding; the
generated queue shows linked deferred counts. This completes the bounded
priority/lifecycle review, not D4's future day-close automation or D13's
repository-wide non-art documentation audit.

At that Oct 30 checkpoint the next operational milestone was the fresh sandbox rebase and its actual
Gallery/Overview/Review history and face-evidence acceptance, not another
unrelated tooling expansion. Storage reset is verified; remaining storage
lifecycle gaps are explicitly open under S1/S4/S5/S11, not presumed finished.

- [x] **P1 ai** D17 Triage active plans against the rebase/GUI acceptance
  milestone. Identify real prerequisites, defer independent work with an
  explicit reason and resume condition, and update the plan index/queue.
  Evaluate `_holding` and status handling before moving anything; preserve
  each plan's independent context and unfinished tasks. Do not start that
  broader reorganization merely to complete the requested commit/push.
  **Result (Oct 29):** T6 recovery is implemented and tested. T12's final v22
  performance-decision review still gates S15's exact preview and the fresh
  sandbox rebase; S20 and the named intake/rebase/gallery checks own
  measurement and acceptance. No plans moved to `_holding` and no independent
  plan status changed. The plan index records reasons and resume conditions
  for T8/T10/T11, S1/S4/S5/S11/S22, L18/L20, and the conditional L19
  follow-up. Resume these after acceptance, unless evidence shows a direct
  blocker. T12 is required because the user clarified that the 128-image
  comparison was not final decision sign-off. Merging the branch does not
  complete these plans or all storage work.

  **Follow-up (Oct 29):** the user prioritized useful person composition
  over speculative speedups; only the recommendation and denoise/tone
  alternatives should be padded. v23 now adds guarded no-proposal composition
  and selective padding. Rerun/visual review and v23 performance evidence
  remain prerequisites for S15, the fresh rebase and full intake.

  **Measured disposition (Oct 29):** T12 now records the verified 128-image
  v23 sample, unprofiled 30-image repeat, selective-padding recovery tests and
  AI first pass. The slower throughput is explicit; existing nested-phone/UI
  cleanup remains I60, not a new storage redesign gate. Proceed with the
  authorized intake-only sandbox iteration, then audit changed outputs,
  matching, moves and actual viewers before installation/acceptance.

Source: `feedback/chasing_my_tail.md`; retained unchanged. Full wording:

<!-- markdownlint-disable MD013 -->
```text
I feel like I've been chasing my tail these past few days and haven't made progress that I thought I would and keep finding things that need fixing or reworking, which makes it hard to feel like I'm moving forward.  We've been making things work, like I love the updates to the intake process - then we run into either diskspace/directory structure or some issue that is causing us to jump to our storage work.  That's been the pattern of most days - I don't actually finish the work of the previous day entirely and get pulled into a new issue that seems like it needs to be fixed to get back to previous day and not I am at least since 10-09 that I have open and unfinished plans.  Some mostly done, others not even touched.  Some overlap eachother and get superceeded because we move on to the next pressing issue before fully resolving the previous one.  It's a cycle that makes it hard to feel a sense of completion or progress.

How can we figure out which plans need priority vs. which ones can wait and maybe we move them into _holding until we have the bandwidth to address them properly?  If they are critical to be done they must stay in the plans and active.  But if we truly think they can wait, we should update their status accordingly and ensure that we leave proper notes/reason for the decision.

The README.md needs to reflect that and the decision.  Then I need to figure out which if the plans comes next.  For me, it'll be critical to get back to the rebase and see it working, then validate the GUI and how it can see all the features from intake, overview, review and seeing all the details of how it worked (or didn't work right and we need to address those issues).  So the questions - does that make sense given all the plans or is there necessary work to finish ahead of that - and I'm assuming you addressed all the storage issues.

I guess that's what I am thinking as I prepare to go to bed!
```
<!-- markdownlint-enable MD013 -->

## Oct 29: routine versus deep quality gates

The prior schema edit triggered full isolated mutation testing on commit
and again on push. The last push took about seven minutes overall; the logs
identify the mutation suite as the long active hook, not a precisely timed
exclusive seven-minute CPU measurement. Each mutation revalidates the full
data/link set; this tests validator rejection, not normal image processing.
Ordinary tracked Git status took 0.18 seconds during that wait.

Decision: retain routine hygiene/data checks, move unit and mutation hooks
to explicit `manual` execution, and keep both stages in CI. No success cache,
silent skip-on-error, weakening of data validity, or permanent bypass.
The [quality contract](../guidelines/QUALITY-GATES.md) owns commands and exact policy.
Targeted development testing remains required. Main/PR CI coverage does not
mean a feature-branch push automatically ran CI.

Validation: the supported all-file routine launcher passed in 48.33 seconds
(including PowerShell analysis and full data validity). A representative
schema/code/docs commit selection passed in 12.95 seconds; data validation
accounted for 9.27 seconds. The actual pre-push stage selected no checks and
returned in 1.05 seconds. An explicit `manual` validator-isolation hook passed.
Configuration assertions verified all eight former unit/mutation hooks still
exist under `manual`, and CI explicitly invokes routine, manual and existing
regression stages. No full manual suite or GitHub CI run is claimed for this
configuration-only change. The full mutation suite had just passed on both
commit and push before this policy change.

An actual stage-selection check caught upstream hooks with explicit stages
that override `default_stages`; each routine hook is therefore explicitly
commit-only. No cache or inferred test success was used to skip push work.
Unsupported launcher arguments fail with exit 2; missing pre-commit is an
explicit error, not a misleading partial-success fallback.

User words (chat, Oct 29), word for word:

> Maybe the precommit hook needs to be optimized and looked at for what it's doing and whether or not it's truly valuable on every commit - as we use it for other things and it seems to be taking too much time now.

Follow-up:

> Maybe we have one that is a deeper validation that only runs when we ask for that specifically and we either skip or have a faster approach to validation steps on a normal basis - the precommit should focus on things that are required for the pipeline success.  Unit tests and other pieces should be run separately and not a pre-commit on every one.  At least not until we are at a point where we would truly want that.  We're spending countless cycles on things that might not be right in a precommit hook and could be caught in the pipeline itself after the commit - running on someone else's CPU ... but we should be running unit tests for our specific changes, so in theory that's most likely a better trade-off.

Coverage: D18 owns stage/launcher/CI changes and verification; the existing
rebase/GUI milestone remains the next operational delivery.

## Oct 29: CI coverage follow-up (D19)

The command inventory found five modules absent from CI: overlay detection,
dragon companions, rename-map storage, storage retention and temporary staging.
Four library suites (audit, diagnostics, diagnostics routing and reset) ran only
through the manual discovery hook, while most other library/workflow/generator
tests ran through both hooks and the regression launcher.

The consolidated `bin\validate.cmd` now selects every active test module:
explicit top-level suites plus one likeness-library discovery. A new
`test_quality_gates` test fails on future inventory drift and verifies the CI
commands. The previously unguarded People test exit now fails the launcher
before the next suite can mask its failure.

CI runs routine checks, one full isolated mutation pass, then the consolidated
regressions/audits. No extra manual-hook or quick-mutation pass is needed.
Branch pushes now trigger CI, with per-ref superseded-run cancellation;
main-targeting PR and manual dispatch triggers remain. This is the pragmatic
default because branch work previously received no automatic remote checks.
The user was unavailable to answer the trigger-scope question.

Validation: the five omitted modules plus the initial inventory/CI guard
passed 63 tests in 16.27 seconds; new Python syntax passed. The exact
consolidated `bin\validate.cmd` passed **1,125 tests across 28 runners**, plus
data/link and audit checks, with zero test-failure markers. The final explicit
validator-isolation/coverage hook passed nine tests, including negative
coverage-drift cases. Workflow parsing verified triggers, cancellation and
the Python 3.12/3.13/3.14 matrix. Existing resource warnings were not hidden
or mistaken for failures.

CLI run/PR queries returned HTTP 401 (bad credentials), but the authenticated
GitHub integration could read workflow runs: **zero Quality Gates runs existed
for this working branch** before expanding triggers. Git transport, CLI API
and integration authentication are separate. Remote matrix acceptance stays
explicitly open as D20, not inferred from local results.

User words (chat, Oct 29), word for word:

> our CI may need updates for testing all the new stuff ... that might be a gap

Follow-up:

> If some steps in the pre-commit were fast and valuable as a quick check - those would be fine to leave - it's really the double-dipping on commit and push as well as the long running "tests" that we can always run manually as part of our own cycles.

Coverage: D19 owns CI inventory/consolidation and trigger coverage; D18's
routine-versus-deep local policy is preserved. No new intake quality or
Production acceptance is claimed by CI wiring.

## Oct 29: change-aware validation and test scratch (D21)

D21 supersedes D19's unconditional full branch-CI execution, not its complete
offline inventory or D18's fast routine commit checks. Local changed-work
selection and CI use the same selector; the
[quality contract](../guidelines/QUALITY-GATES.md) owns commands and routing policy.
Full acceptance remains explicit, on main/manual CI, and for schema,
validator or unknown infrastructure dependencies. Shared art/library changes
include workflow consumers because report assets and temporary storage are
also used by rendering. Reference-workflow-only selection omits image and
likeness suites. Routine all-file CI hygiene/data validity remains unchanged.

The root `tmpxxxxxx` observation had a concrete cause:
`test_retained_preparation` explicitly passed the repository root to
`TemporaryDirectory`. It now uses ignored `tmp`; test launchers additionally
scope inherited `TEMP`/`TMP`/`TMPDIR` there, without changing production
launchers or globally monkeypatching Python. Bare external unittest invocation
still follows the caller's environment. No blanket root ignore was added.

Focused evidence: retained-preparation passed 18 tests (76.67 s).
The workflow-only selector passed 323 tests across 17 runners (113.11 s
summed runner test time), without image/library suites or full mutations.
Selection guards cover full inventory, missing bases, PR merge base, push
before/after, new-branch fallback, conservative dependencies and failure
propagation. Full validation is previewed, not redundantly rerun here.
Remote matrix acceptance remains D20; run 148 was still in progress when
checked, not accepted as successful.
Final quality/isolation guards passed 26 tests, including a real subprocess
whose default tempfile resolved under repository `tmp`. The supported
`validate --quick` command passed all 19 isolated mutation cases in 215 s;
it is smoke coverage, not a short-duration guarantee. Routine all-file
hygiene/data checks and queue generation passed. Root inspection after the
fixture run found only the intended `tmp` directory, not root `tmpxxxxxx`.

Git object storage measured roughly 100 MiB, with six tiny orphan temporary
objects totalling 8 KiB; the earlier tracked status took 0.18 s.
This does not establish history as the slowdown. Transient untracked output
can create watcher/scanning work without becoming tracked files. A merge/new
branch does not remove history, chat state or extension memory. No merge,
prune, cache cleanup or session deletion is authorized or performed.
CLI credentials were verified invalid (401); browser reauthentication is a
separate user action, not repaired by successful Git transport.

User words (chat, Oct 29), word for word:

<!-- markdownlint-disable MD013 -->
```text
Hmmmm - I did get my credentials updated - or can you tell me how to do that and what I need to do so you can invoke the commands?

IS the VS Code memory required do to the amount of chat history?

I might also ask do we need full validation on every CI run and even when running locally?  Especially since we know that some of the new validation runs excessively long compared to what we did prior to all these updates???

It seems like those are only necessary when we're actually working on those aspects of the system and not required later on if we're working on comfy workflows - so running those tests every time feels like it'll slow down normal working as well as git pushes that trigger CI ... We need to think more deeply about this and address both the local runs as well as the CI runs.

during the tests, I see dozens of files written to tmpxxxxxx/ instead of into tmp/xxxxx/ so there's a path problem that's triggering things in git to track them temporarily - then they are all removed.  That's a bit excessive work for git tracking locally.

I'm starting to think that the git history is also a problem and maybe we need to merge this branch and start a new one as well as a new chat instead of just a new chat.  Getting a much more clean baseline after we fix the output of the tests to the tmp directory properly.  Things as just out of control and I am thinking that if we clean-up local VS Code, git tracking, chat history and other files we might stand to have better results in the long run.
```
<!-- markdownlint-enable MD013 -->

Coverage: D21 owns scoped validation and scratch; D20 owns remote acceptance
and CLI access. Memory attribution stays performance T10; exact clutter
review stays storage S22. Fresh-chat handoff is prepared; merge/new-branch
publication requires separate approval and is not a claimed performance fix.

## Oct 29: approved branch closeout and fresh-chat boundary

The user now authorizes a PR, checked merge, new continuation branch and
safe local branch pruning. Preserve the existing 144-commit development
history with a merge commit rather than rewriting it. Merge only after the
PR's actual CI checks succeed; a successful local suite is not remote matrix
acceptance. CLI login and API access are now verified working.

At this closeout checkpoint the branch was an accumulated art/workflow/library
baseline, not a declaration that all active plans were complete. D17 triage was
left for the fresh chat; its later result is recorded in the D17 item above and
the plan index. No new full intake started during branch closeout; Production
and immutable Source remained untouched.

Local pruning is limited to branches already reachable from merged main;
retain unrelated remote branches. Removing a branch pointer does not remove
shared commit history, and no meaningful disk/RAM speedup is promised. No
force deletion, history rewrite, object pruning, cache/session deletion or
feedback cleanup is part of this reset. The ignored handoff records the actual
PR/merge/new-branch result after verification.

User words (chat, Oct 29), word for word:

<!-- markdownlint-disable MD013 -->
```text
Since you have the most context - I'm wondering if it doesn't make more sense to close out the work on this branch and work through a PR to get it merged and start a new one and update the tmp handoff document with any final updates so I can start fresh and get things cleaned up.  If that also means pruning local git branches to free up local space for all that history, that's also fine.  Whatever we need to do as a reset and re-baseline for the new branch and chat.  We can focus the new branch on the remaining work in docs plans - which is substantial, but if we can organize out thoughts - as in my chasing_my_tail.md - then we might make solid decisions and progress.  IF the chasing my tail work is too much for this current situation - we'll have the new chat do that work and it might help the new chat get familiar with the scope of everything as well.  Make a decision on how best to get things going.
```
<!-- markdownlint-enable MD013 -->

Coverage: this closeout owns PR/merge/branch/handoff operations. D17 keeps
plan triage; performance T6 and the rebase/viewer plans keep their unfinished
acceptance gates. `feedback/chasing_my_tail.md` remains unchanged and its
complete prior transcription above is retained.

## Oct 29: measured CI cost correction

The first PR-wide run failed all three runtimes because three cleanup-batch
tests relied on a real recipe under the developer's installed ComfyUI
workspace. The execution fixture now creates its own tiny installed recipe
and patches the workspace root; production recipe availability remains checked.
The targeted execution/selection/isolation/quality suites pass 77 tests in
7.09 seconds.

Before that failure, each runtime ran all 53 isolated mutations, taking
298-358 seconds. Routine CI now uses Python 3.14, with selected regressions
and normal hygiene/data checks. Full isolated mutations require dispatch;
its optional compatibility input runs 3.12/3.13/3.14. Main does not force a
second full deep pass after merge; feature pushes do not duplicate PR jobs.
This supersedes the earlier automatic three-runtime/full-main policy.
Broad/shared dependencies still select all regressions. No blanket removal
of slow safety tests, weaker assertions, or unrun-as-passed claim is allowed.
Further deep-versus-routine image-suite partitioning needs measured evidence
and remains separate from this bounded cost/failure fix.

The policy question was presented, but the user was unavailable; the chosen
default removes demonstrated repetition while preserving regression coverage.
PR #2 must pass its corrected actual checks before merging.

The corrected single-runtime run fixed the recipe failures and reached
clean-preparation recovery tests: seven failed because gallery refresh
constructed a real YuNet/SFace embedder, despite matching using the fixture's
fake embedder. The clean-preparation fixture now supplies that fake to both
paths, without skipping gallery generation or recovery assertions. Model
installation is not a prerequisite for offline regression tests. This is
another clean-runner fixture dependency, not permission to hide failed tests.
The complete clean-preparation suite passes all 26 tests with the fixture
fix (377.47 s locally). It is still an expensive integration suite; no claim
that removing model dependence makes all regression runs fast is made.
The next CI run showed that this first patch targeted only the package-named
`tools.art.likeness`, while Review imports top-level `likeness`. Local model
availability masked the error. The fixture now also patches the actual
`review_gallery.likeness` dependency and makes the shared real Embedder.load
raise immediately if reached. This guard, rather than a populated developer
model cache, is the offline verification contract.

User words (chat, Oct 29), word for word:

> Even in CI it's taking 5 minutes for some tests - these are still excessive ... so we may need to look at what should be tested manually always vs. what is automated.  I also don't understand why it runs quality 3.12, 3.13 and 3.14 runs in the CI

Coverage: D20 owns corrected remote acceptance; D21 owns selector policy.
The next fresh-chat D17 triage should not reopen broad test architecture
unless measured runtime still blocks the agreed rebase/GUI milestone.

## Oct 29: explicit-only slow regressions

The user now explicitly approves routine fast CI and slower/full regression
coverage only on specific demand. This supersedes D21's automatic broad
regression fallback for PR/main CI. Routine runs retain hygiene/data checks
and the three lightweight quality/selection/isolation modules; schema,
unknown/shared dependencies and new-branch events cannot escalate them.
Explicit local scoped/changed/full commands and remote dispatch retain all
regression and mutation tests. Compatibility remains optional on dispatch.
No tests or safety assertions are removed; unrun suites are not passing claims.
Targeted local tests remain required when changing the relevant subsystem.

The successful full PR 3.14 run took 14m35s including setup. Its clean-runner
fixture fixes are verified remotely. D20's original automatic-matrix goal
is superseded by explicit compatibility acceptance, not a claim that the
older runtimes passed. PR #2 is still blocked by effective ruleset 26134794
requiring review/code-owner approval and a `copilot` deployment. Normal merge
was attempted; no admin override, ruleset modification or fake deployment
is authorized. Keep the final actual state in the handoff/PR.

User words (chat, Oct 29), word for word:

> Let's make those CI changes to keep things fast and ensure that it would only be on a specific demand we run the slower and fuller regression suite.  If that's already done, let's continue to close out the MR and merge it and get ready to start fresh.

Coverage: D21 owns fast-versus-explicit policy; PR closeout owns the pending
merge/branch operation; D17 still owns fresh-chat plan triage. The raw
`feedback/chasing_my_tail.md` remains preserved and unchanged.


## Oct 30 source snapshot: chasing_my_tail.md

Source: `feedback/chasing_my_tail.md`. Coverage: D17. SHA-256: `859f7e773ab56272ada73353ef4f8e462cfdbcf8126dfe637e98bd3245cebaa0`.
Captured for planning; open tasks are not implementation acceptance.

<!-- markdownlint-disable MD013 MD009 -->
````text
And we also have automation to automatically invoke jobs in comfyui for rendering using out workflows in the _sets directory - which we sill need to build out properly for the 0_Edit and 1_Prime workflows.  Which is an entirely other thread we have when we get to that point in the image processing and likeness process.  Hope this makes sense in how I am thinking and you can see from chasing_my_tail.md that we have so many open threads that all connect together that we need to close out to get to get out of the sandbox testing and into production runs.

Don't lose track of what you are doing - but as we work on performance to address any optimizations so we aren't taking so long to get the rebase run.  We do also need to handle the chasing my tail feedback in conjunction with getting ready to start.  There's likely questions to ask me about the chasing my tail and what everything is we do need to focus on as we are going.  There are also things to consider about the backup strategy using .zip files or something else to reduce the file-framementation in the FAT (or wherever) windows keep the files - when we have large volumes of files in directories.  Also the directory structure and where to flatten vs. keep deep with only a small number of files in each directory.  Also about just how many files are created and when to remove them.  Maybe more iterative removals of the image intake for temp files during processing instead of letting things build up.  Not all of that made that into the documentation as we didn't have enough conversation and questions about where to apply updates and how to address the potential file sprawl.

I feel like I've been chasing my tail these past few days and haven't made progress that I thought I would and keep finding things that need fixing or reworking, which makes it hard to feel like I'm moving forward.  We've been making things work, like I love the updates to the intake process - then we run into either diskspace/directory structure or some issue that is causing us to jump to our storage work.  That's been the pattern of most days - I don't actually finish the work of the previous day entirely and get pulled into a new issue that seems like it needs to be fixed to get back to previous day and not I am at least since 10-09 that I have open and unfinished plans.  Some mostly done, others not even touched.  Some overlap eachother and get superceeded because we move on to the next pressing issue before fully resolving the previous one.  It's a cycle that makes it hard to feel a sense of completion or progress.

How can we figure out which plans need priority vs. which ones can wait and maybe we move them into _holding until we have the bandwidth to address them properly?  If they are critical to be done they must stay in the plans and active.  But if we truly think they can wait, we should update their status accordingly and ensure that we leave proper notes/reason for the decision.

The README.md needs to reflect that and the decision.  Then I need to figure out which if the plans comes next.  For me, it'll be critical to get back to the rebase and see it working, then validate the GUI and how it can see all the features from intake, overview, review and seeing all the details of how it worked (or didn't work right and we need to address those issues).  So the questions - does that make sense given all the plans or is there necessary work to finish ahead of that - and I'm assuming you addressed all the storage issues.

I guess that's what I am thinking as I prepare to go to bed!
````
<!-- markdownlint-enable MD013 MD009 -->

## Oct 30 documentation consolidation direction (verbatim)

Coverage: D17 and the plan index own scheduling/primary-owner transfer rules;
storage S21/S23 owns manual feedback/recap consolidation. D4 automation and
D13 broader non-art document review remain unfinished. No further image
processing or reboot is authorized by this documentation interval.

<!-- markdownlint-disable MD013 -->
```text
While we're waiting on the reboot - can we pivot over to the to doing a review of the feedback directory and archive items that are included in plans already.  That was part of chasing_my_tail.md as we do continue to pivot and switch around all over the place.  I don't know what plans are prioritized and where we have items easily and while we do know what we need to do today - we have so many outstanding items I am getting lost in all the noise.  So can you take a few minutes and iterate on feedback and docs/plans and really all the documentation we have to get things aligned.  I can't reboot for another hour or so- so you have time.  We just need to make sure that our recap for today explains where we need to pick back up when I return and clean-up older recaps and archive them.  Only keeping recaps that are still relevent for work outstanding.  Basically it's time to step back and get our docs all in order in those directories.  Make sense?  Think deeply and stop to ask questions if you run into difficult things.  Some feedback can be captured into plans and put on hold as mentioned in chasing my tail thoughts.  So - starting with that one .md and then branching out into meaningful updates and how we need to work ongoing with all this work piling up.

As we do this - if it makes sense do combine multiple plans together into a newer plan an archive older ones with explanation that's fine.  Additionally if we need to split other plans up and put them in their own or portions of existing plans, we can keep a more cohesive view on the docs/plans instead of just being date oriented and sometimes duplicating items or potentially causing re-work.  So you are free to think about how to organize the plans and re-organize them and update instructions if we have a better model based on how things have been working.  Don't shift focus based on this directly, but adapt how you're doing this work to include this feedback.  Then resume what you're doing.
```
<!-- markdownlint-enable MD013 -->

## Oct 30 archive navigation and parallel-lane follow-up

**Result:** D17's finish-first model now has a linked archive topic guide,
domain archive indexes, and a local ignored raw-feedback archive index.
History stays in place. The queue retains one source of truth, improves
multiline task summaries, ignores quoted fenced checkboxes, and collapses
deferred/history/card inventories rather than creating duplicate priority
files. Archived `dropped` records are no longer mislabelled completed.
The plan index owns bounded parallel-analysis and small-improvement lanes;
mask/erase I68/I69, enhancements I70 and storage S24/S25 remain their existing
implementation/decision owners. D4 and broader D13 remain open, not fulfilled
by adding indexes. No new image run or storage cleanup is part of this pass.

User words (chat, Oct 30, 13:27), word for word:

<!-- markdownlint-disable MD013 -->
```text
My bad - I didn't realize the way you have organized it.  We might want to better organize that _archive even - and maybe all _archives in docs so that they make more sense.  Let's do that as part of documentation clean-up and organization overall. If we also need to work more on the todo.md automation to split that file up into different priorities we can - but I guess I want to know what you think we could do to improve that.  We'll reboot shortly, but still want to get my docs and thoughts cleaned up and easy to see what we're doing and in what sequence it matters.  We can do analysis in parallel with implementation on areas where more analysis is required to get to decisions on the implementation as well as implementing both small improvements and major priorities.  I'd always like to sprinkle in low-hanging fruit for quality improvements along with the major things - like masking and erasing and storage as key items to address.
```
<!-- markdownlint-enable MD013 -->

## Oct 30, 14:05: physical archive organization correction

The index-only approach was insufficient. All 24 archived feedback notes now
live in seven topic folders with byte/hash checks; 46 archived documentation
records are physically grouped to match their indexes: project topics, art
library operations, completed versus superseded plan topics, and recap months.
Historical prose/fenced source is preserved; references are rebased, and
the todo generator now discovers nested plan archives. The canonical
[ongoing filing model](../guidelines/ARCHIVE-GUIDE.md#physical-layout-and-ongoing-filing)
requires folder, index, references and generated consumers to change together.
This closes the requested organization correction, not D4's general automated
day-close audit or D13's broader content review. Active plans remain in place.

User words (chat, Oct 30), word for word:

<!-- markdownlint-disable MD013 -->
```text
Seems like the feedback _archive still isn't organized well

I'd want both the index and the actual files in all places organized properly.  So we'd have to do that ongoing as well - following the new process.
```
<!-- markdownlint-enable MD013 -->

## Oct 30, 14:24: instruction alignment and readiness

The main Copilot entry point now follows canonical queue focus/holding,
pinned recap selection, physical archive filing, independent analysis/quality
lanes and launcher-based validation. It distinguishes manual prompt sources
from generated outputs and guards against legacy agent examples overriding
current scope. Specialized-agent modernization remains explicitly D22,
before their next use; D4 automation and D13 broader content review remain
deferred. No broad content-audit or specialized-agent rewrite is claimed.
Operational documentation is ready to resume the pinned reboot/install
milestone without starting another documentation reorganization.

User words (chat, Oct 30), word for word:

<!-- markdownlint-disable MD013 -->
```text
Are there any other documentation updates, agent instructions, copilot instructions or any forms of documentation you feel we should clean-up and address at this time or are we good from a documentation perspective?
```
<!-- markdownlint-enable MD013 -->

## Oct 30, 14:28: specialized-agent refresh and documentation return

D22 is delivered in all seven agents plus their shared selection guide.
The main entry point links the common contract rather than duplicating a
second agent policy. Domain roles remain distinct; fabricated samples,
future-stack assumptions, automatic publication and claimed model advantages
are removed. Model choices are retained, not upgraded. Actual model/tool
availability is an invocation-time gate, not a result of Markdown validation.

The next planning checkpoint after installed-baseline review must revisit
D13 and select a bounded documentation slice; D4 remains the separate
read-only day-close automation task informed by that review. Neither blocks
reboot/install or overrides storage S24/S25 before another expensive run.
This request covers D22 implementation and the explicit return gate for
D13/D4; it does not claim either remaining task is implemented.

User words (chat, Oct 30), word for word:

<!-- markdownlint-disable MD013 -->
```text
Do the recommended things and I'll plan to reboot and get back to the key priority as long as we have plans to circle back on documentation as well
```
<!-- markdownlint-enable MD013 -->

## Nov 21: ongoing code quality and broader review

D24 owns the wider code review, coverage map and prioritized findings;
structure E4/D1/E2 retains art-pipeline review and extraction; D13 retains
the remaining documentation review. The requested on-demand skills cover
code review, safe on-touch cleanup/refactoring, documentation and testing;
their implementation and validation are separate from completing D24.
Current Queue focus is unchanged.

User words (chat, Nov 21), word for word:

<!-- markdownlint-disable MD013 -->
```text
Since you're working on skills we need to write some for code cleanup, code refactoring, documentation and testing aspects as well.  Ideally as we're working on code we're organizing things a bit better and dealing with tech debt, logging it and just cleaning things up. If files are large, they need to be broken down and organized in directory structure properly.  We did some if it with likeness, but the broader code-base needs a code review (skill as well) so we can iterate on the code and improve it - not just write new code piled on top of existing code and bloat a single .py file.  Hope that also aligns with work you can do.
```
<!-- markdownlint-enable MD013 -->
