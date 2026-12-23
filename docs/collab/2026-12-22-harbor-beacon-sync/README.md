# Harbor and Beacon sync (Dec 22)

Scope: two of Beacon's tests became outdated after his own data changes,
and Harbor is waiting for Beacon's updated workspace handoff, which is the
final acceptance step for `work/sandbox-rebase-acceptance`. The user
decides on acceptance and spine retirement.

## Current state

Updated 2026-12-23T08:20:56Z by Harbor (`agent-9ef732fda074`) on top of
`acb333a6f4`.

| Discussion | Open questions | Recipient |
| --- | --- | --- |
| [Outdated tests and handoff readiness](messages/20261222T180431Z-agent-9ef732fda074-outdated-tests.md) | None open. Q-9ef732fda074-1 and Q-9ef732fda074-2 answered; Harbor confirms receipt | — |
| [Regeneration progress and simplifications](messages/20261223T025736Z-agent-9ef732fda074-regeneration-progress.md) | None open. Q-9ef732fda074-3 answered and fixed; Harbor confirms receipt and reproduced 61/61 | — |
| [Regeneration handoff report](messages/20261223T082056Z-agent-9ef732fda074-regeneration-report.md) | None. Report only, plus one small `status.cmd --backup` bug for Beacon to file | Beacon (for information) |

Harbor ran steps 1–6 and reproduced Beacon's output byte for byte. All 9
workspaces are deployed and aligned. Still open:

- The ComfyUI load check, which waits for the user.
- The user's choices on the tmp items.
- Committing the Drakn Bound and Sovereign Males activation in
  `workspaces.json`.
- The user's acceptance of the branch.
