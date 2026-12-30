# ltr8-unicode-identifier

One library in several languages: Unicode identifiers and their security. Each port answers the
same questions, each to its Unicode standard: identifier properties and profiles (UAX #31),
normalization forms (UAX #15, NFKC_Casefold) and UTS #39's security mechanisms — identifier status,
confusable skeletons over a set of names, joining-control contexts and restriction levels.

This repository is the project's hub, and holds what the ports share and none of them owns. The
project's documentation is published at https://ltr8.io.

- **[`ucd/`](ucd/SOURCES.txt)** — the Unicode data files every table is generated from, byte for
  byte as unicode.org serves them, one directory a Unicode version.
- **[`conformance/`](conformance/README.md)** — the questions asked of every port and the
  comparison of their answers, and [stated cases](conformance/cases/README.md) of the parser of
  identifiers, worked out from the standards. It is what "the ports agree" means.
- **[`docs/`](docs)** — the account across the ports: [what each question is called in each
  language](docs/surface.md), [what each one answers](docs/answers.md), [what a parser of
  identifiers answers](docs/parser.md), [where the ports differ on
  purpose](docs/differences.md), and how to [add a Unicode
  version](docs/adding-a-unicode-version.md), [add a port](docs/adding-a-port.md) and
  [release](docs/releasing.md).
- **[The issues](https://github.com/ltr8-io/ltr8-unicode-identifier/issues)** — every report and
  all the outstanding work, for every port.

A port's code, its build, its tests, its history and its release steps are its own repository's.
Each port's README says how to install and use it.

## The ports

| Port       | Repository                                                                                        | Package                           | Runs on                         | Unicode versions carried |
| ---------- | ------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------- | ------------------------ |
| Java       | [ltr8-unicode-identifier-java](https://github.com/ltr8-io/ltr8-unicode-identifier-java)             | [`io.ltr8:ltr8-unicode-identifier`](https://central.sonatype.com/artifact/io.ltr8/ltr8-unicode-identifier) | Java 21 and later               | 15.0, 15.1, 16.0, 17.0, 18.0 |
| TypeScript | [ltr8-unicode-identifier-typescript](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript) | [`@ltr8/unicode-identifier`](https://www.npmjs.com/package/@ltr8/unicode-identifier) | Node 24 and later; Chrome or Edge 110, Firefox 110, Safari 17 on macOS 14 or iOS 17 | 15.0, 15.1, 16.0, 17.0, 18.0 |
| Python     | [ltr8-unicode-identifier-python](https://github.com/ltr8-io/ltr8-unicode-identifier-python)         | [`ltr8-unicode-identifier`](https://pypi.org/project/ltr8-unicode-identifier/), a distribution | Python 3.12 and later | 15.0, 15.1, 16.0, 17.0, 18.0 as a program asks, and the host's own: 15.0 on 3.12, 15.1 on 3.13, 16.0 on 3.14 and 17.0 on 3.15 |
| Go         | [ltr8-unicode-identifier-go](https://github.com/ltr8-io/ltr8-unicode-identifier-go)                 | [`ltr8.io/unicode-identifier`](https://pkg.go.dev/ltr8.io/unicode-identifier) | Go 1.26 and later | 15.0, 15.1, 16.0, 17.0, 18.0 as a program asks, and the Go's own: 15.0 on 1.26 and 17.0 on 1.27 |
| Rust       | [ltr8-unicode-identifier-rust](https://github.com/ltr8-io/ltr8-unicode-identifier-rust)             | [`ltr8-unicode-identifier`](https://crates.io/crates/ltr8-unicode-identifier), a crate | Rust 1.85 and later, with no standard library and `alloc` | 15.0, 15.1, 16.0, 17.0, 18.0, its properties of 18.0 |

Every port has released 1.1.0: the Java, the TypeScript, the Python, the Go and the Rust.
[`docs/adding-a-port.md`](docs/adding-a-port.md) has what is settled for a port.

A port's minimum runtime is the oldest whose character data is at least the oldest Unicode
version the port carries. A runtime older than that is not supported: a port still answers there,
and names the data that judged as older than that version, but the library cannot know every
behaviour of an earlier runtime, and what it answers there is not promised.

The browsers named are the first whose engine's source carries Unicode 15.0. No port has been run in
one: what the TypeScript answers on Unicode 15.0 and 15.1 was compared on Node 20.8.1 and 21.7.3,
which it does not support for their age. The table is of each port's `main`: the TypeScript's 1.0.1
carried 16.0, 17.0 and 18.0, and its 1.1.0 carries 15.0 and 15.1 as well.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the suite at `1.0`, on runtimes of one Unicode version, but
for the differences [`docs/differences.md`](docs/differences.md) lists. A minor or major version is
released in every port together, and a port with nothing to change still releases the number. A
patch is one port's, and moves no other port's number. A prerelease is a port's own, spelled as its
ecosystem spells one, and claims no alignment with the other ports. A new port joins at the current
`MAJOR.MINOR`, at a patch of its own, normally `.0` and higher where its registry already holds
that number, once the comparison passes. The comparison at project version `MAJOR.MINOR` is this
repository at the tag `vMAJOR.MINOR.0`.

The project version is 1.1, and every port has released 1.1.0. The Java and the TypeScript released
1.0.1 before it. This repository is tagged `v1.0.1` at `b6b4b08` and `v1.1.0` at `9e02ea5`.

| Port       | Released                                                                                                  |
| ---------- | --------------------------------------------------------------------------------------------------------- |
| Java       | [`io.ltr8:ltr8-unicode-identifier:1.1.0`](https://central.sonatype.com/artifact/io.ltr8/ltr8-unicode-identifier), on Maven Central |
| TypeScript | [`@ltr8/unicode-identifier@1.1.0`](https://www.npmjs.com/package/@ltr8/unicode-identifier), on npm |
| Python     | [`ltr8-unicode-identifier==1.1.0`](https://pypi.org/project/ltr8-unicode-identifier/), on PyPI |
| Go         | [`ltr8.io/unicode-identifier` `v1.1.0`](https://pkg.go.dev/ltr8.io/unicode-identifier), a tag |
| Rust       | [`ltr8-unicode-identifier` 1.1.0](https://crates.io/crates/ltr8-unicode-identifier), on crates.io |

This table is the record of what each port has released, and is changed with each release.

## The comparison

The ports answer alike over every code point and the corpus's texts, but for the differences
[`docs/differences.md`](docs/differences.md) gives a rule. A run pairs hosts of one version: 15.0
(Java 21, Node 20.8.1), 15.1 (Java 23, Node 21.7.3), 16.0 (Java 25, Node 24.3.0), 17.0 (Java 26,
Node 26.14.0) and 18.0 (an early-access build of Java 28 and a nightly build of Node 28). The Go is
compared on hosts of 15.0 and 17.0, the Python on those of 15.0, 15.1, 16.0 and 17.0. No released
Node carries 18.0 ([#7](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/7)). The Rust's
tables are of 18.0, so it is compared on no other version, and it differs from the others in what
it cannot ask of a lone surrogate and in the `Script_Extensions` difference that the TypeScript
has. The differences that are rules of the comparison are the halves of a pair that come together
in either, a greatest length of 0 in the Go, and `Script_Extensions` under a forced version.
[`conformance/README.md`](conformance/README.md) says what is asked and how to run it.

A run is recorded here, with the commit of each port it compared, when a version is tagged.

The record for 1.1.0, run on 2026-12-17 from this repository at `8e726e4`. Every run ended `0` and
said "The ports answer alike otherwise". The counts are the differences that
[`docs/differences.md`](docs/differences.md) gives a rule.

| Unicode | Hosts | Ports compared | Deliberate differences |
| ------- | ----- | -------------- | ---------------------- |
| 15.0 | Java 21, Node 20.8.1, Go 1.26, Python 3.12 | Java, TypeScript, Go, Python | 24 halves of a pair, 6 greatest length of 0, 38,997 `Script_Extensions`, 10,608 joiners |
| 15.1 | Java 23, Node 21.7.3, Python 3.13 | Java, TypeScript, Python | 12 halves of a pair, 24,338 `Script_Extensions` |
| 16.0 | Java 25, Node 24.3.0, Python 3.14 | Java, TypeScript, Python | 12 halves of a pair, 20,106 `Script_Extensions` |
| 17.0 | Java 26, Node 26.14.0, Go 1.27, Python 3.15 | Java, TypeScript, Go, Python | 24 halves of a pair, 6 greatest length of 0, 29,265 `Script_Extensions` |
| 18.0 | Java 28 early access, Node 28 nightly, the Rust's own tables | Java, TypeScript, Rust | 83,412 text with no UTF-8, 19,351 `Script_Extensions` |

The ports were at these commits: Java `5c97d75`, TypeScript `05a5775`, Python `071f061`, Go
`6f8851c` and Rust `0a15a79`.

## No port is the reference

The standards are. A port is right where it answers as UAX #31, UAX #15 and UTS #39 say for the
Unicode version asked, and two ports that disagree are settled by reading the standard, never by
which was written first or which is published. The comparison finds the disagreement; it does not
say who is wrong.

## What every port holds

- **Every answer is the host's Unicode version's**, the host being the JDK, the JavaScript engine,
  or whatever carries the character data a program runs on: the port's own tables, where a language
  has none. A caller may force a version the port
  carries, which changes UTS #39's tables and the rules that changed with the version.
- **A property the host answers is asked of the host.** A table is carried only for what the host
  does not answer, or answers for another version. A table of a newer version than the host's
  answers nothing for a character the host does not assign. The Go's `Script` is the one case of a
  host that answers and is not asked: `unicode.Scripts` is of the Go's version, and gives a
  character of a later one no script, so the port answers from its own table of 18.0, narrowed by
  the characters the Go assigns ([`docs/adding-a-port.md`](docs/adding-a-port.md)).
- **No policy.** The caller chooses the profile, the level and the form; a port answers what that
  choice admits. The words of a refusal a format shows its users are the format's.
- **Input that is data never throws**, and where a rule cannot hold the answer is the refusing one.
  A caller's error — a value that is none of its type's, an index outside the text — throws at
  entry, with the platform's own exception. Go and Rust panic at an index outside the text; a
  parser's options that make none are an error there too. In a language that raises, the 1.1.0
  parser's `parse` is the one way in that throws for its text, and has three beside it that do not.
  A format, on the `main` of every port, in no release, throws for its text in its reads and its
  write in the Java, the TypeScript and the Python, and not in its try reads, its check of a read
  or its check of a write. In Go and Rust a format answers the refusal as a value, an `error` in Go
  and a `Result` in Rust, with its try reads and its checks beside, which make none
  ([`docs/parser.md`](docs/parser.md)).
- **A name is judged in its profile's form and never normalized for the caller**: text not in the
  form is refused, so the name stored is the name compared. A parser of identifiers is the one
  exception: a caller makes one to have the text normalized, and is answered the name to store. The
  Java and the TypeScript have one, by
  [ltr8-unicode-identifier-java#29](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/29)
  and
  [ltr8-unicode-identifier-typescript#17](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/17),
  and the Python, the Go and the Rust have one in their first implementations. Every port's 1.1.0
  holds it.
- **`NFKC_Casefold` is the Unicode Standard's identifier caseless match** (§3.13, D147): the
  mapping over the text in NFD, then NFC, so that two spellings of one text fold to one string.
- **A skeleton is UTS #39 §4's**: NFD, the default ignorable code points removed from Unicode 15.1,
  the mapping, and NFD again.
- **It depends on the ltr8 family alone.** Every port counts a length, and quotes text it must
  show, through ltr8-unicode-units, and depends on nothing else but its platform. A port in a
  language whose standard library has no normalization may depend on one package for that alone:
  `golang.org/x/text` in Go, `unicode-normalization` in Rust.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-unicode-identifier/issues](https://github.com/ltr8-io/ltr8-unicode-identifier/issues).
The ports' own repositories take no issues.

A useful report of a wrong answer holds the text as its code points, the question asked of it,
what the standard says should happen, what each port you tried did, and the version of each with
the runtime it ran on. A text on which two ports disagree is a report even when you cannot tell
which one is wrong. A place where the documentation is wrong, or a proposal, is filed the same
way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Origin

ltr8-unicode-identifier was written for [TSON](https://tson.io) (Typed Schema Object Notation),
whose implementations import it. It knows nothing of TSON and is useful without it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE). The data files under `ucd/` are Unicode's, under the
Unicode License V3 ([`ucd/license.txt`](ucd/license.txt), [`NOTICE`](NOTICE)).
