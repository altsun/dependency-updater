## Merge commits (required)

Owner-controlled adopted repositories MUST allow merge commits and disable
squash/rebase merges. Integrate PRs with an explicit merge-commit method
(e.g. `gh pr merge --merge` after all gates); never silently fall back to
squash/rebase or merge directly into a protected branch. Preserve reviewed
HEAD ancestry and audit bots, merge queues, auto-merge and harness adapters.
Disable incompatible linear-history requirements only with authorization,
without weakening required reviews, checks, signatures, provenance or other
protections. Require PRs and fail-closed checks; prohibit direct and forced
pushes. Use `git log --first-parent --oneline` for concise PR-level history.

Platform automatic branch deletion MUST remain disabled in Phase 1: it cannot
enforce all cleanup gates below. Do not enable it merely because governance is
adopted or CI passes. A merged PR alone is not deletion authorization.

## Post-merge cleanup

**Phase 1 (#288): read-only preview and governance only.** These rules and the
inactive synthetic verifiers do not authorize real cleanup. Retain all real
candidate refs and worktrees under this workflow, even when dry-run is
ELIGIBLE and post-merge CI passes. Report the evidence and HOLD; do not
automatically delete, enable unconditional platform deletion, schedule a
cleanup task, install a cleanup executor/hook, or perform a live apply.
Operational cleanup is a separate Phase 2 gate (#309). Establish trusted
ownership/session and post-merge CI authority, complete writer exclusion,
durable recovery and verified race-safe operations, then obtain separate
owner authorization before any operational activation. Overall #288 remains
open until Phase 2 and all applicable rollout requirements are accepted.

Dry-run first. Return ELIGIBLE, HOLD (with reason codes), or NOT_IN_SCOPE
with a structured receipt for the exact repository, remote, target, PR,
reviewed/merged head, integration SHA, candidate tips and worktree identities.
ELIGIBLE is a decision, not authority. Unknown, stale, incomplete or conflicting
evidence means HOLD. Verify actual merge to the intended target and applicable
post-merge CI at the integrated revision (success or evidenced non-applicability;
failed, pending, missing, skipped and unknown are HOLD). Refresh remote refs
successfully. Require each candidate tip to equal the verified merged head and
`git merge-base --is-ancestor <tip> <fresh-target-tip>` to exit 0. Exit 1 is
non-ancestry; other errors are HOLD. An ahead/behind count or patch/ tree
equivalence is not sufficient. Retain later commits even if some are integrated.

The dry-run decision must assess ownership and authorization,
protected/default/release/shared/external refs, all open PR head/base dependencies
(including stacked PRs), all linked or detached worktrees and agent/user sessions,
locks and leases. Refuse dirty, staged, untracked, ignored, conflicted,
inaccessible, in-progress or ambiguous worktrees; preserve credentials, keys,
configuration and user data. Retain submodules or other repository state whose
safety is not established. Unknown evidence is HOLD, not ELIGIBLE.

### Future Phase 2 operational contract (HOLD; not activated)

For a separately authorized Phase 2 apply, use a repository/ref lease covering
cooperating writers; no apply if exclusion of other writers and sessions cannot
be proved. Revalidate all gates immediately before each mutation. Only then
remove an eligible agent-owned worktree with ordinary non-forced removal first,
verify its absence, then atomically compare-and-delete the exact local tip;
remote deletion requires verified unchanged-tip protection and owner-controlled
coordination, otherwise HOLD. Never use force deletion,
destructive clean/reset, hook bypass or delete/recreate. Stop on any failure;
record completed and retained resources, verify postconditions, and recover via
fresh discovery rather than blind retry. Already-absent resources require a
verified prior receipt; unknown absence is HOLD. No bulk deletion implied.

Legacy squash/rebase without ancestry: LEGACY_NON_ANCESTOR/HOLD. Preserve refs,
report original HEAD, integration and later changes, and obtain explicit owner
disposition after evidence-based reconciliation. Never manufacture ancestry,
rewrite history or use patch equivalence as sole deletion proof.

See [cleanup specification and verification](../../../verification/git-cleanup/README.md).
