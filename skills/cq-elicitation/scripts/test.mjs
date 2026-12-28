// Run only the bundled synthetic fixture against a local engine checkout.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const packages = resolve(process.argv[2], 'packages');
const use = file => import(pathToFileURL(resolve(packages, file)));
const { Store } = createRequire(resolve(packages, 'core/package.json'))('oxigraph');
const { readConfig, loadProject } = await use('axioth/src/cq/load.mjs');
const { analyze } = await use('core/src/cq/analyze.mjs');
const { readManifest } = await use('core/src/cq/verdict.mjs');
const { runAll, loadFiles, outcomeOf } = await use('core/src/cq/run.mjs');
const root = new URL('../examples/music/', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const project = await loadProject(await readConfig(fileURLToPath(new URL('config.json', root))));
const analysis = analyze(project);
assert.deepEqual(analysis.problems.filter(p => p.level === 'error'), []);
const manifestPath = 'queries/manifest.json';
const list = readManifest(read(manifestPath));
assert.deepEqual(list, project.questions);
assert.equal(list.length, 3);
const files = ['ontology', 'data'].map(kind => ({kind, path: kind+'.ttl', text: read(kind+'.ttl')}));
for (const {file} of list) files.push({kind:'query', path:'queries/'+file, text:project.queries[file]});
const store = new Store();
assert.deepEqual(loadFiles(store, files).errors, []);
const ownNs = 'https://example.org/music/';
const run = () => runAll({store, files, manifestPath, list, ownNs, shapes:{}, core:{results:[]}});
const { results } = run();
assert.equal(results.length, list.length);
for (const result of results) {
  console.log(result.id, result.actual, result.error || '');
  assert.equal(result.ok, true);
  assert.equal(result.implemented, false);
  assert.equal(outcomeOf(result), 'todo');
}
const totals = () => store.query(project.queries['CQ-01.rq']).map(row =>
  ['s','total','monthly','status'].map(k => row.get(k)?.value.replace(ownNs,'')).join('|')).sort();
assert.deepEqual(totals(), ['A|100|100|match','B|100|90|mismatch','C|80|80|missing','D|30||missing','E|0|0|match']);
store.update(`PREFIX m: <${ownNs}> INSERT DATA { m:C02 m:amount 0 . m:D m:monthly 31 }`);
assert.deepEqual(totals().slice(2,4), ['C|80|80|match','D|30|31|mismatch']);
assert.deepEqual(run().results.map(r => r.ok), [false,false,true]);
console.log('Fixture and negative controls passed');
