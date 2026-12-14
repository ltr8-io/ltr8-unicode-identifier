# Conformance

The same questions asked of every port, on hosts of one Unicode version, and the answers compared.
It is what "the ports agree" means, and it has found what reading two ports side by side had not.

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

Java 21 carries Unicode 15.0, as Node 20.8.1 does; Java 23 carries 15.1, as Node 21.7.3 does; Java
24 and 25 carry 16.0, as Node 24.3.0 does; Java 26 and 27 carry 17.0, as Node 24.23.0 and 26.14.0
do; Java 28 carries 18.0, as a nightly build of Node 28 does, no released Node carrying it. Ask a
Node with `node -p process.versions.unicode`, since a line of Node is not of one version.

Nodes 20 and 21 are older than the TypeScript supports. They stand in for the browsers of their
Unicode versions, and its driver builds and runs there. A Node beside the path's is run through its
version manager:

```bash
JAVA_HOME=~/.sdkman/candidates/java/25.0.2-oracle conformance/run.sh
JAVA_HOME=~/.sdkman/candidates/java/26-oracle fnm exec --using=26 conformance/run.sh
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

`corpus.txt` is 19,074 texts as UTF-16 code units in hex, lone surrogates among them. `corpus.mjs`
writes it and is the source: a text is added there, at the end, since a text's number is its line.

`lengths.json` is 163 rows about a parser's lengths, written by hand, one object a line: the number
of a profile in the drivers' list, the `minLength` and `maxLength` the parser is made with, each
absent where the parser takes its default, and a text as runs of `<units>*<how many>`, `<units>`
being UTF-16 code units in hex with a `.` between two. They stand at each edge of each limit, in
ASCII and in characters of two, three and four bytes of UTF-8, and one byte past it, and some
options make no parser. A row is added at the end. The ports have one answer for each: a port that
counted its own units would differ.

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
else, and writes a line for each answer. The format is the existing drivers': a new one is written
beside them and held to them by the comparison itself, a wrong format being a difference on every
line. What matters in it:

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
  value; `RULE@index`, followed by ` of ` and the value where the refusal has one; or `MIN_LENGTH`
  or `MAX_LENGTH`. `<try>` is `= ` and the value, or `-`. `<refusal>` is the refusal answered
  without an exception, written as `<parse>` writes one, or `-` where the text reads; a port that
  answers it of a range reads the text as a range of a larger one, and writes an index into the
  larger text as one into the text. The Java asks a reader for it, and holds the reader of the whole
  text and the parse given the same two functions to the same answer. `<joiners>` is a boolean for
  each joiner of the value judged, whether it is permitted.

## A difference

Two ports that differ are not settled here: the comparison says where, and the standard says who.
[`.claude/skills/conformance`](../.claude/skills/conformance/SKILL.md) is what to do with one. A
difference that is deliberate is an entry of `docs/differences.md` and a rule of `compare.mjs`
naming it, added together.

## What it does not show

A mistake every port shares, a behaviour outside the corpus, and anything on a host of a version
not run. See the issues labelled `conformance`.
