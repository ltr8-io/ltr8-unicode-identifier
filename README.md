# ltr8-unicode-identifier

One library in several languages: Unicode identifiers and their security. Each port answers the
same questions, each to its Unicode standard: identifier properties and profiles (UAX #31),
normalization forms (UAX #15, NFKC_Casefold) and UTS #39's security mechanisms — identifier status,
confusable skeletons over a set of names, joining-control contexts and restriction levels.

This repository is what the ports share and none of them owns:

- **[`ucd/`](ucd/SOURCES.txt)** — the Unicode data files every table is generated from, byte for
  byte as unicode.org serves them, one directory a Unicode version.
- **[`conformance/`](conformance/README.md)** — the questions asked of every port and the
  comparison of their answers. It is what "the ports agree" means.
- **[`docs/`](docs)** — the account across the ports: [what each question is called in each
  language](docs/surface.md), [where the ports differ on purpose](docs/differences.md), and how to
  [add a Unicode version](docs/adding-a-unicode-version.md), [add a port](docs/adding-a-port.md)
  and [release](docs/releasing.md).
- **[`BACKLOG.md`](BACKLOG.md)** — the outstanding work that belongs to no single port.

A port's code, its build, its tests, its history and its release steps are its own repository's.

## The ports

| Port       | Repository                                                                                        | Package                           | Runs on                         | Unicode versions carried |
| ---------- | ------------------------------------------------------------------------------------------------- | --------------------------------- | ------------------------------- | ------------------------ |
| Java       | [ltr8-unicode-identifier-java](https://github.com/ltr8-io/ltr8-unicode-identifier-java)             | `io.ltr8:ltr8-unicode-identifier` | Java 21 and later               | 15.0, 15.1, 16.0, 17.0, 18.0 |
| TypeScript | [ltr8-unicode-identifier-typescript](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript) | `@ltr8/unicode-identifier`        | Node 24 and later, and browsers | 16.0, 17.0, 18.0         |

## Where each port stands

| Port       | Released                 | On `main`, unreleased                                              |
| ---------- | ------------------------ | ------------------------------------------------------------------ |
| Java       | 1.0.0, on Maven Central  | `NFKC_CASEFOLD` folds the text in NFD (1.0.1-SNAPSHOT)             |
| TypeScript | nothing                  | the whole library; `package.json` states 1.0.0, which is not on npm |

Compared on hosts of Unicode 16.0, Java 25 and Node 24.3.0, and on hosts of 17.0, Java 26 and Node
26.14.0, the two `main` branches answer alike over every code point and 19,039 texts, but for the
one difference [`docs/differences.md`](docs/differences.md) gives a rule. No pair of hosts of 18.0
has been compared.

## No port is the reference

The standards are. A port is right where it answers as UAX #31, UAX #15 and UTS #39 say for the
Unicode version asked, and two ports that disagree are settled by reading the standard, never by
which was written first or which is published. The comparison finds the disagreement; it does not
say who is wrong.

## What every port holds

- **Every answer is the host's Unicode version's**, the host being the JDK, the JavaScript engine,
  or whatever carries the character data a program runs on. A caller may force a version the port
  carries, which changes UTS #39's tables and the rules that changed with the version.
- **A property the host answers is asked of the host.** A table is carried only for what the host
  does not answer, or answers for another version. A table of a newer version than the host's
  answers nothing for a character the host does not assign.
- **No policy.** The caller chooses the profile, the level and the form; a port answers what that
  choice admits. The words of a refusal a format shows its users are the format's.
- **Input that is data never throws**, and where a rule cannot hold the answer is the refusing
  one. A caller's error — a value that is none of its type's, an index outside the text — throws at
  entry, with the platform's own exception.
- **A name is judged in its profile's form and never normalized for the caller**: text not in the
  form is refused, so the name stored is the name compared.
- **`NFKC_Casefold` is the Unicode Standard's identifier caseless match** (§3.13, D147): the
  mapping over the text in NFD, then NFC, so that two spellings of one text fold to one string.
- **A skeleton is UTS #39 §4's**: NFD, the default ignorable code points removed from Unicode 15.1,
  the mapping, and NFD again.
- **It depends on nothing** but its platform.

## Licence

Apache License 2.0 ([`LICENSE`](LICENSE)). The data files under `ucd/` are Unicode's, under the
Unicode License V3 ([`ucd/license.txt`](ucd/license.txt), [`NOTICE`](NOTICE)).
