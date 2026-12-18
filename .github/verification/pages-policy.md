# Pages verification gate

Risk: L2 (release workflow behavior). The change reuses the offline smoke suite on PRs and gates the existing Pages publication. No application code, published file set, or Pages settings change; the existing upload action excludes `.github`. PR jobs use read-only contents access and no persisted checkout credentials. Existing push publication and manual recovery remain possible on main only.

## Run

With Node.js 24 at repository root:

```sh
node test/smoke.mjs
node .github/verification/pages-policy.mjs
```

The smoke suite reads no services, tokens or production data. It exercises the existing SemVer and manifest logic; Node 24 recognizes the ESM syntax in the browser modules without package setup.

The bounded admission model extracts the ref, event and verification guard from the workflow's supported syntax, then explores 100 tuples (five events, five refs, four outcomes), including a branch name with a different case. Its independent oracle enumerates the two published cases required by policy: a successful verification on a main push or a main manual dispatch. Both are reachable. PR runs and main/PR concurrency groups are distinct. The eight negative controls replace guard inputs, remove the case-sensitive ref check, the job dependency or smoke, substitute the checked-out revision, or change the concurrency key; all must fail for their intended reason. Both jobs explicitly check out the event SHA. No fixture publishes or calls GitHub Pages.

This is a fail-closed finite policy check of the recorded workflow, not a general YAML parser, a proof of GitHub's runner semantics, a browser UI test, or a live deployment test. The actual PR run provides independent runner evidence that smoke and the policy verifier pass while the deploy job is skipped.
