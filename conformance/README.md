# Conformance

Two things hold a port to its answers.

- **The stated cases**, [`cases/`](cases/README.md), are of the parser of identifiers alone: a text
  and the answer, worked out from the standards. Each port's own test reads them, on every host it
  has, with no other port beside it. [`tools/`](tools/) writes and checks them.
- **The comparison** is of everything else too: the same questions asked of every port, on hosts of
  one Unicode version, and the answers compared. It says where two ports differ.

The rest of this page is the comparison. Together they are what "the ports agree" means.

```bash
python3 conformance/tools/check.py   # the cases, with no port: their form, and every answer again
```

The comparison has found what reading two ports side by side had not.

```bash
conformance/run.sh                   # every port under drivers/
conformance/run.sh java typescript   # the ports named
```

It ends `0` where the ports differ as [`docs/differences.md`](../docs/differences.md) says, `1`
where they do not, and `2` where no comparison could be made: a port that does not build,
or hosts of different Unicode versions.

## The hosts

A port answers as its host does, so the ports are compared on hosts that carry one Unicode
version, and the runner refuses any other pairing. Each driver chooses its port's host:

| Port       | Its host                                | Where the port is            |
| ---------- | --------------------------------------- | ---------------------------- |
| Java       | the `java` of `JAVA_HOME`, or the path's | `JAVA_PORT`, or the sibling directory |
| TypeScript | the `node` on the path                  | `TYPESCRIPT_PORT`, or the sibling directory |
| Go         | the `go` on the path, and `GOTOOLCHAIN` | `GO_PORT`, or the sibling directory |
| Python     | the `PYTHON`, or the `python3` on the path | `PYTHON_PORT`, or the sibling directory |
| Rust       | the port's own tables, of 18.0, built by the `cargo` on the path | `RUST_PORT`, or the sibling directory |

A Go of 1.26 carries Unicode 15.0 and one of 1.27 carries 17.0, and the forms of
`golang.org/x/text` that the port builds with are of the same version. No Go carries 15.1, 16.0 or
18.0 yet.

A Python of 3.12 carries Unicode 15.0, one of 3.13 carries 15.1, 3.14 carries 16.0 and 3.15 carries
17.0. No Python carries 18.0 yet. The Python's driver asks the host for its version, and writes
nothing but its output: it is run with `-I -B`.

A run with no port named takes every driver there is, and ends `2` where their hosts differ. The
Rust's driver is of 18.0 alone, whatever the compiler, so a run on any other version names its
ports: `conformance/run.sh java typescript go python`. The Rust's is built in the port's `target/`,
and the Go's in a directory of its own under the temporary directory, so that nothing is written
here.

Java 21 carries Unicode 15.0, as Node 20.8.1 does; Java 23 carries 15.1, as Node 21.7.3 does; Java
24 and 25 carry 16.0, as Node 24.3.0 does; Java 26 and 27 carry 17.0, as Node 24.23.0 and 26.14.0
do; Java 28 carries 18.0, as a nightly build of Node 28 does, no released Node carrying it. Ask a
Node with `node -p process.versions.unicode`, since a line of Node is not of one version.

Nodes 20 and 21 are older than the TypeScript supports. They stand in for the browsers of their
Unicode versions, and its driver builds and runs there. A Node beside the path's is run through its
version manager:

```bash
JAVA_HOME=~/.sdkman/candidates/java/25.0.2-oracle conformance/run.sh java typescript
JAVA_HOME=~/.sdkman/candidates/java/26-oracle fnm exec --using=26 conformance/run.sh java typescript
```

A run takes about a minute and writes each port's answers to `conformance/out/`, which is not
committed: 65 MB a port, and 6 MB more of one that has a parser of identifiers.

## What is asked

- **`texts`** — of each text of `corpus.txt`: the seven forms and whether it is in each; and under
  each forced version, its skeleton, its level, what each level admits alone, with three lists of
  script combinations and with each of seven profiles, its scripts, and the first restricted
  character; then what is wrong with it as an identifier of each profile and where an identifier
  ends from every index; where a joiner is permitted; whether it is confusable with the next text;
  and, of every seventh, the collisions of a list of names and the life of a scope.
- **`incoherence`** — of each declaration of `declarations.json`: whether the profile builds, and
  what is incoherent about it.
- **`codepoints`** — of every code point: the properties, `Identifier_Status` and
  `Script_Extensions` under each forced version, the skeleton, the level and the folds of the code
  point alone, and its place in each profile.
- **`parser`** — of each row of `lengths.json` and each text of `corpus.txt` under each of the seven
  profiles: what a parser of identifiers answers through each of its four ways in
  ([`docs/parser.md`](../docs/parser.md)), and where a joiner of the value is permitted.

The forced versions are 15.0, 15.1, 16.0, 17.0 and 18.0: the ones every port carries.

`corpus.txt` is 19,080 texts as UTF-16 code units in hex, lone surrogates among them. `corpus.mjs`
writes it and is the source: a text is added there, at the end, since a text's number is its line.

`lengths.json` is 180 rows about a parser's lengths, written by hand, one object a line: the number
of a profile in the drivers' list, the `minLength` and `maxLength` the parser is made with, each
absent where the parser takes its default, and a text as runs of `<units>*<how many>`, `<units>`
being UTF-16 code units in hex with a `.` between two. They stand at each edge of each limit as
bytes of UTF-8 counted it, which a limit counted when they were written, in ASCII and in characters
of two, three and four bytes, and one byte past it; in code points, which a limit counts, those of
ASCII are at the edge and the rest within it. Some options make no parser. Rows 163 to 179 are of
the input ceiling of 8,192 code points, in ASCII and in characters outside the BMP, of the limit of
30 marks in a row, at 30, at 31 and in two runs of 15, and of the order of the checks: row 172 is a
lone surrogate after a text over the ceiling, which is refused at the ceiling; row 173 is a letter
and 8,192 marks, refused at the ceiling and not for the marks; row 178 is a lone surrogate after 31
marks, refused for the surrogate; row 176 is the 31 marks in NFD, refused for the marks; and row 179
is a lone surrogate under a `maxLength` of 1, refused for the surrogate before the length is
counted. A row is added at the end. The ports have one answer for each row but two, 41 and 51, whose
greatest length is 0 ([`docs/differences.md`](../docs/differences.md), A greatest length of 0, in
Go).

### A port without a parser

A port gains the parser in a change of its own. Until then its driver writes the one line `none` for
the mode `parser`. The comparison then compares that port in every other mode, says at its end that
the port has none, and ends as it would. Once two ports have it they are compared in it, and nothing
here changes for that.

## A driver

A port is compared through `drivers/<port>/run.sh`:

```
run.sh build              builds the port, as it stands in its working tree
run.sh version <output>   one line: the host's Unicode version, "16.0"
run.sh <mode> <output>    the port's answers for texts, incoherence, codepoints or parser
```

A driver is a program in the port's language that calls the port's public surface and nothing
else, and writes a line for each answer, in UTF-8 with a line feed after each. A wrong format is a
difference on every line. [The lines](#the-lines) has each one. What matters in all:

- A text is written as its UTF-16 code units in hex, `-` for the empty text; a boolean as `1` or
  `0`; an absent answer as `-`.
- A violation is `RULE@index:codePoint`, `-1` standing for an index or a code point it has none of.
  Its message is not written.
- A script is its Unicode Character Database long name in capitals, a set of them sorted and
  joined by commas.
- In `codepoints` a property is written as its runs: `name first last value`, in hex, a line for
  each run of code points with one answer.
- In `parser` a line is `length <row>` or `<text> p<profile>`, then `<parse> | <try> | <valid> |
  <refusal> | <joiners>`, or `no parser` where the options make none. `<parse>` is `= ` and the
  value; `RULE@index`, a refusal of the syntax, whose index is into the text in code points;
  `MIN_LENGTH` or `MAX_LENGTH`; or a limit, `INPUT_LENGTH@index` or `MARKS_IN_A_ROW@index`, whose
  index is into the text in code points as well. A refusal holds the rule and the index and no
  value, so no line writes one. `<try>` is `= ` and the value, or `-`. `<refusal>` is the refusal
  answered without an exception, written as `<parse>` writes one, or `-` where the text reads; a
  port that answers it of a range reads the text as a range of a larger one, and writes an index
  from the start of the larger text as one from the start of the text. The Java asks a parser bound
  to a refusal for it, and holds the read of the whole text and the read of a range to the same
  answer. `<joiners>` is a boolean for each joiner of the value judged, whether it is permitted.

### Units

The output is in UTF-16 whatever the port's strings are: a text is its UTF-16 code units, and an
index counts them. So a driver of a port whose strings are not UTF-16 converts each text it reads,
each text it writes and each index.

- An index into a text is the number of UTF-16 code units of what stands before it. The exception
  is a parser's refusal, whose index is the number of code points of what stands before it, a lone
  surrogate being one. It is always into the caller's text, and never into the value the profile's
  form makes of it, which a refusal does not hold. The index of the case files is of the same kind
  ([`cases/README.md`](cases/README.md)).
- `ends` and `joiner` have an answer for every UTF-16 index. One between the halves of a pair is of
  no character of the port's, and a driver writes what a port in UTF-16 answers of it: that index
  itself in `ends`, no identifier starting there, and `0` in `joiner`.
- A lone surrogate is a character of a Python `str`. The Go's driver makes it the three bytes that
  UTF-8 would give it, `ED A0 80` for U+D800, and reads those three as the surrogate again in what
  the port answers. Where a violation of the Go is at them, the driver writes the surrogate as its
  code point. Where a form or a skeleton takes out what stood between the halves of a pair, the Go
  leaves them as two, six bytes, where a port in UTF-16 meets a pair. The Python's `str` leaves
  them as two lone surrogates, and its driver builds each text from its units, a pair being one
  character, and writes an index in units. It is of one text of the
  corpus ([`docs/differences.md`](../docs/differences.md), Halves of a pair that come together).
- Each port's refusal holds a rule and an index into the text in the port's own unit, and no value:
  UTF-16 units in the Java and the TypeScript, code points in the Python, bytes in the Go and the
  Rust. The driver writes the index in code points of the text, as the corpus gives it. The Java's
  and the TypeScript's drivers count the code points of the text before the index, the Go's and the
  Rust's map a byte to the character that starts at it, and the Python's is the index itself. An
  index that no character starts at, as one between the halves of a pair or inside a character's
  bytes, is refused.
- The Rust's driver gives the same three bytes to a parser, whose text is bytes. It can ask nothing
  else of such a text, nor of the code points U+D800 to U+DFFF. So it writes
  `<i> <question> unasked`, `<i> v<k> <question> unasked` under a version, in place of each line of
  `texts` but the parser's that is asked of a text that holds a lone surrogate: of the text, of it
  and the next for `confusable`, and of a list of names one of which holds one. Over U+D800 to
  U+DFFF the value of every property is `unasked`. The comparison allows that of the Rust there and
  nowhere else ([`docs/differences.md`](../docs/differences.md), A text with no UTF-8, in Rust).
- The Go's and the Rust's drivers give a lone surrogate of a row of `lengths.json` as those three
  bytes. The ports refuse a lone surrogate before they count the value, so no row has two answers
  by it. The input ceiling counts the three bytes as three code points in the Go and the Rust, where
  the others count one, and no row stands at the ceiling with a lone surrogate under it.
- A parser's joiners are judged on the value it read. Where it refused the syntax of a text with no
  lone surrogate, the driver makes the form of the text again, since the refusal holds no value, and
  judges the joiners on that; where it refused anything else, on the text. The Rust's driver judges
  them on the text with U+FFFD in place of each lone surrogate, since no `str` holds one. U+FFFD is,
  as a surrogate is, of no class that a joiner's context reads, so the answers are alike: 182 lines
  of the parser's, of 26 texts, are judged so.
- A row of `lengths.json` whose greatest length is 0 makes no parser in the Java, the TypeScript and
  the Rust, and the Go's driver writes what the parser of the default, 256, answers of it: a `0` in
  the Go's `ParserOptions` is no option set ([`docs/differences.md`](../docs/differences.md), A
  greatest length of 0, in Go).
- A row of `lengths.json` gives lengths as 32-bit integers. Where the type of the port's option
  cannot hold one, as a negative in an unsigned type, no parser can be made, and the driver writes
  `no parser`.

### The seven profiles

| | Start, Continue | Start additions | Continue additions | Medial | Excluded | Form |
| --- | --- | --- | --- | --- | --- | --- |
| `p0` | `XID`, `XID` | | | | | `NFC` |
| `p1` | `XID`, `XID` | `_` | | | | `NFKC_CASEFOLD` |
| `p2` | `ASCII`, `ASCII` | | | `-` `.` | | `NFC` |
| `p3` | `NONE`, `NONE` | `$` | `$` `0` | `.` | | `NFC` |
| `p4` | `ID`, `ID` | | | | `_` | `NFD` |
| `p5` | `XID`, `XID` | | | U+0020 | | `NONE` |
| `p6` | `XID`, `XID` | | U+01C0 `-` | | | `NFKC` |

The forced versions are `v0` to `v4`, 15.0 to 18.0 in order.

### The lines

`<i>` is a text's number from 0, `<text>` a text as above, `<bits>` six booleans, one of each
restriction level from `ASCII_ONLY`, and `<violation>` `RULE@index:codePoint` or `-`.

Of `texts`, for each text, in this order:

```
<i> forms <NONE> | <NFC> | <NFD> | <NFKC> | <NFKD> | <NFKC_CASEFOLD> | <ASCII_CASEFOLD>
<i> isnorm <seven booleans, whether it is in each form>
<i> direct <NFC> | <NFD> | <NFKC> | <NFKD> | <NFKC_CASEFOLD> | <ASCII_CASEFOLD> <whether it is NFC>
    and for each version k:
<i> v<k> skel <text>
<i> v<k> level <level> <bits> <bits> <bits> <bits> [<scripts>]
<i> v<k> p<j> <restricted character, a violation> <level> <bits>          for each profile j
    and then:
<i> p<j> <violation> ends <an index of the text's each, joined by commas>  for each profile j
<i> joiner <a boolean for each index of the text in NFC>
<i> confusable <five booleans, one a version, with the next text; the last with the first>
```

`direct` is the same forms by the port's shorter entry points where it has them. The four `<bits>`
of `level` are what each level admits alone, then with each of three lists of combinations also
admitted: Latin with Cyrillic; Latin with Greek, and Han with Thai; and one empty combination. The
level and `<bits>` after a profile are those asked with the profile. `ends` has the end of an
identifier from every index, the text's length included.

Then, where `<i>` is a multiple of 7, for each list of 5 names and then of 24, for each version:

```
<i> v<k> collision<5 or 24> <first> > <second> ; <step> ; <step> ...
```

The names are the texts numbered `<i>`, `<i>` + 3, `<i>` + 6 and on, past the last from the first
again. What comes before the first `;` is the first two that collide, or `-`. A step is one name
given to an empty set of names in turn: `<what look-alike answers>/<what add answers>/<size after>`.
The first is a text or `-`, and the second `<first>><second>` or `-`.

Of `incoherence`, for each declaration: `<i> ok` or `<i> refused`, a space, and the violations
joined by ` ; `, none after `ok`.

Of `codepoints`, the runs of each of these, from 0 to 10ffff:

- `xids`, `xidc`, `ids`, `idc`; `di`, the default ignorables; `ws`, `pws`; `jt`, the joining type's
  name; `vir`; and `script`;
- `allowed<k>`, `scx<k>`, `skel<k>` and `level<k>`, under each version;
- `nfkccf`, `nfc`, `nfd`, `nfkc` and `nfkd`;
- `p<j>`, five booleans of each profile: start, continue, medial, any of the three, and added.

The value of `skel<k>` or of a form is `=` where it is the code point itself.

`parser` is the 180 rows of `lengths.json`, then each text under each profile, with a parser of the
default lengths.

## A difference

Two ports that differ are not settled here: the comparison says where, and the standard says who.
[`.claude/skills/conformance`](../.claude/skills/conformance/SKILL.md) is what to do with one. A
difference that is deliberate is an entry of `docs/differences.md` and a rule of `compare.mjs`
naming it, added together.

## What it does not show

A mistake every port shares, a behaviour outside the corpus, and anything on a host of a version
not run. It says that two ports differ, and not which is right. It is run with another port beside
it, so a port's own CI does not run it. The stated cases answer the first and the last of these for
the parser, and for nothing else. See the issues labelled `conformance`.
