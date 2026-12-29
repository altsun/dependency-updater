# Contributor recognition L1 evidence

Exact base: `40a7eba68bd2217cb9db2d4ea01f8cd712ea2d9a`. Maintained main branch; GitHub pull metadata read through authenticated connector, confirmed merged=true, author @anushkasingh-commits, base=main, merge commit as listed. Literal independent receipt:

- [#5](https://github.com/altsun/dependency-updater/pull/5) — `8e33646b1e361046f5208022957181b3fe34543e`

The checker verifies exact path set, reversible insertion and unchanged README bytes, one contributor identity per README and exact PR links against the frozen literal receipt; local merge ancestry is checked separately. Other tracked paths/modes are preserved. Positive/negative controls check actual predicate. This is scoped L1 documentation evidence, not an authentication or live GitHub verification claim. No avatar request, live workflow, runtime test or release authority.

Existing Pages workflow runs verification on PR and main push; deploy on main push only after verify. It uploads path '.', so these public evidence files can be included in the Pages artifact. No application or workflow change; no deployment requested.

Native Windows CPython 3.12.0: `python -I -B verification/contributor-recognition-20261229/check.py --staged` exit 0; one positive candidate, six named refusal controls (extra/missing paths, duplicate/wrong contributor, wrong PR, unrelated edit), all merged commit ancestry checks pass. Optimized `python -I -B -O verification/contributor-recognition-20261229/check.py --staged` explicit refusal exit 1. `git diff --cached --check` exit 0. After signing, replay checker with `HEAD`. No runtime or provider execution, live avatar fetching or deployment.
