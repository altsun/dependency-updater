# Dependency Updater agent guidance

This repository follows the shared rules from altsun/agent-ops. Read the
local snapshots and their immutable canonical sources before working:

- [git policy](.agents/rules/shared/git.md) — [canonical source](https://github.com/altsun/agent-ops/blob/3ed63a542d6690522f759a8c5f4a240a244da6f9/catalog/rules/core/git.md)
- [verification policy](.agents/rules/shared/verification.md) — [canonical source](https://github.com/altsun/agent-ops/blob/16f31278cfba635fb4770d369ee252f9edb7d95c/catalog/rules/core/verification.md)
- [coderabbit policy](.agents/rules/shared/coderabbit.md) — [canonical source](https://github.com/altsun/agent-ops/blob/3ed63a542d6690522f759a8c5f4a240a244da6f9/catalog/rules/core/coderabbit.md)

The snapshots are verbatim copies; their original repository-relative links
refer to the canonical Agent Ops tree, not this consumer. Re-check the current
shared rules before making changes. Do not silently adopt a changed revision:
review drift, preserve historical receipts, and use an authorized onboarding
or synchronization PR.

## Reviewer designations

Generated from `catalog/agents.yaml`; edit that source, not this section.
Use the creating agent's stable `agent:<slug>` attribution as the key.

- Default for agents without an entry: `gpt-6.2-astra`.
- `deepseek` (DeepSeek): reviewer model `deepseek-flash`.
- `mana` (Mana): reviewer model `gpt-6.2-astra`.

Source: [Agent Ops reviewer registry](https://github.com/altsun/agent-ops/blob/16f31278cfba635fb4770d369ee252f9edb7d95c/catalog/agents.yaml).

- Preserve unrelated changes and provenance; use normal signed commits and
  PRs, not direct main code pushes, force-pushes, or hook bypasses.
- Classify risk and keep applicable exact-revision evidence, independent
  review, CI and attribution gates fail-closed. Use CodeRabbit only under the
  scoped manual, authorized, no-extra-cost policy.
- Preserve the current browser application and its permission/data boundaries.
  Use isolated synthetic fixtures; never use real user tokens, production
  data, paid APIs, or request deployment without owner-approved scope.
- Existing Pages publication remains unchanged; a docs-only main merge may
  publish public governance files in the existing site artifact. All tracked
  guidance and verification artifacts must contain only public information.
- Run `node test/smoke.mjs`, `node .github/verification/pages-policy.mjs`
  and, for this onboarding receipt, `python -B .github/verification/shared-rule-onboarding.py`
  plus optimized Python (`-O`). Do not treat scoped verification as a general
  security result or grant release authority.

Owner controls merge and deployment, including existing approved auto-CD.

## Shared agent-created issue attribution

When creating an issue, read and apply [the existing PR attribution section](.agents/rules/shared/git.md#agent-created-pull-request-attribution) as the prerequisite referenced by [the shared issue attribution rule](.agents/rules/shared/issue-attribution.md). Apply the prerequisite to the exact issue as directed by the new rule; this does not expand any PR behavior or existing write authority.

Pinned source: [Agent Ops canonical issue attribution](https://github.com/altsun/agent-ops/blob/2415ba5ff57e52eb5e72416fa6374fae5c8cb8e7/catalog/rules/core/git.md#agent-created-issue-attribution). See the [local adoption check](verification/issue-attribution/README.md).

## Shared merge-commit and post-merge governance (Phase 1)

Read and follow [the shared merge and cleanup governance sections](.agents/rules/shared/merge-cleanup-governance.md).
This adoption is limited to merge-commit governance and read-only cleanup
preview. Preserve all real refs and worktrees; **no operational cleanup,
automatic branch deletion, cleanup task, executor or hook installation**.
Phase 2 remains HOLD under Agent Ops #309; overall #288 remains open.
Repository merge settings and protected-branch rules require separate
authorized, verified changes; this file does not make or authorize them.
All existing attribution, verification and independent review rules remain in effect.
The new pinned sections supersede only merge-commit and post-merge cleanup
guidance in the historical full git snapshot. Retain that snapshot and all
other existing rules byte-for-byte; the older cleanup eligibility is not
operational authority in Phase 1.

Pinned canonical sections: [Merge commits](https://github.com/altsun/agent-ops/blob/320b1385ca3cde6140c07b17b60bebab3d491efb/catalog/rules/core/git.md#merge-commits-required)
and [Post-merge cleanup](https://github.com/altsun/agent-ops/blob/320b1385ca3cde6140c07b17b60bebab3d491efb/catalog/rules/core/git.md#post-merge-cleanup).
See the [offline adoption evidence](verification/shared-rule-merge-cleanup-adoption/README.md).
