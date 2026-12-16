// The TypeScript port's driver: what conformance/README.md asks of every port, answered by the built library.
//
//   node driver.mjs <port directory> <mode> <output file> <corpus.txt> <declarations.json> <lengths.json>
//
// <mode> is version, texts, incoherence, codepoints or parser. The port is built first (npm run build): this reads
// its dist/.
import { readFileSync, createWriteStream } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const [, , PORT, MODE, OUTPUT, CORPUS, DECLARATIONS, LENGTHS] = process.argv;
const L = await import(pathToFileURL(resolve(PORT, 'dist/index.js')).href);

const out = createWriteStream(OUTPUT);
const w = (s) => out.write(s + '\n');
const hex = (t) => (t.length === 0 ? '-' : Array.from({ length: t.length }, (_, i) => t.charCodeAt(i).toString(16)).join(' '));
const VERSIONS = ['15.0', '15.1', '16.0', '17.0', '18.0'];
const U = VERSIONS.map((v) => L.unicodeOf(v));
const FORMS = ['NONE', 'NFC', 'NFD', 'NFKC', 'NFKD', 'NFKC_CASEFOLD', 'ASCII_CASEFOLD'];
const LEVELS = L.RESTRICTION_LEVELS;
const P = [
  L.identifierProfile(),
  L.identifierProfile({ startAdd: '_', normalization: 'NFKC_CASEFOLD' }),
  L.identifierProfile({ start: 'ASCII', continue: 'ASCII', medial: '-.' }),
  L.identifierProfile({ start: 'NONE', continue: 'NONE', startAdd: '$', continueAdd: '$0', medial: '.' }),
  L.identifierProfile({ start: 'ID', continue: 'ID', exclude: '_', normalization: 'NFD' }),
  L.identifierProfile({ medial: ' ', normalization: 'NONE' }),
  L.identifierProfile({ continueAdd: 'ǀ-', normalization: 'NFKC' }),
];
const corpus = () => readFileSync(CORPUS, 'utf8').split('\n').filter((l) => l.length > 0)
  .map((l) => (l === '-' ? '' : l.split(' ').map((h) => String.fromCharCode(parseInt(h, 16))).join('')));
const viol = (v) => (v === undefined ? '-' : `${v.rule}@${v.index ?? -1}:${v.codePoint ?? -1}`);
const scr = (ids) => [...ids].map((s) => s.toUpperCase()).sort().join(',');
const bits = (f) => LEVELS.map((l) => (f(l) ? '1' : '0')).join('');
const C1 = [['Latin', 'Cyrillic']];
const C2 = [['Latin', 'Greek'], ['Han', 'Thai']];
const C3 = [[]];

if (MODE === 'version') {
  w(L.unicodeRuntime().version);
} else if (MODE === 'texts') {
  const texts = corpus();
  texts.forEach((t, i) => {
    w(`${i} forms ${FORMS.map((f) => hex(L.normalize(f, t))).join(' | ')}`);
    w(`${i} isnorm ${FORMS.map((f) => (L.isNormalized(f, t) ? '1' : '0')).join('')}`);
    w(`${i} direct ${[L.nfc(t), L.nfd(t), L.nfkc(t), L.nfkd(t), L.nfkcCasefold(t), L.asciiCasefold(t)].map(hex).join(' | ')} ${L.isNfc(t) ? 1 : 0}`);
    U.forEach((u, k) => {
      w(`${i} v${k} skel ${hex(u.skeleton(t))}`);
      w(`${i} v${k} level ${u.restrictionLevel(t)} ${bits((l) => u.admits(l, t))} ${bits((l) => u.admits(l, t, C1))} ${bits((l) => u.admits(l, t, C2))} ${bits((l) => u.admits(l, t, C3))} [${scr(u.scripts(t))}]`);
      P.forEach((p, j) => {
        w(`${i} v${k} p${j} ${viol(u.restrictedCharacter(t, p))} ${u.restrictionLevel(t, p)} ${bits((l) => u.admits(l, t, p))}`);
      });
    });
    P.forEach((p, j) => {
      const ends = [];
      for (let from = 0; from <= t.length; from++) ends.push(L.identifierEnd(p, t, from));
      w(`${i} p${j} ${viol(L.identifierViolation(p, t))} ends ${ends.join(',')}`);
    });
    const n = L.nfc(t);
    let jp = '';
    for (let at = 0; at < n.length; at++) jp += L.joinerPermitted(n, at) ? '1' : '0';
    w(`${i} joiner ${jp}`);
    const other = texts[(i + 1) % texts.length];
    w(`${i} confusable ${U.map((u) => (u.confusable(t, other) ? '1' : '0')).join('')}`);
    if (i % 7 === 0) {
      for (const size of [5, 24]) {
        const names = [];
        for (let k = 0; k < size; k++) names.push(texts[(i + k * 3) % texts.length]);
        U.forEach((u, k) => {
          const c = u.firstCollision(names);
          const scope = u.confusableScope();
          const log = names.map((nm) => {
            const look = scope.lookAlike(nm);
            const added = scope.add(nm);
            return `${look === undefined ? '-' : hex(look)}/${added === undefined ? '-' : hex(added.first) + '>' + hex(added.second)}/${scope.size()}`;
          });
          w(`${i} v${k} collision${size} ${c === undefined ? '-' : hex(c.first) + ' > ' + hex(c.second)} ; ${log.join(' ; ')}`);
        });
      }
    }
  });
} else if (MODE === 'incoherence') {
  const decls = JSON.parse(readFileSync(DECLARATIONS, 'utf8'));
  decls.forEach((d, i) => {
    const profile = L.identifierProfileOf({ start: d.start, continue: d.cont, startAdd: d.startAdd, continueAdd: d.continueAdd, medial: d.medial, exclude: d.exclude, normalization: 'NFC' });
    let built = 'ok';
    try { L.identifierProfile({ start: d.start, continue: d.cont, startAdd: d.startAdd, continueAdd: d.continueAdd, medial: d.medial, exclude: d.exclude }); } catch (e) { built = e.constructor.name === 'RangeError' ? 'refused' : 'other:' + e.constructor.name; }
    w(`${i} ${built} ${L.profileIncoherence(profile).map(viol).join(' ; ')}`);
  });
} else if (MODE === 'codepoints') {
  const runs = (name, f) => {
    let start = 0, value = f(0);
    for (let cp = 1; cp <= 0x110000; cp++) {
      const v = cp === 0x110000 ? null : f(cp);
      if (v !== value) { w(`${name} ${start.toString(16)} ${(cp - 1).toString(16)} ${value}`); start = cp; value = v; }
    }
  };
  const s = (cp) => (cp >= 0xd800 && cp <= 0xdfff ? String.fromCharCode(cp) : String.fromCodePoint(cp));
  const same = (cp, t) => (t === s(cp) ? '=' : hex(t));
  const b = (x) => (x ? '1' : '0');
  runs('xids', (cp) => b(L.isXidStart(cp)));
  runs('xidc', (cp) => b(L.isXidContinue(cp)));
  runs('ids', (cp) => b(L.isIdStart(cp)));
  runs('idc', (cp) => b(L.isIdContinue(cp)));
  runs('di', (cp) => b(L.isDefaultIgnorable(cp)));
  runs('ws', (cp) => b(L.isWhitespace(cp)));
  runs('pws', (cp) => b(L.isPatternWhitespace(cp)));
  runs('jt', (cp) => L.joiningType(cp));
  runs('vir', (cp) => b(L.isVirama(cp)));
  U.forEach((u, k) => runs(`allowed${k}`, (cp) => b(u.isIdentifierAllowed(cp))));
  runs('script', (cp) => L.scriptOf(cp).toUpperCase());
  U.forEach((u, k) => runs(`scx${k}`, (cp) => scr(u.scriptExtensions(cp))));
  U.forEach((u, k) => runs(`skel${k}`, (cp) => same(cp, u.skeleton(s(cp)))));
  U.forEach((u, k) => runs(`level${k}`, (cp) => u.restrictionLevel(s(cp))));
  runs('nfkccf', (cp) => same(cp, L.nfkcCasefold(s(cp))));
  runs('nfc', (cp) => same(cp, L.nfc(s(cp))));
  runs('nfd', (cp) => same(cp, L.nfd(s(cp))));
  runs('nfkc', (cp) => same(cp, L.nfkc(s(cp))));
  runs('nfkd', (cp) => same(cp, L.nfkd(s(cp))));
  P.forEach((p, j) => runs(`p${j}`, (cp) => b(L.profileStart(p, cp)) + b(L.profileContinue(p, cp)) + b(L.profileMedial(p, cp)) + b(L.profileAdmits(p, cp)) + b(L.profileAdds(p, cp))));
} else if (MODE === 'parser' && L.identifierParser === undefined) {
  // A port with no parser of identifiers says so, in place of its answers.
  w('none');
} else if (MODE === 'parser') {
  // An index into the text counts its code points, a lone surrogate being one.
  // An index that splits a pair is a defect of the port, and the driver stops on it.
  const codePoints = (t, units) => {
    const c = t.charCodeAt(units);
    if (c >= 0xdc00 && c < 0xe000 && units > 0 && t.charCodeAt(units - 1) >= 0xd800 && t.charCodeAt(units - 1) < 0xdc00)
      throw new Error(`the index ${units} splits a pair`);
    return Array.from(t.slice(0, units)).length;
  };
  const refused = (t, { rule, index, constraint, limit }) =>
    constraint ?? `${limit ?? rule}@${codePoints(t, index)}`;
  const holdsLoneSurrogate = (t) =>
    /[\ud800-\udbff](?![\udc00-\udfff])|(?<![\ud800-\udbff])[\udc00-\udfff]/.test(t);
  // The line of one text: what each entry point answers, and where the text judged has a joiner, if it is permitted.
  const answers = (parser, t) => {
    let judged = t;
    let parsed;
    try {
      judged = parser.parse(t);
      parsed = `= ${hex(judged)}`;
    } catch (e) {
      if (e instanceof L.IdentifierSyntaxError) {
        // The refusal holds no value: the form of the text is the value judged, but for a text with a lone surrogate.
        judged = holdsLoneSurrogate(t) ? t : L.normalize(parser.options.profile.normalization, t);
        parsed = refused(t, e);
      } else if (e instanceof L.IdentifierConstraintError || e instanceof L.IdentifierLimitError) parsed = refused(t, e);
      else throw e;
    }
    let joiners = '';
    for (let i = 0; i < judged.length; i++) {
      if (judged[i] === '\u200c' || judged[i] === '\u200d') joiners += L.joinerPermitted(judged, i) ? '1' : '0';
    }
    const tried = parser.tryParse(t);
    const refusal = parser.refusal(t);
    return [
      parsed,
      tried === undefined ? '-' : `= ${hex(tried)}`,
      parser.isValid(t) ? 1 : 0,
      refusal === undefined ? '-' : refused(t, refusal),
      joiners,
    ].join(' | ');
  };
  JSON.parse(readFileSync(LENGTHS, 'utf8')).forEach(({ profile, text, ...lengths }, row) => {
    const runs = text.split(' ').filter((run) => run.length > 0).map((run) => run.split('*'));
    const units = (run) => String.fromCharCode(...run.split('.').map((unit) => parseInt(unit, 16)));
    const t = runs.map(([run, count]) => units(run).repeat(Number(count))).join('');
    let parser;
    try { parser = L.identifierParser({ profile: P[profile], ...lengths }); } catch (e) { if (!(e instanceof RangeError)) throw e; }
    w(`length ${row} ${parser === undefined ? 'no parser' : answers(parser, t)}`);
  });
  const parsers = P.map((profile) => L.identifierParser({ profile }));
  corpus().forEach((t, i) => parsers.forEach((parser, j) => w(`${i} p${j} ${answers(parser, t)}`)));
} else {
  throw new Error(`no such mode: ${MODE}`);
}
out.end();
