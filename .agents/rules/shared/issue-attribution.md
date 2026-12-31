## Agent-created issue attribution

For a new issue actually created by an agent under this adopted rule, attach
the same repository **GitHub labels** as for agent-created pull requests:
exactly one `agent-authored` marker, optional `agent:<stable-public-slug>`
only for the uniquely established public primary creator, exactly one
`model:<observed-normalized-id>` or `model:unknown`, and exactly one
`harness:<stable-public-slug>` or `harness:unknown`.

Apply the preceding PR attribution section's creator observation,
public-value normalization, reserved-family conflict, exact label definition,
authorization, missing-only attachment, unrelated-label preservation and
complete post-action readback requirements identically to the **exact issue**,
not a PR, reviewer, assignee, later editor or contributor. Preserve the exact
safe public model spelling in the issue body if normalization changes it.
Do not publish sensitive raw identity fields or invent any creator dimension.
For an ambiguous primary creator omit the agent label and use both unknowns.
Human-created, Dependabot, external-contributor and pre-adoption issues are
exempt; unknown applicability is HOLD. A later agent edit or assignment does
not transfer authorship. Do not retrospectively mass-label historical issues.

Keep all existing unrelated task, priority and contributor labels. Use only
authorized existing definitions; creating definitions or correcting reserved
conflicts requires separate explicit authorization. Do not silently delete
or replace labels. Before applying, verify exact repository/issue identity and
complete current label snapshot; attach only missing exact labels and re-read
the actual issue afterwards. Completion requires both complete snapshots of
the same exact issue: the final reserved labels must match the expected set
and every unrelated label captured before the action must still be present.
Allow unrelated concurrent additions; report HOLD for any lost prior label,
without silently restoring or overwriting it. A presence-only PASS is not
a write-completion receipt. If permission, exact definitions, applicability,
complete labels or readback cannot be verified, report attribution incomplete
(HOLD) and identify the blocker; partial/ambiguous writes do not count as
completion. An explicitly approved named exception is recorded as such, not
label presence. A fully exact set already present requires no mutation.

This rule does not itself authorize issue creation, label writes, contacting
contributors, assignment, closure, automation, scheduling, PR merge or
deployment. Existing unclaimed-issue and contributor governance is unchanged.
Labels are declared attribution, not identity, billing, security or approval
evidence. A successful issue creation without verified attribution is not
completed attribution; report the issue reference and the missing evidence
without silently retrying or creating a duplicate issue.

The [offline issue attribution checks](../../../verification/issue-attribution/README.md)
reuse the existing PR decision reference and verify issue-specific scope
without creating actual issues or writing labels.
