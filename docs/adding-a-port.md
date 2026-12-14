# Adding a port

A port is the library in another language: the same questions, answered as that language's
platform answers them.

**A new port is written from this repository**: the contract, which is [`answers.md`](answers.md)
and [`parser.md`](parser.md), the names in [`surface.md`](surface.md), the differences in
[`differences.md`](differences.md), and the standards they name. No port is the reference, and no
answer is taken from another port's code. The cases of the parser, in
[`conformance/cases/`](../conformance/cases/README.md), are the contract's too. The driver of
another port, in `conformance/drivers/`, is this repository's and may be read. A question that these
do not answer is an issue here, and is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the host answer?** List the Unicode properties and normalization forms the
   platform gives, and for which Unicode version, and how a program tells that version. That list
   decides what the port carries: a table only for what the host does not answer, or answers for
   another version. It is the port's first design decision and goes in its `CLAUDE.md`.
   [The three next](#python-go-and-rust) have theirs below.
3. **The oldest runtime** is the oldest whose character data is at least 15.0, the oldest version
   carried here.
4. **What a text is**, and what an index counts: characters, code units or bytes. A length is the
   bytes of the text's UTF-8 in every port, whatever its strings hold.
5. **How it refuses.** Only a parser refuses a text, with a typed error that carries the rule, the
   index and the value, or the length that refused it. A language that raises has a typed exception,
   and one that does not returns the error: a `Result` in Rust, an `error` in Go. The message is the
   port's own.
6. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice.
   Python, Go and Rust have a proposed column, which the writer may change.
7. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## Python, Go and Rust

| | Python | Go | Rust |
| --- | --- | --- | --- |
| Starts at | 3.12, which has 15.0. 3.11 has 14.0 | 1.26, which has 15.0, and which `golang.org/x/text` v0.45.0 asks for | 1.85 |
| Unicode of each release | 3.12: 15.0, 3.13: 15.1, 3.14: 16.0, 3.15: 17.0 | 1.26: 15.0, 1.27: 17.0 | the port's own tables', 18.0, on every compiler |
| How a program tells it | `unicodedata.unidata_version` | `unicode.Version` | it is the port's constant |
| On a version not carried | one warning, through `warnings` | nothing is printed: the `Unicode` says which version it is of | cannot be |
| `XID_Start`, `XID_Continue` | `str.isidentifier`, of the character and of `a` and the character; `_` is not `XID_Start` | from `ID_Start` and `ID_Continue`, and NFKC | a table |
| `ID_Start`, `ID_Continue` | from `unicodedata.category`, `Other_ID_Start`, `Other_ID_Continue` and the pattern properties, less on 3.12 the four characters that [`answers.md`](answers.md) names, which `Other_ID_Continue` gained at 15.1 | the same, from `unicode`'s tables | a table |
| `General_Category` | `unicodedata.category` | `unicode`'s tables | a table, which the port answers from |
| `Bidi_Class` | not asked: `unicodedata` has it | a table, which the port answers from: `unicode` has none | a table, which the port answers from |
| NFC, NFD, NFKC, NFKD | `unicodedata` | `golang.org/x/text/unicode/norm` | `unicode-normalization`, 0.1.26 or later, which is 18.0 |
| `NFKC_Casefold` | from `str.casefold` and NFKC, or a table | from `cases.Fold`, which is wrong for 172 Cherokee letters, or a table | a table |
| `Default_Ignorable_Code_Point` | a table | from `unicode`'s tables | a table |
| Script | a table | `unicode.Scripts` | a table |
| `White_Space`, `Pattern_White_Space` | a table | `unicode`'s tables | a table |
| Joining types, virama, vowel signs | a table; `unicodedata.combining` for a virama | a table | a table |
| `Script_Extensions`, UTS #39 | a table of each version | a table of each version | a table of each version |

"A table" is one generated from the newest version here, which answers for every host
([`answers.md`](answers.md), The two versions). An answer that the port makes from what its host
gives is tested over every code point against `ucd/`, on each version whose file `ucd/` holds.

What the language does that a writer has to know is in [`differences.md`](differences.md), Ones that
ports not yet written would have.

## The repository

`ltr8-io/ltr8-unicode-identifier-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, its conventions, its invariants each with the test that
  holds it, and its release steps. It says the port is managed from here. A worker on the port
  reads that and not this repository's.
- in that `CLAUDE.md`, the checks the port makes before a pull request is opened, and how a
  change reaches its `main`: through a pull request, assessed where it is of code, which the
  manager merges.
- the data files read from `ucd/` here at a pinned commit, and tables generated from them by a
  program that gives the same output on every host. No table is written by hand. The pin is a line
  of the port's `scripts/fetch-references.sh`, `NAME_PIN="<full SHA>"`, which
  `scripts/check-ucd.sh` here reads.
- no runtime dependency but another ltr8 library. Two are allowed beside that, for normalization
  alone, in the languages whose standard library has none: `golang.org/x/text` in Go, and
  `unicode-normalization` in Rust, with the `tinyvec` that it brings. No other crate is, for a
  property or for anything else: each crate of a property has a Unicode version of its own.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`, which names Unicode's licence for the
  tables.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line, each with its own
  Unicode data.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues, the wiki and Projects off, the creation of pull requests restricted to collaborators, and
`main` protected so that it takes only a pull request whose CI jobs passed. Its package's issues
URL is this repository's.

## Joining the suite

The port has a test that reads every case of
[`conformance/cases/`](../conformance/cases/README.md) and asks it of its parser, its reader. That
README is all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port: the pin
  that its tables are generated from. A script of the port fetches it, in CI as on a desk. A suite
  that was not fetched fails the test.
- It runs on every host that the port's CI has. It skips no case but those of a capability the port
  declares it lacks there. The declaration is a row of [`differences.md`](differences.md),
  Capability declarations.
- It asserts how many cases it ran and how many it skipped.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant` makes the
  copy, and the contract's section The tools has the command.
- The port's own tests hold what no case states: every question but the parser's, by
  [`answers.md`](answers.md), and what the cases leave out, which their README lists.

The cases are of the parser. Nothing here states an answer of a profile's violation, a skeleton, a
level or a collision with its text, so those wait for the comparison.

## Joining the comparison

The comparison runs two ports or more on hosts of one Unicode version, on a desk and in no port's
CI. The port's writer writes the port and its reader. Its driver, and what the comparison lacks for
it, are written here once the port is.

1. A driver, `conformance/drivers/<language>/`, that answers what
   [`conformance/README.md`](../conformance/README.md) lists, as it says to write it. It calls the
   port's public surface and nothing else. It is a pull request here.
2. What [`differences.md`](differences.md) says the comparison lacks for the port, in the same pull
   request: a rule, or a way to say that a text was not asked.
3. `conformance/run.sh java typescript <language>` on hosts of each Unicode version that the port
   has one of ([`conformance/README.md`](../conformance/README.md), The hosts).
4. A port without a parser of identifiers yet answers `none` for it, and is compared in the rest.

Every difference found is one of three: a defect in the new port, a defect in an old one, which is
an issue, or a deliberate one, which is an entry of [`differences.md`](differences.md) with its rule
in `compare.mjs`.

**A port is one of the ports when its reader passes every case it is asked, and the comparison ends
`0`.**

## Joining the project

1. Its column in [`surface.md`](surface.md), no longer a proposal, its entries in
   [`differences.md`](differences.md), its row in `README.md`'s tables, in `CLAUDE.md`'s and in
   [`releasing.md`](releasing.md)'s, its check in `scripts/check-ucd.sh`, its option in the issue
   form, and its label `port: <language>`.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: the current project version
   ([`releasing.md`](releasing.md)).
