// Compares the answers the ports gave: every pair of ports, every mode.
//
//   node compare.mjs <host Unicode version> <output directory> <port> <port> ...
//
// Two ports differing is a finding unless docs/differences.md says they differ there on purpose. Each such
// difference is a rule below, naming the entry of that document it stands for: a rule with no entry, or an entry
// that changes answers with no rule, is a mistake in this repository.

import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

/** The versions the drivers force, in the order of their v0, v1, v2 and on: the ones every port carries. */
const FORCED = ['15.0', '15.1', '16.0', '17.0', '18.0'];

const [, , HOST, OUT, ...PORTS] = process.argv;
const SHOWN = 8;

const lines = (port, mode) =>
  readFileSync(join(OUT, `${port}-${mode}.out`), 'utf8')
    .split('\n')
    .filter((line) => line.length > 0);

const forcedIsNotTheHosts = (index) => FORCED[Number(index)] !== HOST;
const involves = (pair, port) => pair.includes(port);

/** The texts of corpus.txt, the number of each being its line's. */
const TEXTS = readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'corpus.txt'), 'utf8')
  .split('\n')
  .filter((line) => line.length > 0)
  .map((line) => (line === '-' ? '' : String.fromCharCode(...line.split(' ').map((unit) => parseInt(unit, 16)))));

/** The code points on which two ports' runs of one property differ. */
function differing(mine, theirs) {
  const runs = (all) =>
    all.map((line) => {
      const [, first, last, ...value] = line.split(' ');
      return { first: parseInt(first, 16), last: parseInt(last, 16), value: value.join(' ') };
    });
  const [a, b] = [runs(mine), runs(theirs)];
  const found = new Set();
  for (let i = 0, j = 0; i < a.length && j < b.length; ) {
    if (a[i].value !== b[j].value) {
      for (let cp = Math.max(a[i].first, b[j].first); cp <= Math.min(a[i].last, b[j].last); cp++) found.add(cp);
    }
    if (a[i].last < b[j].last) i++;
    else j++;
  }
  return found;
}

const scriptExtensionsDiffering = new Map();

/** The code points whose Script_Extensions two ports answer differently under a forced version. */
function scriptExtensionsThatDiffer(pair, index) {
  const key = `${pair.join()} ${index}`;
  if (!scriptExtensionsDiffering.has(key)) {
    const of = (port) => lines(port, 'codepoints').filter((line) => line.startsWith(`scx${index} `));
    scriptExtensionsDiffering.set(key, differing(of(pair[0]), of(pair[1])));
  }
  return scriptExtensionsDiffering.get(key);
}

const isJoiner = (codePoint) => codePoint === 0x200c || codePoint === 0x200d;

/**
 * Whether what stops a name at `end` is a joiner: one there, or after a medial character there, which is part of a
 * name only before a Continue character. The space is the one medial of the drivers' profiles that hold a joiner.
 */
const stoppedByJoiner = (text, end) =>
  isJoiner(text.charCodeAt(end)) || (text[end] === ' ' && isJoiner(text.charCodeAt(end + 1)));

/**
 * The differences that are deliberate. `texts(pair, a, b)` says whether a line's difference is this rule's, and
 * `codepoints(pair, property, a, b)` whether a property's is, `a` and `b` being its runs.
 */
const RULES = [
  {
    name: 'script-extensions-under-a-forced-version',
    entry: 'Script_Extensions under a forced version',
    // The scripts of a text, its level and what a level admits may differ, and only of a text holding a character
    // whose Script_Extensions the two answer differently: of any other they are reported. The restricted character
    // a profile's line begins with turns on no script, and may not differ.
    texts(pair, a, b) {
      const key = /^(\d+) v(\d) (level|p\d) (\S+)/.exec(a);
      if (!involves(pair, 'typescript') || key === null || !forcedIsNotTheHosts(key[2])) return false;
      if (key[3] !== 'level' && !b.startsWith(`${key[0]} `)) return false;
      const changed = scriptExtensionsThatDiffer(pair, key[2]);
      return Array.from(TEXTS[Number(key[1])]).some((character) => changed.has(character.codePointAt(0)));
    },
    codepoints(pair, property) {
      const key = /^scx(\d)$/.exec(property);
      return involves(pair, 'typescript') && key !== null && forcedIsNotTheHosts(key[1]);
    },
  },
  {
    name: 'joiners-on-a-host-of-15.0',
    entry: 'The joiners on a host of Unicode 15.0',
    // Where the Java meets a joiner as a Continue character the other port refuses it, and ends a name there. A
    // refusal or an end at any other place is reported.
    texts(pair, a, b) {
      if (HOST !== '15.0' || !involves(pair, 'java')) return false;
      const [java, other] = (pair[0] === 'java' ? [a, b] : [b, a]).map((line) =>
        /^(\d+) p\d (\w+@(-?\d+):(-?\d+)|-) ends (\S+)$/.exec(line),
      );
      if (java === null || other === null) return false;
      const text = TEXTS[Number(java[1])];
      if (java[2] !== other[2]) {
        const at = Number(other[3]);
        if (!other[2].startsWith('NOT_IDENTIFIER_CHARACTER@') || !isJoiner(text.codePointAt(at))) return false;
        if (java[2] !== '-' && Number(java[3]) < at) return false;
      }
      const ends = java[5].split(',').map(Number);
      return other[5]
        .split(',')
        .map(Number)
        .every((end, from) => end === ends[from] || (end > from && end < ends[from] && stoppedByJoiner(text, end)));
    },
    codepoints(pair, property, a, b) {
      if (HOST !== '15.0' || !involves(pair, 'java') || !/^(xidc|idc|p\d)$/.test(property)) return false;
      return [...differing(a, b)].every(isJoiner);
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
    const rule = RULES.find((each) => each.codepoints(pair, property, mine, theirs));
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
