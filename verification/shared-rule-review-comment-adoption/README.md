# Shared review-comment format adoption

Risk L1 policy identity only; no runtime, UI, CI, scanner, review permission or merge authority change. Consumer altsun/dependency-updater default main exact base `6967cf2ee8aeaff863b6e9312798314fd176aa2b`; prior Agent Ops source `3ed815ae3d55aa405935b203e47987bc19ad6eda`, verification blob `046dd48a645793299cc22b12fe3aa70aaf0835be`; new Agent Ops #180 merged Verified exact source `c8e697af74d986270fa21459c13625dc611b605c`, tree `93a6dff310f5973224a4dfe078a51f4d884c9328`, verification blob `208ee89e89538c47176f032c5b108a4cda7c667a`; exact canonical main run 52471397197 succeeded (four applicable jobs; PR-only OSV fixture not applicable on main). The previous snapshot matches the old canonical blob. Replace only its full verification-rule URL in AGENTS.md and copy exact new rule bytes. Other rule pins, notices, historical evidence, workflows and application files are unchanged. No tracked .agentops.yaml or .agentops.lock.json exists on the observed consumer root; do not fabricate new managed locks.

The existing bounded adoption verifier pattern is reused in this new versioned receipt, preserving previous receipts. The independent literal expected oracle admits only all six valid provenance axes; exercise 64 worlds, one reachable positive, compare FP/FN and run reason-specific controls on missing path, historical evidence modification, old agent drift, stale/wrong verification pin, unrelated guidance and other-rule pin, old/new/stale snapshot. Verify actual staged or candidate blob bytes, exact diff path set and regular modes. The prior versioned Agent Ops policy-format evidence is separate (560 worlds, 17 source mutants); no duplicate policy model needed. This local verifier proves bounded source identity adoption, not authenticity of actual GitHub reviews or future policy enforcement.

Replay from repository root:
- `python -I -B verification/shared-rule-review-comment-adoption/check.py --staged` on exact staged base.
- `python -I -B -O verification/shared-rule-review-comment-adoption/check.py --staged`: expected explicit exit 1 before checking; no assertion-disabled success.
- `python -I -B verification/shared-rule-review-comment-adoption/check.py HEAD` on exact signed candidate (must rerun before publication).
- `git diff --cached --check` before commit.

CI/CD disposition: Public Pages Verify applies on PR and main success triggers existing Pages publication. Existing artifact path is repository root; these files contain only public rules/source identities and synthetic evidence, no private data. No ScanCode caller observed. Other rule pins remain immutable.

Offline native Windows proof checkout is sparse and isolated; only AGENTS, shared verification snapshot and new evidence materialized. No UI impact; screenshots NOT APPLICABLE. No live consumer CI/scan/dispatch/deploy or application test run in this preview. No production data or provider/paid calls; no new authority. Existing exact relevant gates and independent reviewer remain separate.

Native Windows CPython 3.12.0 staged receipt: normal exit0, optimized explicit exit1, diff check0; exact bounded result:

```json
{"admitted": 1, "agent_blob": "6d890fbe1c697006ff9feb230903e8990905cfab", "base": "6967cf2ee8aeaff863b6e9312798314fd176aa2b", "changed_paths": [".agents/rules/shared/verification.md", "AGENTS.md", "verification/shared-rule-review-comment-adoption/README.md", "verification/shared-rule-review-comment-adoption/check.py"], "controls": ["missing-path", "historical-receipt-edit", "drifted-old-agent", "stale-pin", "wrong-source-pin", "unrelated-guidance-edit", "wrong-other-rule-pin", "drifted-old-snapshot", "wrong-new-snapshot", "stale-snapshot"], "fn": 0, "fp": 0, "limits": "local identity only; verify canonical source externally", "negative": 10, "prior_source": "3ed815ae3d55aa405935b203e47987bc19ad6eda", "snapshot_blob": "208ee89e89538c47176f032c5b108a4cda7c667a", "source": "c8e697af74d986270fa21459c13625dc611b605c", "source_blob": "208ee89e89538c47176f032c5b108a4cda7c667a", "status": "PASS", "worlds": 64}
```
