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

/** A text from its UTF-16 code units in hex, `-` for the empty one. */
const textOf = (units) =>
  units === '-' ? '' : String.fromCharCode(...units.split(' ').map((unit) => parseInt(unit, 16)));

/** The texts of corpus.txt, the number of each being its line's. */
const TEXTS = readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'corpus.txt'), 'utf8')
  .split('\n')
  .filter((line) => line.length > 0)
  .map(textOf);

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

/** Whether a port has no parser of identifiers, which its driver says with one line in place of its answers. */
const hasNoParser = (port) => lines(port, 'parser').join() === 'none';
const lacksParser = (pair) => pair.some(hasNoParser);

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

/** Whether a version is on the host's side of 16.0, which gave many characters that already existed other scripts. */
const onTheHostsSideOf16 = (version) => (Number(version) < 16) === (Number(HOST) < 16);

const isJoiner = (codePoint) => codePoint === 0x200c || codePoint === 0x200d;

/**
 * Whether what stops a name at `end` is a joiner: one there, or after a medial character there, which is part of a
 * name only before a Continue character. The space is the one medial of the drivers' profiles that hold a joiner.
 */
const stoppedByJoiner = (text, end) =>
  isJoiner(text.charCodeAt(end)) || (text[end] === ' ' && isJoiner(text.charCodeAt(end + 1)));

/** Where a port permits a joiner: the answers of its `joiner` line, the text's joiners in order. */
const joinersPermitted = new Map();

/** Whether each joiner of a text is in a context UTS #39 permits, by a port's answer, with the joiner's index. */
function joinersOf(port, number) {
  if (!joinersPermitted.has(port)) {
    const all = lines(port, 'texts').map((line) => /^(\d+) joiner (\d*)$/.exec(line));
    joinersPermitted.set(port, new Map(all.filter((line) => line !== null).map((line) => [Number(line[1]), line[2]])));
  }
  // The line is of the text in NFC, which moves no joiner past another and neither adds nor removes one.
  const answers = joinersPermitted.get(port).get(number);
  const places = (text) => [...text.matchAll(/[\u200c\u200d]/g)].map((match) => match.index);
  const composed = places(TEXTS[number].normalize('NFC'));
  return places(TEXTS[number]).map((at, nth) => ({ at, permitted: answers[composed[nth]] === '1' }));
}

/** The profiles of the drivers whose Continue characters are XID_Continue or ID_Continue. */
const BUILT_ON_A_PROPERTY = ['p0', 'p1', 'p4', 'p5', 'p6'];

/** The same whose form keeps a joiner. NFKC_Casefold, p1's, removes it, so a parser of p1 never meets one. */
const KEEPING_A_JOINER = BUILT_ON_A_PROPERTY.filter((each) => each !== 'p1');

/** The profile two lines ask of one text, or undefined where they are not of one text and one profile. */
function profileOfBoth(a, b) {
  const [asked, also] = [a, b].map((line) => /^\d+ (p\d) /.exec(line));
  return asked !== null && asked[0] === also?.[0] ? asked[1] : undefined;
}

/**
 * A line of `parser` for a text of the corpus: what a parser answers, the text it judged, and that text's joiners.
 * Undefined where the parser's four ways in disagree, or where a refusal carries a value that is the text.
 */
function parsed(line) {
  const of = /^(\d+) p\d (?:= (?<read>[^|]+) \| = \k<read> \| 1 \| -|(?<refused>(?<rule>\w+)@(?<at>\d+)(?: of (?<value>[^|]+))?) \| - \| 0 \| \k<refused>) \| (?<joiners>[01]*)$/.exec(line);
  if (of === null) return undefined;
  const { read, rule, at, value, joiners } = of.groups;
  if (value !== undefined && textOf(value) === TEXTS[Number(of[1])]) return undefined;
  const judged = read ?? value;
  return {
    rule,
    at: Number(at),
    judged: judged === undefined ? TEXTS[Number(of[1])] : textOf(judged),
    permitted: [...joiners].map((each) => each === '1'),
  };
}

/** Whether a text holds a surrogate that is half of no pair. */
const holdsLoneSurrogate = (text) =>
  /[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/.test(text);

/** A line of `texts` that a port could not ask: the question's key, the text's number and the question. */
const unasked = (line) => /^((\d+)(?: v\d)? (\w+)) unasked$/.exec(line);

/**
 * The texts a line of `texts` is asked of: the text, the next one as well for `confusable`, and for a collision of n
 * names the text numbered i and those 3, 6 and on after it, from the first again past the last.
 */
function askedOf(number, question) {
  if (question === 'confusable') return [number, (number + 1) % TEXTS.length];
  const collision = /^collision(\d+)$/.exec(question);
  if (collision === null) return [number];
  return Array.from({ length: Number(collision[1]) }, (_, k) => (number + k * 3) % TEXTS.length);
}

/** The ports whose strings keep the halves of a pair apart, and the ports whose strings read them as a pair. */
const KEEPING_APART = ['go', 'python'];
const READING_PAIRS = ['java', 'typescript'];
/** Whether a pair of ports is one that keeps the halves apart and one that does not. */
const halvesPair = (pair) =>
  pair.some((port) => KEEPING_APART.includes(port)) && pair.some((port) => READING_PAIRS.includes(port));

/** A text from the lone surrogate to the lone one that ends it, with ignorables between: halves that may come together. */
const HALVES_OF_A_PAIR = /^[\ud800-\udbff]\p{Default_Ignorable_Code_Point}+[\udc00-\udfff]$/u;

/** The UTF-16 code units of a text in hex, as the drivers write them. */
const unitsOf = (text) =>
  text === '' ? '-' : Array.from({ length: text.length }, (_, i) => text.charCodeAt(i).toString(16)).join(' ');

/**
 * The rows of `lengths.json` whose greatest length is 0, and whose least is none that every port refuses,
 * by the numbers `parser` gives them.
 */
const ZERO_GREATEST = JSON.parse(readFileSync(join(dirname(fileURLToPath(import.meta.url)), 'lengths.json'), 'utf8'))
  .map((row, index) => (row.maxLength === 0 && !(row.minLength < 0) ? index : -1))
  .filter((index) => index >= 0);

/** The ports whose strings are UTF-8, and hold a lone surrogate as the three bytes UTF-8 would give it. */
const UTF8_STRINGS = ['go', 'rust'];

/**
 * The rows of `lengths.json` that hold lone surrogates after `a` and are counted in UTF-8 octets by the drivers of
 * the ports of UTF-8 strings: what each of the two kinds of port answers. A lone surrogate counts three maximal
 * subparts there, and one in the others.
 */
const SURROGATE_ROWS = new Map([
  [146, { octets: 'MAX_LENGTH', code: 'NOT_IDENTIFIER_CHARACTER@2' }],
  [147, { octets: 'NOT_IDENTIFIER_CHARACTER@1', code: 'MIN_LENGTH' }],
  [150, { octets: 'MAX_LENGTH', code: 'NOT_IDENTIFIER_CHARACTER@2' }],
  [151, { octets: 'NOT_IDENTIFIER_CHARACTER@1', code: 'MIN_LENGTH' }],
]);

/** A line of `parser` for a row of `lengths.json` that is refused for one reason, by the row and the reason. */
const refusedLine = (row, reason) => `length ${row} ${reason} | - | 0 | ${reason} | `;

/** Whether a pair is a port of UTF-8 strings and one that is not. */
const utf8Pair = (pair) => pair.filter((port) => UTF8_STRINGS.includes(port)).length === 1;

/**
 * The differences that are deliberate. `texts(pair, a, b)` and `parser(pair, a, b)` say whether a line's difference
 * is this rule's, and `codepoints(pair, property, a, b)` whether a property's is, `a` and `b` being its runs.
 * `required(pair)`, where a rule has it, gives the questions on which the two must differ so, by mode. One of them
 * on which nothing differs is reported.
 */
const RULES = [
  {
    name: 'unasked-of-a-lone-surrogate',
    entry: 'A text with no UTF-8, in Rust',
    // A port whose text holds no lone surrogate writes `unasked` in place of an answer it cannot be asked: of a text
    // that holds one, of a pair or a list of names of which one holds one, and at U+D800 to U+DFFF. That alone may
    // differ. An `unasked` of any other text or code point is reported, and so is any other line of such a text.
    texts(pair, a, b) {
      if (!involves(pair, 'rust')) return false;
      const [line, other] = pair[0] === 'rust' ? [a, b] : [b, a];
      const key = unasked(line);
      if (key === null || !other.startsWith(`${key[1]} `)) return false;
      return askedOf(Number(key[2]), key[3]).some((number) => holdsLoneSurrogate(TEXTS[number]));
    },
    codepoints(pair, property, a, b) {
      if (!involves(pair, 'rust')) return false;
      const [rust, other] = pair[0] === 'rust' ? [a, b] : [b, a];
      const whole = `${property} d800 dfff unasked`;
      const split = other.flatMap((line) => {
        const [, f, l, ...v] = line.split(' ');
        const [first, last, value] = [parseInt(f, 16), parseInt(l, 16), v.join(' ')];
        const runs = [];
        if (first < 0xd800) runs.push(`${property} ${f} ${Math.min(last, 0xd7ff).toString(16)} ${value}`);
        if (first <= 0xd800 && last >= 0xd800) runs.push(whole);
        if (last > 0xdfff) runs.push(`${property} ${Math.max(first, 0xe000).toString(16)} ${l} ${value}`);
        return runs;
      });
      return rust.join('\n') === split.join('\n');
    },
  },
  {
    name: 'lone-surrogates-counted-in-utf-8-in-go-and-rust',
    entry: 'A lone surrogate counted in UTF-8, in Go and Rust',
    // A Go or a Rust string holds no lone surrogate, and its driver gives one as the three bytes UTF-8 would give it,
    // each a maximal subpart that counts one. Of the rows of `lengths.json` that hold lone surrogates after `a`, four
    // stand where three and one differ: 146 and 150, a length refused in the Go or the Rust and the surrogate in the
    // other; 147 and 151, the surrogate refused and a least length. Those four lines differ so, and no other.
    required(pair) {
      return utf8Pair(pair) && !lacksParser(pair) ? { parser: [...SURROGATE_ROWS.keys()].map(String) } : {};
    },
    parser(pair, a, b) {
      if (!utf8Pair(pair)) return false;
      const [octets, code] = UTF8_STRINGS.includes(pair[0]) ? [a, b] : [b, a];
      const key = /^length (\d+) /.exec(octets);
      const row = key === null ? undefined : SURROGATE_ROWS.get(Number(key[1]));
      return row !== undefined && octets === refusedLine(key[1], row.octets) && code === refusedLine(key[1], row.code);
    },
  },
  {
    name: 'halves-of-a-pair-that-come-together',
    entry: 'Halves of a pair that come together, in Go and Python',
    // A text of a lone high surrogate, characters that are default ignorable, and a lone low one. The Java and the
    // TypeScript read the halves as a pair once a form or a skeleton has removed what stood between them, and
    // answer for it. A Go string holds them as six bytes that are no UTF-8, and a Python `str` as two lone
    // surrogates, and each leaves them as they are. So of such a text the Go and the Python answer the text with its
    // ignorables taken out, in the one place of each line that does it: the fold of `forms` and of `direct`, and
    // the skeletons of 15.1 and later, which are `v1` to `v4`. The rest of the line is the other port's, and no
    // other line, field or text may differ. The other port's place in the line is pinned too: it answers the pair
    // the halves have become, in the form NFKC for the fold and NFD for a skeleton, which neither of those
    // characters' skeletons changes further. The rule is of a port that keeps the halves apart against one that
    // does not: the Go against the Python is no pair of it, and the two must agree.
    required(pair) {
      return halvesPair(pair) ? { texts: ['forms', 'direct', 'v1', 'v2', 'v3', 'v4'] } : {};
    },
    texts(pair, a, b) {
      if (!halvesPair(pair)) return false;
      const [apartLine, other] = KEEPING_APART.includes(pair[0]) ? [a, b] : [b, a];
      const key = /^(\d+) (forms|direct|v([1-4]) skel) /.exec(apartLine);
      if (key === null || !other.startsWith(key[0])) return false;
      const text = TEXTS[Number(key[1])];
      if (!HALVES_OF_A_PAIR.test(text)) return false;
      const apart = text.replace(/\p{Default_Ignorable_Code_Point}/gu, '');
      const expected = unitsOf(apart);
      if (key[2] === 'forms' || key[2] === 'direct') {
        // The fold is the sixth form of `forms` and the fifth of `direct`, which has no NONE.
        const at = key[2] === 'forms' ? 5 : 4;
        const fields = other.slice(key[1].length + key[2].length + 2).split(' | ');
        if (fields.length <= at) return false;
        const together = unitsOf(apart.normalize('NFKC'));
        const own = key[2] === 'direct' && at === fields.length - 1 ? fields[at].replace(/ \d+$/, '') : fields[at];
        if (own !== together) return false;
        fields[at] = fields[at].replace(own, expected);
        return apartLine === `${key[1]} ${key[2]} ${fields.join(' | ')}`;
      }
      if (other !== `${key[1]} v${key[3]} skel ${unitsOf(apart.normalize('NFD'))}`) return false;
      return apartLine === `${key[1]} v${key[3]} skel ${expected}`;
    },
  },
  {
    name: 'greatest-length-of-0-in-go',
    entry: 'A greatest length of 0, in Go',
    // A row of `lengths.json` whose greatest length is 0 makes no parser in the other ports, and a parser of the
    // default in the Go, which reads "a" from it as it reads it of any parser of the plain profile: the same
    // answer on each of the two rows that have one.
    required(pair) {
      return involves(pair, 'go') && !lacksParser(pair) ? { parser: ZERO_GREATEST.map(String) } : {};
    },
    parser(pair, a, b) {
      if (!involves(pair, 'go')) return false;
      const [go, other] = pair[0] === 'go' ? [a, b] : [b, a];
      const key = /^length (\d+) /.exec(go);
      if (key === null || !ZERO_GREATEST.includes(Number(key[1]))) return false;
      return other === `length ${key[1]} no parser` && go === `length ${key[1]} = 61 | = 61 | 1 | - | `;
    },
  },
  {
    name: 'script-extensions-under-a-forced-version',
    entry: 'Script_Extensions under a forced version',
    // Only a text holding a character whose Script_Extensions the two answer differently may differ. Its scripts, the
    // list in brackets that ends a line, may under any version that is not the host's. Its level and what a level
    // admits may only where that version and the host are on the two sides of 16.0. The restricted character a
    // profile's line begins with turns on no script, and may not differ.
    texts(pair, a, b) {
      const key = /^(\d+) v(\d) (level|p\d) (\S+)/.exec(a);
      if (!involves(pair, 'typescript') || key === null || !forcedIsNotTheHosts(key[2])) return false;
      if (key[3] !== 'level' && !b.startsWith(`${key[0]} `)) return false;
      const answers = (line) => (key[3] === 'level' ? line.slice(0, line.lastIndexOf(' [')) : line);
      if (onTheHostsSideOf16(FORCED[Number(key[2])]) && answers(a) !== answers(b)) return false;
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
    // The two properties, and the profiles built on one. The rule allows no other to differ.
    required(pair) {
      if (HOST !== '15.0' || !involves(pair, 'java')) return {};
      const parser = lacksParser(pair) ? [] : KEEPING_A_JOINER;
      return { texts: BUILT_ON_A_PROPERTY, codepoints: ['xidc', 'idc', ...BUILT_ON_A_PROPERTY], parser };
    },
    // Where the Java meets a joiner as a Continue character the other port refuses it, and ends a name there. A
    // refusal or an end at any other place is reported. So is a Java that passes a joiner out of context, or that
    // refuses one in context.
    texts(pair, a, b) {
      if (HOST !== '15.0' || !involves(pair, 'java')) return false;
      if (!BUILT_ON_A_PROPERTY.includes(profileOfBoth(a, b))) return false;
      const [java, other] = (pair[0] === 'java' ? [a, b] : [b, a]).map((line) =>
        /^(\d+) p\d (\w+@(-?\d+):(-?\d+)|-) ends (\S+)$/.exec(line),
      );
      if (java === null || other === null) return false;
      const text = TEXTS[Number(java[1])];
      const until = java[2] === '-' ? text.length : Number(java[3]);
      const joiners = joinersOf(pair.find((port) => port !== 'java'), Number(java[1]));
      if (java[2] === other[2]) {
        // Alike only where neither reaches a joiner: the other port refuses the first it meets, as no Continue.
        const reached = (joiner) => joiner.at < until || (joiner.at === until && java[2].startsWith('JOINER_'));
        if (joiners.some(reached)) return false;
      } else {
        const at = Number(other[3]);
        if (!other[2].startsWith('NOT_IDENTIFIER_CHARACTER@') || !isJoiner(text.codePointAt(at))) return false;
        if (until < at) return false;
        if (joiners.some((joiner) => joiner.at < until && !joiner.permitted)) return false;
        const refused = joiners.find((joiner) => joiner.at === until);
        if (refused !== undefined && (refused.permitted || !java[2].startsWith('JOINER_OUT_OF_CONTEXT@'))) return false;
      }
      const ends = java[5].split(',').map(Number);
      return other[5]
        .split(',')
        .map(Number)
        .every((end, from) => end === ends[from] || (end > from && end < ends[from] && stoppedByJoiner(text, end)));
    },
    // The same of a parser, over the value it judged: the other port refuses the first joiner of it, and the Java
    // reads it or refuses something later, every joiner before that in a permitted context.
    parser(pair, a, b) {
      if (HOST !== '15.0' || !involves(pair, 'java')) return false;
      if (!KEEPING_A_JOINER.includes(profileOfBoth(a, b))) return false;
      const [java, other] = (pair[0] === 'java' ? [a, b] : [b, a]).map(parsed);
      if (java === undefined || other === undefined) return false;
      if (java.judged !== other.judged || java.permitted.join() !== other.permitted.join()) return false;
      const joiners = [...other.judged.matchAll(/[\u200c\u200d]/g)].map((match) => match.index);
      if (other.rule !== 'NOT_IDENTIFIER_CHARACTER' || other.at !== joiners[0]) return false;
      const until = java.rule === undefined ? java.judged.length : java.at;
      if (until < other.at || joiners.some((at, nth) => at < until && !java.permitted[nth])) return false;
      const refused = joiners.indexOf(until);
      return refused < 0 || (java.rule === 'JOINER_OUT_OF_CONTEXT' && !java.permitted[refused]);
    },
    codepoints(pair, property, a, b) {
      if (HOST !== '15.0' || !involves(pair, 'java')) return false;
      if (!['xidc', 'idc', ...BUILT_ON_A_PROPERTY].includes(property)) return false;
      return [...differing(a, b)].every(isJoiner);
    },
  },
];

let unexpected = 0;
const allowed = new Map();
const matched = new Set();

function allow(rule, pair, mode, question) {
  allowed.set(rule.name, (allowed.get(rule.name) ?? 0) + 1);
  matched.add(`${rule.name} ${pair.join()} ${mode} ${question}`);
}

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
    const rule = RULES.find((each) => each[mode]?.(pair, a[i], b[i]));
    if (rule !== undefined) {
      allow(rule, pair, mode, a[i].split(' ')[1]);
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
    const rule = RULES.find((each) => each.codepoints?.(pair, property, mine, theirs));
    if (rule !== undefined) {
      allow(rule, pair, 'codepoints', property);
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
    if (!lacksParser(pair)) compareAligned(pair, 'parser', lines(pair[0], 'parser'), lines(pair[1], 'parser'));
    for (const rule of RULES) {
      for (const [mode, questions] of Object.entries(rule.required?.(pair) ?? {})) {
        const alike = questions.filter((each) => !matched.has(`${rule.name} ${pair.join()} ${mode} ${each}`));
        if (alike.length === 0) continue;
        unexpected++;
        console.log(`\n${pair.join(' and ')} do not differ in ${mode} at ${alike.join(', ')}, as they are to:`);
        console.log(`  ${rule.entry} (docs/differences.md).`);
      }
    }
  }
}

console.log(`\nHosts of Unicode ${HOST}: ${PORTS.join(', ')}.`);
for (const rule of RULES) {
  const count = allowed.get(rule.name) ?? 0;
  if (count > 0) console.log(`  ${count} differences are deliberate: ${rule.entry} (docs/differences.md).`);
}
for (const port of PORTS.filter(hasNoParser)) {
  console.log(`  The ${port} has no parser of identifiers, and was not compared in it (docs/parser.md).`);
}
if (unexpected > 0) {
  console.log(`  ${unexpected} comparisons found what docs/differences.md does not say.`);
  process.exit(1);
}
console.log('  The ports answer alike otherwise.');
