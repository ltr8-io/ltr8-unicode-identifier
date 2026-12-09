// Compares the answers the ports gave: every pair of ports, every mode.
//
//   node compare.mjs <host Unicode version> <output directory> <port> <port> ...
//
// Two ports differing is a finding unless docs/differences.md says they differ there on purpose. Each such
// difference is a rule below, naming the entry of that document it stands for: a rule with no entry, or an entry
// that changes answers with no rule, is a mistake in this repository.

import { readFileSync } from 'node:fs';
import { join } from 'node:path';

/** The versions the drivers force, in the order of their v0, v1, v2: the ones every port carries. */
const FORCED = ['16.0', '17.0', '18.0'];

const [, , HOST, OUT, ...PORTS] = process.argv;
const SHOWN = 8;

const lines = (port, mode) =>
  readFileSync(join(OUT, `${port}-${mode}.out`), 'utf8')
    .split('\n')
    .filter((line) => line.length > 0);

const forcedIsNotTheHosts = (index) => FORCED[Number(index)] !== HOST;
const involves = (pair, port) => pair.includes(port);

/**
 * The differences that are deliberate. `texts(pair, a, b)` and `codepoints(pair, property)` say whether a
 * difference is this rule's.
 */
const RULES = [
  {
    name: 'script-extensions-under-a-forced-version',
    entry: 'Script_Extensions under a forced version',
    // The scripts of a text end the line in brackets. Only that list may differ: a level or an admission that
    // differs is reported, the rule saying nothing of them.
    texts(pair, a, b) {
      const key = /^\d+ v(\d) level /.exec(a);
      if (!involves(pair, 'typescript') || key === null || !forcedIsNotTheHosts(key[1])) return false;
      const answers = (line) => line.slice(0, line.lastIndexOf(' ['));
      return answers(a) === answers(b);
    },
    codepoints(pair, property) {
      const key = /^scx(\d)$/.exec(property);
      return involves(pair, 'typescript') && key !== null && forcedIsNotTheHosts(key[1]);
    },
  },
];

let unexpected = 0;
const allowed = new Map();
const allow = (rule) => allowed.set(rule.name, (allowed.get(rule.name) ?? 0) + 1);

function report(pair, mode, what, shown) {
  unexpected++;
  console.log(`\n${pair.join(' and ')} differ in ${mode}: ${what}`);
  for (const line of shown) console.log(`  ${line}`);
}

/** Line for line: a text's answers are on the same line in every port's output. */
function compareAligned(pair, mode, a, b) {
  if (a.length !== b.length) {
    report(pair, mode, `${a.length} lines and ${b.length}`, []);
    return;
  }
  const found = [];
  let count = 0;
  for (let i = 0; i < a.length; i++) {
    if (a[i] === b[i]) continue;
    const rule = mode === 'texts' ? RULES.find((each) => each.texts(pair, a[i], b[i])) : undefined;
    if (rule !== undefined) {
      allow(rule);
      continue;
    }
    count++;
    if (found.length < SHOWN) found.push(`${pair[0]}: ${a[i]}`, `${pair[1]}: ${b[i]}`);
  }
  if (count > 0) report(pair, mode, `${count} lines, the first ${Math.min(count, SHOWN)} shown`, found);
}

/** Property by property: a property's answer over every code point is its runs, which differ in number. */
function compareCodePoints(pair, a, b) {
  const byProperty = (all) => {
    const map = new Map();
    for (const line of all) {
      const property = line.slice(0, line.indexOf(' '));
      if (!map.has(property)) map.set(property, []);
      map.get(property).push(line);
    }
    return map;
  };
  const first = byProperty(a);
  const second = byProperty(b);
  for (const property of new Set([...first.keys(), ...second.keys()])) {
    const mine = first.get(property) ?? [];
    const theirs = second.get(property) ?? [];
    if (mine.join('\n') === theirs.join('\n')) continue;
    const rule = RULES.find((each) => each.codepoints(pair, property));
    if (rule !== undefined) {
      allow(rule);
      continue;
    }
    const other = new Set(theirs);
    const own = new Set(mine);
    const found = [
      ...mine.filter((line) => !other.has(line)).slice(0, SHOWN / 2).map((line) => `${pair[0]}: ${line}`),
      ...theirs.filter((line) => !own.has(line)).slice(0, SHOWN / 2).map((line) => `${pair[1]}: ${line}`),
    ];
    report(pair, 'codepoints', `the property ${property}`, found);
  }
}

for (let i = 0; i < PORTS.length; i++) {
  for (let j = i + 1; j < PORTS.length; j++) {
    const pair = [PORTS[i], PORTS[j]];
    compareAligned(pair, 'texts', lines(pair[0], 'texts'), lines(pair[1], 'texts'));
    compareAligned(pair, 'incoherence', lines(pair[0], 'incoherence'), lines(pair[1], 'incoherence'));
    compareCodePoints(pair, lines(pair[0], 'codepoints'), lines(pair[1], 'codepoints'));
  }
}

console.log(`\nHosts of Unicode ${HOST}: ${PORTS.join(', ')}.`);
for (const rule of RULES) {
  const count = allowed.get(rule.name) ?? 0;
  if (count > 0) console.log(`  ${count} differences are deliberate: ${rule.entry} (docs/differences.md).`);
}
if (unexpected > 0) {
  console.log(`  ${unexpected} comparisons found differences that no entry of docs/differences.md covers.`);
  process.exit(1);
}
console.log('  The ports answer alike otherwise.');
