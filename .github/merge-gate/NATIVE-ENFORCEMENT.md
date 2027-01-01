# Native quality-gate enforcement

On 2027-01-02 the repository owner approved and activated the additive
ruleset `agent-ops-quality-gate-dependency-updater` on `main`. It requires the
`agent-ops / quality-gate` check from GitHub Actions integration `15368`,
enforces strict required status checks, targets only `refs/heads/main`, and has
no bypass actors. Existing baseline rulesets are preserved unchanged.

The gate remains fail-closed and is never disabled to work around a CI
failure. This documentation-only change is the controlled warm-up PR that
verifies the gate producer before and after native activation.
