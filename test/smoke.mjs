// node test/smoke.mjs — checks the pure logic that has no DOM dependency.
import assert from 'node:assert/strict';
import { compare, bumpType, parseRange, applyRange } from '../js/semver.js';
import { detectManifests, parseManifest, applyUpdates } from '../js/manifests.js';
import { npmLatestUrl } from '../js/registry.js';

// --- semver ---------------------------------------------------------------
assert.equal(compare('1.2.3', '1.2.4'), -1);
assert.equal(compare('2.0.0', '1.9.9'), 1);
assert.equal(compare('1.0.0', '1.0.0-rc.1'), 1);
assert.equal(compare('1.0.0-alpha.1', '1.0.0-alpha.2'), -1);
assert.equal(compare('1.0', '1.0.0'), null);

// SemVer 2.0.0 precedence examples: https://semver.org/#spec-item-11
const prereleaseOrder = [
  '1.0.0-alpha',
  '1.0.0-alpha.1',
  '1.0.0-alpha.beta',
  '1.0.0-beta',
  '1.0.0-beta.2',
  '1.0.0-beta.11',
  '1.0.0-rc.1',
  '1.0.0',
];
for (let i = 0; i < prereleaseOrder.length - 1; i++) {
  assert.equal(compare(prereleaseOrder[i], prereleaseOrder[i + 1]), -1);
  assert.equal(compare(prereleaseOrder[i + 1], prereleaseOrder[i]), 1);
}
assert.equal(compare('1.0.0+build.2', '1.0.0+build.1'), 0);
assert.equal(compare('1.0.0+build.1', '1.0.0+build.2'), 0);
assert.equal(compare('not-semver', '1.0.0'), null);

const compareLexically = (a, b) => a < b ? -1 : a > b ? 1 : 0;
const compareWithBuildMetadata = (a, b) => compare(a, b) || a.localeCompare(b);
assert.throws(() => assert.equal(compareLexically('1.0.0-beta.2', '1.0.0-beta.11'), -1));
assert.throws(() => assert.equal(compareWithBuildMetadata('1.0.0+build.1', '1.0.0+build.2'), 0));

assert.equal(bumpType('1.2.3', '1.2.9'), 'patch');
assert.equal(bumpType('1.2.3', '1.5.0'), 'minor');
assert.equal(bumpType('1.2.3', '2.0.0'), 'major');
assert.equal(bumpType('0.4.1', '0.5.0'), 'major', '0.x minor is breaking');

assert.deepEqual(parseRange('^1.2.3'), { operator: '^', version: '1.2.3' });
assert.deepEqual(parseRange('1.2.3'), { operator: '', version: '1.2.3' });
assert.equal(parseRange('*'), null);
assert.equal(parseRange('workspace:*'), null);
assert.equal(parseRange('git+https://x/y.git'), null);
assert.equal(parseRange('>=1.0.0 <2.0.0'), null);
assert.equal(parseRange('1.x'), null);
assert.equal(applyRange('~1.2.3', '1.9.0'), '~1.9.0');

// --- registry URLs --------------------------------------------------------
// Known answers per RFC 3986 percent-encoding; the scoped forms were also
// confirmed against the live npm registry metadata endpoint.
assert.equal(npmLatestUrl('lodash'), 'https://registry.npmjs.org/lodash/latest');
assert.equal(
  npmLatestUrl('@types/node'),
  'https://registry.npmjs.org/%40types%2Fnode/latest',
  'the scope slash is encoded'
);
assert.equal(
  npmLatestUrl('scope/with/second/slash'),
  'https://registry.npmjs.org/scope%2Fwith%2Fsecond%2Fslash/latest',
  'every slash is encoded, not just the first'
);
assert.equal(
  npmLatestUrl('pkg?x=1#y'),
  'https://registry.npmjs.org/pkg%3Fx%3D1%23y/latest',
  'query and fragment metacharacters are encoded'
);
for (const name of ['@types/node', '../lodash', 'a/b/c?x=1#y']) {
  const url = new URL(npmLatestUrl(name));
  assert.equal(url.origin, 'https://registry.npmjs.org');
  assert.equal(url.search, '');
  assert.equal(url.hash, '');
  const segment = url.pathname.slice(1, -'/latest'.length);
  assert.ok(segment.length > 0, 'package name is not empty');
  assert.ok(!segment.includes('/'), 'package name stays in a single path segment');
}

// --- manifest detection ---------------------------------------------------
const tree = [
  { type: 'blob', path: 'package.json' },
  { type: 'blob', path: 'node_modules/left-pad/package.json' },
  { type: 'blob', path: 'api/requirements.txt' },
  { type: 'blob', path: 'README.md' },
  { type: 'tree', path: 'src' },
];
assert.deepEqual(
  detectManifests(tree).map((m) => m.path),
  ['package.json', 'api/requirements.txt']
);

// --- package.json ---------------------------------------------------------
const pkg = JSON.stringify(
  {
    name: 'demo',
    dependencies: { lodash: '^4.17.20', local: 'file:../x', any: '*' },
    devDependencies: { vitest: '~1.0.0' },
    peerDependencies: { react: '^18.0.0' },
  },
  null,
  2
) + '\n';

const deps = parseManifest('package.json', pkg);
assert.deepEqual(deps.map((d) => d.name).sort(), ['lodash', 'vitest'], 'skips file:/* and peerDeps');

const out = applyUpdates('package.json', pkg, [
  { name: 'lodash', section: 'dependencies', next: '4.17.21' },
  { name: 'vitest', section: 'devDependencies', next: '1.6.0' },
]);
const reparsed = JSON.parse(out);
assert.equal(reparsed.dependencies.lodash, '^4.17.21');
assert.equal(reparsed.devDependencies.vitest, '~1.6.0');
assert.equal(reparsed.dependencies.local, 'file:../x', 'untouched entries survive');
assert.ok(out.endsWith('\n'), 'trailing newline preserved');

// --- requirements.txt -----------------------------------------------------
const req = [
  '# deps',
  'requests==2.28.0',
  'django[bcrypt]==4.1.0  # web',
  'flask>=2.0',
  '-r other.txt',
  'pkg @ https://example.com/pkg.whl',
  'numpy==1.24.0 ; python_version >= "3.9"',
  '',
].join('\n');

const reqDeps = parseManifest('requirements.txt', req);
assert.deepEqual(reqDeps.map((d) => d.name), ['requests', 'django', 'numpy']);

const reqOut = applyUpdates('requirements.txt', req, [
  { ...reqDeps[0], next: '2.31.0' },
  { ...reqDeps[1], next: '5.0.1' },
  { ...reqDeps[2], next: '1.26.4' },
]);
assert.ok(reqOut.includes('requests==2.31.0'));
assert.ok(reqOut.includes('django[bcrypt]==5.0.1  # web'), 'inline comment kept');
assert.ok(reqOut.includes('numpy==1.26.4 ; python_version >= "3.9"'), 'marker kept');
assert.ok(reqOut.includes('flask>=2.0'), 'non-pinned line untouched');

console.log('All smoke tests passed.');
