# Scoped source secret-report prototype

L3 security-evidence integration, no deployment authority. Exact owner-controlled
public active nonfork main `f1da842cbc4e40a2141d0600acc9cc7e531844e2`, tree
`a103346e1a8e1a89ed584f2d22bd45108e6216e4`, no open PR or duplicate secret-scan
workflow at preparation. Existing active Actions are Pages and the manual
contributors-reader pilot. GitHub repository metadata did not expose
`security_and_analysis`: native secret scanning/push protection state UNKNOWN,
not disabled or passed. No alerts, credential values, user data or settings were
read or changed. Shared verification source pinned in AGENTS.md (snapshot
`06fae4a94d1b0ddbc283c118c0c4c504e635e9a5`) and existing rules remain unchanged.

At exact base, Git tracked-path metadata-only replay independently matched
22 scoped regular source/config files, 121,900 bytes, 19 explicit excluded
documentation/governance/receipt/sentinel paths. No real tracked source blobs
were opened by this preparation; no real source staged for scanner execution.
Unknown paths, unsafe modes, duplicate/colliding names, oversized/empty scoped
files or ambiguous scope keep future full report on HOLD instead of silently
dropping entries.

## Exact tool and boundary

Reuse the immutable Gitleaks v8.30.1 Linux x64 archive from the prior reviewed
Relationships [workflow at 3c59590f](https://github.com/altsun/relationships/blob/3c59590f54c0f3d1e0e112bd0750ccc70a20616a/.github/workflows/secret-scan.yml)
(blob `99411eee117072010d773594c450aeda10720202`). The [official release](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1)
asset metadata independently reported 8,230,402 bytes and SHA256
`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`.
Pinned source tag commit `83d9cd684c87d95d656c1458ef04895a7f1cbd8e`: reviewed
directory entrypoint, Files/Fragments and DetectContext byte counters,
findingSummaryAndExit and count-only template reporter. The archive/binary
was not acquired or executed in this preparation.

Unlike Relationships history scanning, this prototype does not traverse
history, fetch PR refs, scan repository data, or provide a token. Exact
same-repo public active owner ID/default-main ordinary push (not force,
creation, deletion, schedule or dispatch) after relevant paths only; docs
and documented receipts excluded. A strict pre-checkout gate is the same
exact source as the post-checkout event checker. Shallow immutable checkout,
contents:read, no persisted credentials. Same-repo PRs touching the caller
or checker run only synthetic proof, with no acquisition or scanner. Existing
Pages main auto-CD (artifact path `.`) and other workflow unaffected; all
new tracked files are public code/synthetic evidence. Separate owner approval
is required before any publication/actual main action.

Future hosted run validates source inventory before acquisition, pins archive
size and digest before reading only its regular binary member. Private
temporary directory; bounded exact tracked code/config bytes copied from
Git objects, verified blob identity, UTF-8 text checks, safe paths/modes,
per-file and total size ceilings, metadata exclusions counted. No real user
tokens, data exports, chat payloads, environment files, key files or Git
history are in scope. Each file separately invokes pinned directory mode
against that exact file, using existing default rules, ignore comments disabled
as suppression, no baseline/config from repository or user, empty HOME and
explicit environment, no archive traversal or recursive decode. The scanner
process is isolated with a new unprivileged user/network namespace and a
network-namespace identity/interface precheck; unavailable isolation is HOLD,
no privileged or networked fallback. Source bytes rechecked after execution.
No source path or finding contents emitted.

Only a fixed count template (not raw JSON findings), redaction 100%, no
verbose/trace logging, private bounded in-memory stdout/stderr parsed then
discarded, no raw report/log/secret/artifact upload. Exact two expected info/
finding messages and per-file measured byte count must match source size,
typed count-only report and scanner exit. Warning/error/partial status,
unexpected logs/stdout, skipped/zero/different measured bytes, inconsistent
finding count, unavailable binary, timeout/namespace or source mismatch
are HOLD. Scoped findings still remain counted when another file is incomplete.
The actual binary's exact log/byte format and hosted unshare support are
unknown until separately authorized hosted acceptance; unexpected format
fails closed. A same-run scoped no-match result does not attest absence of
secrets: fixed scanner rules/allowlists, encodings, unscanned docs, binary
data, old history and runtime credentials remain outside proof. No global
security PASS or legal assertion.

## Offline proof and limitations

Replay from exact source checkout:
```sh
python -I -B verification/secret-scan/check.py
python -I -B -O verification/secret-scan/check.py
```
Windows CPython3.12 normal/-O exit0; WSL Ubuntu-22.04 normal/-O exit0.
Synthetic event oracle: 4,096 worlds, two admitted, FP/FN0, 30 reason
controls and exact precheckout parity. Literal path classifications: eight
positive source, seven explicit exclusions, 21 negative/hazard cases.
Synthetic count/byte/exit receipt oracle: 128 worlds, two admitted, FP/FN0,
four actual implementation mutants rejected by reason-specific cases.
Four aggregation controls distinguish complete no-match, findings, omission
and partial findings; seven exact wire-byte mutations cover permission/history,
dispatch, networking, redaction, raw template and ignore suppression. These
are bounded source and synthetic receipt models, not empirical Gitleaks or
GitHub hosted coverage; actual scanner fixture, archive acquisition, namespace
execution, hosted CI, secret settings, full application tests and real data
remain NOT RUN. Existing CI applies; exact independent reviewer required.

Workflow SHA256 `18ea38ff4ee886d53e85e63f6f2a1f6f9d3e67cc59f680b1ace6d826489c2a83`;
scanner wrapper SHA256 `6bba4ef56b66454a3070986a4fde4b641a99f8acc0a45aa80eca1f33a0e470c3`.
Scanner invocations 0, archive/image acquisition 0, remote actions 0.

## V2 independent-review correction: exact source scope and owned-group cleanup

V1 was blocked for overbroad extension-based admission and an abnormal
process-group cleanup gap. V1 receipt above is historical draft evidence,
not merge or scan acceptance. V2 admits only the 26 exact reviewed source
filenames (22 prior metadata-observed source files and four new public
workflow/verifier sources) and 20 exact documented exclusions (19 prior
metadata entries plus this README). Any new path, even an otherwise valid
source extension or doc path, requires an explicit scope review; it cannot
silently join the scan. Push ignores only those exact excluded paths.
A separate casefold sensitive-name guard precedes enrollment, rejecting
environment/Git metadata, cache, credential, key, data/export/backup names
even if mistaken enrollment occurs. No real source was staged or read during
this work.

The process collector now signals the exact session group on an abnormal
timeout or output-cap escape **before** polling/reaping its leader; a leader
can already have exited while its own descendant retains a pipe. The
normal successful path does not perform an abnormal kill. Process-group
lookup failure means the owned group is absent; cleanup errors remain
fail-closed. No actual scanner process was run. Actual Linux synthetic
inert child controls verify timeout and output-cap kill behavior, and only
claim no live descendant (gone or terminated zombie); reaping externally
adopted children is not claimed. Windows does not execute Linux-specific
pipe/group controls.

V2 final Windows CPython3.12 normal/-O exit0, WSL Ubuntu-22.04 normal/-O
exit0. All prior 4,096 event worlds/2 admitted/FPFN0/30 controls, 128 receipt
worlds/2 admitted/FPFN0/four mutants, four aggregate and seven wire controls
retained. Eight actual legitimate source and seven exclusion identities,
33 path/mode hazards, one real disposable Git positive and two HOLD
witnesses before any blob read (actual synthetic Git object tree, zero source
blob reads), two source admission mutants (extension-based omission and
sensitive guard omission under hypothetical mistaken enrollment). Each WSL
mode exercised two actual inert owned-group cases, both terminated. An
initial optimized WSL verification observed `/proc` disappearance between
open and read; the observer now accepts FileNotFoundError or
ProcessLookupError as absence and still refuses a live matching group.
Repeated final normal/-O on both environments exit0.

Updated workflow SHA256
`bbc8585492608cfbcbaf9a6b1580ab6a7afbb31115551dfdbff5b155ca8582bc`,
wrapper SHA256
`8bdb62af66b46ddad5287901e47dc9448b4e8bd28606a847e05e105d6ddef5a1`.
No change to count-only receipt, redaction, exact event/tool pin, no-authority
boundary, or unknown actual hosted scanner evidence. Actual scanner,
network isolation and archive acquisition NOT RUN; synthetic Git/process
fixtures only. No CI, remote mutation, production or deploy.


## Diagnostic-only follow-up (L3)

Merged baseline a8752dc033c4cd54b8c7111b6c3b2194af2b6b09, hosted report
52955257056/job163954552914: PREVIEW_ONLY 26 files / 162233 bytes / 20
excluded; final HOLD, 26 scoped, 0 measured, 0 observed findings. The
pinned archive reached final status, but every receipt was rejected.
Cause UNKNOWN; no clean-security claim or retry. Read-only inspection of
upstream Gitleaks v8.30.1 cmd/root.go, cmd/directory.go and report/template.go
confirms scan byte and findings summary messages, stderr console output,
and template-report writer. Actual namespace, invocation, exact console
format and scanner results remain unverified. No grammar relaxation.

Private scratch marker records only fixed entered/passed stages (written
before and after the unchanged namespace/loopback guard). Empty marker
means namespace/guard entry not observed, not proof of a particular OS
refusal; entered-only means guard completion not observed. Exit 126/127
with passed marker indicates executable launch/exit category, not a precise
underlying error. Existing rc/count/log/byte equality remains required.
Report only bounded per-reason aggregate counts, never paths, marker file
contents, scanner stdout/stderr, secrets, match text or raw exceptions.
Fixed enum separates preflight, namespace_launch, network_guard,
marker_invalid, executable_launch, scanner_exit, timeout, output_cap,
cleanup, process_failure, count_missing/bound/grammar, output_shape,
log_line_count, log_encoding, byte_grammar/mismatch, result_mismatch,
receipt_type and complete. An unknown reason becomes process_failure.
No scope enlargement, scanner acquisition, source staging, permissions,
workflow, archive or scanner flags changed. Actual scan NOT RUN.

Verification: prior 4096 event worlds and 128 receipt worlds FP/FN 0/0;
19 literal diagnostic/mock controls FP/FN 0/0 within bounded cases, 4 actual
diagnostic reason mutants; existing scope/receipt controls retained.
Windows and WSL normal and optimized pass; WSL inert process-group timeout
and output-cap controls terminate owned synthetic groups (Windows Linux-only
cases not applicable). No actual scanner invocation, raw logs or data.
Future exact owner-approved hosted main run may identify a fixed category;
not automatic authority to relax admission or scan other sources.

## Merge-gate inventory drift repair (issue #23, L3)

Exact reviewed base: 110f8ab184c76deff5a42b4b16d6398360c7009b,
tree 0f4d87673facfbd30f2550b497eace556b0019f0. Its tracked metadata has
49 regular files. The old 26-source/20-exclusion inventory rejects the three
remaining paths in the metadata-only preview (reproduced without blob reads
by the scan wrapper, no scanner invocation). The reported hosted failure
53165803609 was therefore an inventory HOLD, not a detected secret.

Enroll only these three reviewed, ordinary source/config paths in SOURCE:
- .github/merge-gate/check.py
- .github/merge-gate/profile.v1.json
- .github/workflows/merge-gate-trigger.yml

The candidate has 29 scoped source paths and the same 20 exact exclusions.
Classification is case-sensitive, with the existing casefold duplicate and
sensitive-name guards unchanged. No wildcard or extension admission, no
additional excluded source, no new scanner flag, no broader workflow trigger,
no change to paths-ignore, event identity, pinned binary, diagnostic or
publication policy. .github/merge-gate/NATIVE-ENFORCEMENT.md is NOT in the
reviewed base and remains HOLD until explicitly enrolled in a later scope
review. Existing Pages behavior is unchanged; owner controls publication.

### Formal verification

Specification for the changed per-row classification partition (the internal
inventory parser, not final complete-tree admission): given one known safe
source and one known excluded row, the three exact new identities may each
be absent or a well-formed positive-size regular blob within the existing
bounds. The exact admitted path set is the known source plus all present
valid new identities, with the exclusion count unchanged. A zero-size,
over-limit, symlink or wrong-case identity, or unreviewed extra doc/source/
workflow/sensitive path yields HOLD; no extra case is silently admitted.
The existing inventory's malformed row, collision, sensitive guard, total
size and mode constraints and scanner receipt contract are unchanged.

The independent oracle uses the three literal issue-approved names (not the
implementation's SOURCE) and Cartesian product of six row states per identity
with five extra-path states, comparing acceptance, exact output path set and
excluded count. Assumptions: valid synthetic ASCII tree-row grammar for
non-hazard cases, fixed size 12 and dummy object IDs, known positive source and
excluded row; only the changed scope partition is modeled, not arbitrary Git
objects or every possible unsafe filename. Non-vacuity: eight reachable
admitted worlds (all eight presence subsets) and 1,072 rejected worlds.
Implementation check: 1,080 worlds, FP/FN/wrong-scope 0/0/0. Each of eight
actual source mutants disagrees with the oracle: three omitting one enrollment,
three misclassifying one source as excluded, one broadly admitting the
merge-gate directory and one broadly admitting the merge-gate workflow
prefix. Existing independent event/receipt, path/hazard, diagnostics, actual
disposable Git and inert Linux owned-process cases are reused, not duplicated.
The actual complete-tree admission is stricter than the internal parser:
every reviewed SOURCE and EXCLUDED identity must be present exactly once.
The parser has already rejected unexpected and case-colliding names;
the source-set equality and excluded-count equality then establish the
reverse inclusion for both disjoint categories. The real checkout metadata
census uses git rev-parse and ls-tree only, asserts 29/20 and all three
source identities; it intentionally requires a new explicit inventory
review for additions AND removals.

An independent omission oracle enumerates the known-answer complete 49-row
actual checkout metadata, every single-row omission, and every double-row
omission (1 + 49 + 1,176 = 1,226 worlds; exactly one admitted). Completeness
does not depend on which category an omitted path was in. FP/FN 0/0;
omitting the real source completeness guard admits 435 omission worlds,
omitting the exclusion completeness guard admits 210. Actual disposable Git
positive and HOLD witnesses now include missing expected source and missing
expected exclusion, both before any blob read. This is finite enumeration
of omission sets of size at most two plus a set-equality invariant, not
a universal proof of Git, filesystem or scanner behavior.

Replay:

    python -I -B verification/secret-scan/check.py
    python -I -B -O verification/secret-scan/check.py
    node test/smoke.mjs
    node .github/verification/pages-policy.mjs

Native Windows CPython 3.12.0 normal and optimized verifier: exit 0/0.
Native Linux Ubuntu 22.04 WSL CPython 3.10.12: exit 0/0, including two
owned inert descendant cleanup controls per mode. The pre-existing event
and receipt models retain 4,096 and 128 worlds respectively, FP/FN 0/0.
Windows node smoke and Pages policy fixtures both exit 0 (100 event/ref/
outcome states, two reachable deployment cases, eight negative controls).
The historical onboarding receipt, not a general current-tree checker, still
returns HOLD: unexpected-path on the unchanged current-base Git index in
normal and optimized modes; it pins a much older exact tree and cannot be
claimed as current admission evidence. No change to that historical receipt.

Normalized wrapper SHA256 72695c770f737291a4d06dc8f4c7790f8e3e206192312adb4d4bfb260608efac.
Workflow SHA256 unchanged bbc8585492608cfbcbaf9a6b1580ab6a7afbb31115551dfdbff5b155ca8582bc.
Scope is metadata and synthetic proofs only. Actual Gitleaks binary,
archive acquisition, real source staging, live network namespace scanner,
hosted workflows, independent review and post-merge report remain NOT RUN.
No production data, credentials, raw findings, remote mutations, or deployment.
An advisory preview PASS is not evidence that the actual scanner completed or
that the repository has no secrets. A live report still requires separate
owner-approved execution and must retain HOLD on unavailable evidence.


## Phase 1 governance enrollment (Agent Ops #288)

Exact base 47a2ebe0b25b84e7a590abaa7e22ce7a8e07fc33, 29 source / 20 exclusions. The four new public
governance/proof files are all SOURCE, not exclusions:
- .agents/rules/shared/merge-cleanup-governance.md
- verification/shared-rule-merge-cleanup-adoption/README.md
- verification/shared-rule-merge-cleanup-adoption/canonical-git.md
- verification/shared-rule-merge-cleanup-adoption/check.py

No new excluded paths, no wildcard/extension admission, no new workflow
trigger or mode, no scanner binary/flags/guard/diagnostic/limits change.
Removing exactly these four literal rows reconstructs prior normalized
wrapper SHA256 `72695c770f737291a4d06dc8f4c7790f8e3e206192312adb4d4bfb260608efac`.
New wrapper SHA256 `4603fb4b2cf1641016234ab156ca7f48d2481f0571443194b6ea9f39d7ee257a`; old workflow SHA unchanged
`bbc8585492608cfbaf9a6b1580ab6a7afbb31115551dfdbff5b155ca8582bc`.
The expected complete tracked metadata is exactly 53 rows, 33 SOURCE/20
EXCLUDED; the prior complete 49-row receipt remains historical, not current
admission. Existing issue #23 three-path 1,080-world and eight mutants
retained. New independent literal four-path oracle models six row states
(absent/regular/empty/oversize/symlink/wrong-case) and five extra-path states:
6^4 * 5 = 6,480 worlds, 16 known-admit presence subsets and remaining HOLD;
outputs must match the independent exact source identity set, exclusion
count and verdict, not just exit status. Ten actual source mutants (four
omissions, four misclassifications as excluded, two broad-prefix admissions)
must disagree with the oracle. Complete-tree omission oracle now uses all
53 actual metadata entries (1,432 worlds: none, each single and each double
omission), exactly one admitted. Both source/exclusion completeness mutants
remain negative witnesses. Existing event, receipt, diagnostic, sensitive
path, collision, owned synthetic process and wire controls unchanged.
These are bounded synthetic metadata/receipt checks only, never actual
scan or content inspection. Existing advisory run 53236529087 on current
main failed; this enrollment cannot establish isolation, scanner completion
or global security. No acquisition or real scanner run authorized.

### Actual offline receipt

Exact pre-receipt tree 8d37c4250f23ca5a96aafaabed744dce7e4e9dde with
the synthetic local detached candidate commit above (documented in
verification/shared-rule-merge-cleanup-adoption/README.md), no publication
commit and no actual scanner. Windows and WSL (unshare -Urn) normal/-O all
four exit 0: actual metadata 33 source / 20 excluded; phase1 oracle 6,480
worlds / 16 admitted / FP-FN-wrong-scope 0-0-0 / 10 source mutants;
complete tree omissions 1,432 worlds / 1 admitted / FP-FN 0-0, omission
mutants admit 561/210 bad worlds. Issue #23 1,080/8 with FP-FN-wrong-scope
0-0-0 and eight mutants; event 4,096/2, receipt 128/2, zero FP/FN;
19 diagnostic controls / four reason mutants, 33 path hazards, seven wire
negatives, one synthetic Git positive / four HOLD witnesses, zero source
blob reads and zero scanner invocations. Two owned inert process-group
cases terminated in each WSL mode; Linux-only cases not applicable on
Windows. Windows offline Node smoke and Pages policy checks pass. These
are local bounded fixture results; final factual docs update not code.
The existing advisory report remains HOLD for actual scanner/isolation;
no exemption, actual scan, acquisition or scope outside the four paths.
