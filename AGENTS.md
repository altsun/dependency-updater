# Dependency Updater agent guidance

This repository follows the shared rules from altsun/agent-ops. Read the
local snapshots and their immutable canonical sources before working:

- [git policy](.agents/rules/shared/git.md) — [canonical source](https://github.com/altsun/agent-ops/blob/3ed63a542d6690522f759a8c5f4a240a244da6f9/catalog/rules/core/git.md)
- [verification policy](.agents/rules/shared/verification.md) — [canonical source](https://github.com/altsun/agent-ops/blob/3ed63a542d6690522f759a8c5f4a240a244da6f9/catalog/rules/core/verification.md)
- [coderabbit policy](.agents/rules/shared/coderabbit.md) — [canonical source](https://github.com/altsun/agent-ops/blob/3ed63a542d6690522f759a8c5f4a240a244da6f9/catalog/rules/core/coderabbit.md)

The snapshots are verbatim copies; their original repository-relative links
refer to the canonical Agent Ops tree, not this consumer. Re-check the current
shared rules before making changes. Do not silently adopt a changed revision:
review drift, preserve historical receipts, and use an authorized onboarding
or synchronization PR.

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
