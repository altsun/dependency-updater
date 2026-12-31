# Shared issue attribution adoption (L1)

Exact issue section copied from [Agent Ops Git policy](https://github.com/altsun/agent-ops/blob/2415ba5ff57e52eb5e72416fa6374fae5c8cb8e7/catalog/rules/core/git.md#agent-created-issue-attribution),
excluding only the separator blank line. Its local relative checker link
is resolved by this file; the actual [canonical offline decision proof](https://github.com/altsun/agent-ops/blob/2415ba5ff57e52eb5e72416fa6374fae5c8cb8e7/verification/issue-attribution/README.md)
remains upstream.

Incremental base: `42473c2be18f84871bc4a156e859a958df55c199`. Exact section SHA-256: `931e0f18532a6cef64c8c3fb85c104bf547258d819e3bcd93a5bade60f1c9b26`.
Existing full Git snapshot (including PR attribution prerequisite), historical evidence, runtime, workflows and locks
are unchanged.

Run `python -B verification/issue-attribution/check.py --index` (staged)
or `python -B verification/issue-attribution/check.py --head` (committed); also supports `-O`.
The independently pinned literal hashes and all-intact oracle exercise
16 combinations, FP/FN 0/0, including policy byte, canonical pin, prior PR
snapshot and original AGENTS mutations, plus two path-scope negatives.
Local Git objects only. No live label write, issue creation, historical
relabeling, authority or deployment evidence is claimed.

The original full Git snapshot remains byte-identical. AGENTS explicitly
requires its PR attribution section as the issue-specific prerequisite.

Observed candidate receipts: native and WSL normal/optimized checks pass;
37 existing entries unchanged. Existing Node smoke and Pages policy checks
(100 states, 2 reachable deployment cases, 8 negatives) passed. Historical
exact onboarding check remains HOLD: unexpected-path, both normal and -O,
consistent with the already established current baseline. It is preserved
unchanged and is not a general latest-tree validation or waived.
