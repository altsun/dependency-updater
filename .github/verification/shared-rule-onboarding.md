# Shared-rule onboarding receipt

Risk L1: public governance documentation and an offline verification receipt
only. No application, CI policy, site layout or deployment configuration
change, no production or scanner execution. Existing Pages upload uses path
`.`; the root AGENTS guidance and any included documentation can be publicly
served by the existing main auto-CD after an owner-approved merge. The
snapshots, verifier and this receipt are intentionally public and contain no
private context. Do not interpret this as authorization to deploy separately.

## Immutable inputs

- Consumer repository: altsun/dependency-updater; base `8e33646b1e361046f5208022957181b3fe34543e`;
  base tree `76ff3e423be89beba96f6db1f584add35a6040f7`.
- Canonical Agent Ops revision `3ed63a542d6690522f759a8c5f4a240a244da6f9`; exact Git blob IDs:
  - `catalog/rules/core/git.md`: `824be46b8f8ad0997c9d0325e20ae84d50b31d66`
  - `catalog/rules/core/verification.md`: `342cb5bcf6cf8a1dd880ba7d22f8315dfdc7f65a`
  - `catalog/rules/core/coderabbit.md`: `fc791c55484508a66a5d84005f76d93110f7b585`
- The three snapshots are byte-for-byte canonical copies. Their original
  relative links are intended to resolve in the canonical repository.

## Specification and independent oracle

For this onboarding PR only, every path from the independently observed
consumer base tree retains exactly its original Git mode and blob ID. The
only additions are AGENTS.md, three pinned rule snapshots, this receipt and
its verifier. Each snapshot has the independently observed canonical Git
blob ID, AGENTS links each snapshot and the matching immutable source, and
every expected file matches its staged or checked-out index blob and is an
ordinary file inside the checkout. The checker uses the externally observed
base manifest and canonical rule Git blob IDs as a literal known-answer
oracle rather than treating its own output as expected. It does not
independently verify the GitHub service or prove SHA-1 collision resistance.

At the candidate index or clean committed checkout, run:

```sh
python -B .github/verification/shared-rule-onboarding.py
python -B -O .github/verification/shared-rule-onboarding.py
node test/smoke.mjs
node .github/verification/pages-policy.mjs
```

Non-vacuity: the valid staged candidate itself is accepted; the controls
include two modified consumer base files, each of three changed snapshots,
stale canonical link, missing local link, missing and extra path, changed
mode and a working-copy/index mismatch. Each control is required to fail at
the corresponding named guard, not merely crash. This finite exact-tree
consistency and known-answer check does not verify future revisions, policy
interpretation, secret absence, security, scanner behavior, provider access
or live Pages publication. Reconcile drift under separate approval rather
than updating this historical receipt. Independent exact-HEAD review and
existing CI gates remain required.

## Offline preparation result

Isolated Linux replay with Python 3.12.16 and Node 24.24.0, reconstructed
from the exact base Git tree before the six additions, produced:

- Both normal and optimized Python: exit 0; 15 original blobs unchanged,
  3 canonical snapshots bound, 6 allowed additions, 1 reachable accepted
  case, 11/11 reason-specific negative controls, finite-case FP=0/FN=0.
- Existing offline smoke: exit 0.
- Existing Pages policy: exit 0; 100 event/ref/result states, 2 reachable
  publication cases, 8/8 negative controls.
- No hosted CI or live Pages publication was initiated by this preparation.
  Windows native was NOT RUN; this docs-only local receipt does not claim
  Windows or full platform certification. The reviewed PR HEAD and hosted
  checks must be recorded before merge.
