# Dependency Updater manual read-only contributor reader pilot (L3)

Offline candidate. Exact consumer base 9ce20594959f20af929b9d8e1d837dc500035428;
public repository ID 1385635242, owner ID 23631165, default main, no open PRs
observed during read-only preparation. Exact signed central Agent Ops
merge e78d4afa5bad00c66084618d3064b1e4378ebb45 (#218); P3 workflow template
Git blob 95f7682375d4ad239c5f871029b8f40cceb1d923,
SHA-256 785e2a66f49ff03614abfeab18a2642862be27efff9b7fb5d4bca249cb7033d2.
The public exact template is retained here; the only actual workflow change is
replacement of its four unresolved central SHA placeholders with the exact
central commit. Workflow SHA-256 aad95dee8df0d8ab031872371dfacdcb8f1bb65ab9d07931139d131538cda8d4.
No credentials, settings, production, provider calls, schedules, writer,
permission changes or remote workflow installation/dispatch in preparation.

The five allowed additions are the manual-only caller, pinned template,
checker, this README and evidence. All preexisting Git mode/blob pairs at
the exact consumer base must remain unchanged, including AGENTS, rule
snapshots/pins, Pages app and Pages policy/workflow. No rule drift: local
git/coderabbit source pin 3ed63a542d6690522f759a8c5f4a240a244da6f9,
verification/registry pin 16f31278cfba635fb4770d369ee252f9edb7d95c; the
three canonical rule blob IDs match the signed central P3 revision.
No adoption/synchronization of unrelated rules required.

## Scope and limitations

The future consumer caller is manually dispatched only; no schedule, push,
pull_request, fork or workflow_call trigger; first attempt, exact repo ID
and owner ID, owner actor/triggering actor, main ref, explicit confirm.
Only Contents read and Pull requests read. No write permissions, no secret
inheritance. Exact action revision/pin, debug/clean/source checks in both
steps, sole private stdin token handoff into an isolated environment;
bounded three-minute job and reviewed central process supervision.
The central runtime additionally checks the stable actor ID, event/ref,
workflow SHA, source identity and bound receipt. These inputs alone are
not independent authentication; actual hosted caller/token effective
permissions, redaction, context authenticity, timeout/cancellation and
provider completeness remain HOLD. No real token was accessed or supplied.

This workflow source will become available for manual dispatch only after
separate owner-approved merge. The existing Pages workflow has a main
push deploy trigger (no path filter), so that merge also permits the
existing Pages publication if and only if separately approved under its
usual gates. No change to Pages workflow, application or settings.
No actual pilot dispatch is authorized by this source change; separate
owner approval for exactly one manual run after merge and fresh gate.
No-change result is connectivity only and changed path NOT_RUN.
Writer/schedule remain separate later approvals; no creator authority,
atomic snapshot or ref namespace creatability inferred.

## Verification

Run from exact staged candidate (Git index contains all five additions):
    python -B .github/verification/contributors-reader-pilot/check.py
    python -O -B .github/verification/contributors-reader-pilot/check.py
    node test/smoke.mjs
    node .github/verification/pages-policy.mjs

The checker uses already-installed PyYAML BaseLoader (reject duplicate
keys), independently specified literal manual admission and command
grammar, original immutable Git tree scope, exact Git blob/byte checks
and CRLF-only working checkout normalization (never normalize Git blobs).
It evaluates 512 bounded event/context worlds, one admitted, FP/FN 0,
25 actual workflow mutations, 3 byte negatives and 4 exact-scope negatives.
The central P3 tests and proof are in the independently reviewed signed
central revision; this consumer proof does not rerun live provider or
credential behavior. Actual hosted CI and runtime are NOT RUN.

The historical shared-rule-onboarding.py receipt is deliberately tied to its
original onboarding PR base/path set (not a reusable gate on later
changes). It reports unexpected-path on the current candidate. Preserve
it unchanged; do not relax the historical oracle. Existing Pages smoke
and policy remain applicable. See evidence.json for actual exit codes,
platforms and checked scope.

## Actual offline result

Native Windows Python 3.12.0 / PyYAML 6.0.4 and WSL Python 3.10.12 /
PyYAML 5.4.1, normal and optimized, all four exit 0 with identical receipt:
512 worlds, one admitted, FP/FN 0, 25 semantic mutants killed, 3 byte and
4 scope negatives, zero survivors, all 27 preexisting blob/mode pairs
unchanged. Native Node 26.13.0 smoke and Pages policy exit 0 (100 states,
2 admitted deployment cases, 8 negative controls). WSL Node unavailable,
no install; actual hosted Node 24 and Pages not run or claimed.
Separate clean detached exact current-base replay of the existing historical
onboarding receipt yields HOLD unexpected-path, exit 1 in normal and
optimized; candidate yields the same reason/exits. This is a preexisting
scope limitation of the narrowly historical onboarding verifier, not a
new source regression or a verification pass. All historical files intact;
new scope checker validates this actual candidate instead.
