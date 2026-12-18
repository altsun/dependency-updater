import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const reference = './.github/workflows/pages.yml';
const capture = (text, pattern, message) => {
  const match = pattern.exec(text);
  assert.ok(match, message);
  return match;
};

function verify(yaml) {
  const [, triggers, top, verifyJob, deployJob] = capture(
    yaml,
    /^name: [^\n]+\n\non:\n([\s\S]+?)\n\n(permissions:[\s\S]+?)\n\njobs:\n  verify:\n([\s\S]+?)\n\n  deploy:\n([\s\S]+)$/,
    'expected verify and deploy jobs in the supported YAML layout',
  );
  assert.equal(triggers, '  pull_request:\n    branches: [main]\n  push:\n    branches: [main]\n  workflow_dispatch:', 'only PR/main push/manual triggers are declared');
  const [, prefix, dimension] = capture(
    top,
    /^permissions:\n  contents: read\n\nconcurrency:\n  group: ([a-z-]+)\$\{\{ (github\.[a-z_]+) \}\}\n  cancel-in-progress: true$/,
    'workflow permissions must be read-only and concurrency must select a GitHub field',
  );

  const [, tested] = capture(verifyJob,
    /\n          ref: \$\{\{ (github\.[a-z_]+) \}\}\n          persist-credentials: false\n/,
    'checkout for verification must not persist credentials');
  const [, deployed] = capture(deployJob,
    /\n          ref: \$\{\{ (github\.[a-z_]+) \}\}\n          persist-credentials: false\n/,
    'checkout for deployment must not persist credentials');
  assert.deepEqual([tested, deployed], ['github.sha', 'github.sha'], 'verification and deployment use the same event SHA');
  assert.doesNotMatch(verifyJob, /permissions:|continue-on-error:|\b(?:always|failure|cancelled)\(\)|actions\/(?:deploy-pages|upload-pages-artifact)/,
    'verification must not bypass failure or deploy');
  assert.match(verifyJob, /^      - name: Run offline smoke tests\n        run: node test\/smoke\.mjs$/m, 'verification must run the real smoke test');
  assert.match(verifyJob, /^      - name: Verify Pages admission policy\n        run: node \.github\/verification\/pages-policy\.mjs$/m, 'verification must run the admission model');
  assert.match(deployJob, /^    needs: verify$/m, 'deployment must depend on verification');

  const [, ref, eventA, eventB, result] = capture(
    deployJob,
    /^    if: github\.ref == '([^']+)' && \(github\.event_name == '([^']+)' \|\| github\.event_name == '([^']+)'\) && needs\.verify\.result == '([^']+)'$/m,
    'deployment must constrain ref, event and verification result',
  );

  const [, exactRef] = capture(
    deployJob,
    /^    steps:\n      - name: Require the exact production ref\n        run: test "\$GITHUB_REF" = ([^\s]+)$/m,
    'deployment must first enforce a case-sensitive production ref',
  );

  // Requirements oracle: these are the only two accepted tuples, independent of the extracted condition.
  const allow = new Set(['push|refs/heads/main|success', 'workflow_dispatch|refs/heads/main|success']);
  const refs = ['refs/heads/main', 'refs/heads/Main', 'refs/heads/maintenance', 'refs/pull/7/merge', 'refs/tags/v1'];
  const outcomes = ['success', 'failure', 'cancelled', 'skipped'];
  let count = 0;
  let accepted = 0;
  for (const event of ['push', 'workflow_dispatch', 'pull_request', 'pull_request_target', 'schedule']) {
    for (const githubRef of refs) {
      for (const outcome of outcomes) {
        // GitHub expression equality ignores case; the first shell step does not.
        const actual = githubRef.toLowerCase() === ref.toLowerCase()
          && (event === eventA || event === eventB) && outcome === result && githubRef === exactRef;
        const key = [event, githubRef, outcome].join('|');
        assert.equal(actual, allow.has(key), 'admission counterexample: ' + key);
        if (actual) accepted++;
        count++;
      }
    }
  }
  assert.equal(accepted, 2, 'main publish and main manual recovery must both be reachable');

  // Multiple PR refreshes should supersede their own work, never a main publication or a different PR.
  const sample = [
    { 'github.ref': 'refs/heads/main', 'github.base_ref': '' },
    { 'github.ref': 'refs/pull/7/merge', 'github.base_ref': 'main' },
    { 'github.ref': 'refs/pull/8/merge', 'github.base_ref': 'main' },
  ];
  const groups = sample.map(context => prefix + (context[dimension] ?? ''));
  assert.deepEqual(groups, refsFromRequirements(), 'concurrency must separate main and each PR by its triggering ref');
  return count;

  function refsFromRequirements() {
    return ['pages-refs/heads/main', 'pages-refs/pull/7/merge', 'pages-refs/pull/8/merge'];
  }
}

const yaml = readFileSync(process.argv[2] ?? reference, 'utf8').replaceAll('\r\n', '\n');
const count = verify(yaml);
const negative = [
  ['pull request publish', "github.event_name == 'push'", "github.event_name == 'pull_request'", /admission counterexample/],
  ['non-main publish', "github.ref == 'refs/heads/main'", "github.ref == 'refs/heads/maintenance'", /admission counterexample/],
  ['failed verification publish', "needs.verify.result == 'success'", "needs.verify.result == 'failure'", /admission counterexample/],
  ['missing exact ref check', '        run: test "$GITHUB_REF" = refs/heads/main', '        run: true', /case-sensitive production ref/],
  ['missing dependency', '    needs: verify\n', '', /depend on verification/],
  ['changed deployment checkout', '          ref: $' + '{{ github.sha }}\n          persist-credentials: false\n      - uses: actions/configure-pages', '          ref: $' + '{{ github.ref }}\n          persist-credentials: false\n      - uses: actions/configure-pages', /same event SHA/],
  ['cancel main from PR checks', 'group: pages-$' + '{{ github.ref }}', 'group: pages-$' + '{{ github.base_ref }}', /concurrency must separate/],
  ['omitted smoke', 'run: node test/smoke.mjs', 'run: echo skipped', /real smoke test/],
];
for (const [name, from, to, expected] of negative) {
  const mutant = yaml.replace(from, to);
  assert.notEqual(mutant, yaml, 'control must change the workflow: ' + name);
  assert.throws(() => verify(mutant), expected, 'control must reject: ' + name);
}
console.log('Pages policy: ' + count + ' event/ref/outcome states, two reachable deployment cases, and ' + negative.length + ' negative controls passed.');
