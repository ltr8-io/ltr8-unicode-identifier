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
   [The three next](#python-go-and-rust) have theirs below, as written.
3. **The oldest runtime** is the oldest whose character data is at least 15.0, the oldest version
   carried here.
4. **What a text is**, and what an index counts: characters, code units or bytes. Two lengths
   are counted in code points in every port, whatever its strings hold. The text's, against the
   input ceiling of 8,192, a limit, is judged first. The value's, which is what the form makes of
   the text, is judged against `minLength` and `maxLength` after the form and before the profile. A
   lone surrogate or a byte of no character is refused after the ceiling, since such a text has no
   value, and then more than 30 marks in a row, a limit too, before the form
   ([`parser.md`](parser.md), Reading a text).
5. **How it refuses.** Only a parser refuses a text, with a typed error that carries the rule and
   the index, the constraint and its bound, or the limit, its bound and its index, and nothing of
   the text: no value, no character and no cause. A language that raises has a typed exception, and
   one that does not returns the error: a `Result` in Rust, an `error` in Go. The message is the
   port's own, and states the index and no character.
6. **Where it refuses.** Every index is into the caller's text. Where the form changed the text, it
   is where the character written starts whose form holds the one refused, which the port finds by
   bisecting the places between characters by the length of each prefix's form, as the Java's
   `WrittenIndex` does, with a bound of 4 in the unit of its strings ([`parser.md`](parser.md), The
   index). Its tests hold the two properties of the forms the bisection rests on, and hold the
   bisection to the scan of every prefix, over random texts in every form.
7. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice.
8. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## Python, Go and Rust

| | Python | Go | Rust |
| --- | --- | --- | --- |
| Starts at | 3.12, which has 15.0. 3.11 has 14.0 | 1.26, which has 15.0, and which `golang.org/x/text` v0.45.0 asks for | 1.85 |
| Unicode of each release | 3.12: 15.0, 3.13: 15.1, 3.14: 16.0, 3.15: 17.0 | 1.26: 15.0, 1.27: 17.0 | the port's own tables', 18.0, on every compiler |
| How a program tells it | `unicodedata.unidata_version` | `unicode.Version` | it is the port's constant |
| On a version not carried | one warning, through `warnings` | nothing is printed: the `Unicode` says which version it is of | cannot be |
| `XID_Start`, `XID_Continue` | `str.isidentifier`, of the character and of `a` and the character; `_` is not `XID_Start` | from `ID_Start` and `ID_Continue`, less a generated table of what UAX #31 takes out | a table |
| `ID_Start`, `ID_Continue` | from `unicodedata.category`, `Other_ID_Start`, `Other_ID_Continue` and the pattern properties, less on 3.12 the four characters that [`answers.md`](answers.md) names, which `Other_ID_Continue` gained at 15.1 | the same, from `unicode`'s tables | a table |
| `General_Category` | `unicodedata.category` | `unicode`'s tables | a table, which the port answers from |
| `Bidi_Class` | not asked: `unicodedata` has it | a table, which the port answers from: `unicode` has none | a table, which the port answers from |
| NFC, NFD, NFKC, NFKD | `unicodedata` | `golang.org/x/text/unicode/norm`, and the port's own where `norm` [cuts a run](#a-long-run-of-marks-in-go): past 30 marks, and past 30 characters of class 0 that compose backward | `unicode-normalization`, 0.1.26 or later, which is 18.0 |
| `NFKC_Casefold` | from `str.casefold` and NFKC, or a table | from `cases.Fold`, which is wrong for 172 Cherokee letters, or a table | a table |
| `Default_Ignorable_Code_Point` | a table | from `unicode`'s tables | a table |
| Script | a table | a table of 18.0, narrowed by the characters the Go assigns: the one property the host answers that the port does not ask of it, since `unicode.Scripts` is of the Go's version and would give a character of 17.0 no script on 1.26 | a table |
| `White_Space`, `Pattern_White_Space` | a table | `unicode`'s tables | a table |
| Joining types, virama, vowel signs | a table; `unicodedata.combining` for a virama | a table | a table |
| `Script_Extensions`, UTS #39 | a table of each version | a table of each version | a table of each version |

"A table" is one generated from the newest version here, which answers for every host
([`answers.md`](answers.md), The two versions). An answer that the port makes from what its host
gives is tested over every code point against `ucd/`, on each version whose file `ucd/` holds.

What the language does that a writer has to know is in [`differences.md`](differences.md), Ones that
change no answer.

### A long run of marks, in Go

`golang.org/x/text/unicode/norm` puts a text in UAX #15's Stream-Safe form as it normalizes. After
30 characters in a row of a class other than 0, counted in the text decomposed, it puts U+034F
COMBINING GRAPHEME JOINER, in every form and through every function. It cuts the run before it puts
the marks in order, so `q` with 20 of U+0301 and then 20 of U+0316, and `q` with the same marks the
other way about, come out as two texts and not one. `IsNormalString` answers false of `q` with 31 of
U+0316, which is in NFC. `norm` cuts a run of characters of class 0 that compose backward in the
same way: the Gurung Khema vowel signs such as U+16127, the Hangul vowels and trailing
consonants, U+0B3E, and U+0F81 once it is decomposed, each of which composes with the starter
before it and so counts toward the 30. The port answers by UAX #15 for a run of any length.

1. **Which texts.** The port asks `norm` first. `norm` puts U+034F in where it cuts and nowhere
   else, and no form takes one out, so its answer stands where it holds as many of U+034F as the
   text does. A text is in a form where `IsNormalString` says so, or else where the port's form of
   it is the same text.
2. **Apart.** Each character of the text is decomposed alone, by `norm.NFD` or, for the two
   compatibility forms, `norm.NFKD`, which no character is long enough to have cut. Alone is also
   how `norm` takes a Hangul syllable apart, for which `Properties` has no decomposition. A byte
   that is of no character stays as it is, with the class 0.
3. **In order.** Each run of characters whose `Properties(...).CCC()` is not 0 is sorted by it, with
   a stable sort whose time does not grow with the square of the run. `slices.SortStableFunc` is
   one.
4. **Together**, for NFC and NFKC, by the standard's algorithm. A character is tried with the last
   one of class 0 where nothing stands between them, or where the nearest that does has a lower
   class. The two are composed where `norm.NFC` makes one character of them, which holds the
   exclusions. The port reads these pairs from `norm` once, into a sorted table of the characters
   whose decomposition ends in a character that `norm.NFC` composes back, as 961 on Unicode 17.0 in
   about 10 ms, and composes Hangul by the algorithm. It asks `norm` nothing for each pair: one
   call for a pair of a run costs an allocation, and a run of 2,048 of U+16127 cost about 5,000.

`NFKC_CASEFOLD` goes through the port's NFD and NFC, and a skeleton through its NFD, so neither asks
`norm` itself. The family `long-runs` of [`conformance/cases/`](../conformance/cases/README.md) has
such texts in five forms.

This was tried with v0.45.0 on Go 1.26 and 1.27, against the normalization of `conformance/tools/`:
346,456 answers of the four forms on 1.27, 219,292 of them ones that `norm` cuts, and on 1.26 the
213,468 whose characters it has. None differed. A text of 2,048 bytes that is all marks takes 0.07
to 0.25 ms, and one of 1 MiB about 512 times that.

### A long run of marks, in Python

`unicodedata.normalize` puts the marks of a text in order by a sort whose time grows with the square
of a run, and so does its decomposition of U+0F81, in CPython 3.12.0, 3.13.0 and 3.14.0. 3.12.16,
3.13.18, 3.14.11 and 3.15.3 are linear. The port answers by the host in every form, adds no limit of
its own to a form, and says what a text of 2,048 code points costs on each in its README. The input
ceiling bounds it, and the longest text a port puts in a form is 8,192 code points. The limit on
marks in a row bounds each sort in a parser to 63 non-starters in a row, 62 under `NFKC_CASEFOLD`:
each port times that text, U+1F82 and 30 of U+0344, and says so in its README. That guard bounds the
sort and not expansion: the dearest texts a parser reads are 8,192 of U+FDFA under `NFKC` and
`NFKC_CASEFOLD`. Their value passes any `max_length`, so each is refused for its length after the
form, and a port times it with a `max_length` of 2,048. The Go finds `a` and 8,191 of U+1FAF
under `NFKC_CASEFOLD` dear too. A new port times those as well, and states its figures in its
README, as each port's does ([`parser.md`](parser.md), What the guard bounds).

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
[`conformance/cases/`](../conformance/cases/README.md) and asks it of its format, or its parser
where it has no format yet: its reader. That README is all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port: the pin
  that its tables are generated from. A script of the port fetches it, in CI as on a desk. A suite
  that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It runs on every host that the port's CI has. It skips no case but those of a capability the port
  declares it lacks there. The declaration is a row of [`differences.md`](differences.md),
  Capability declarations. `write_reasons` and `count` skip nothing: a port that declares
  `write_reasons` holds every refused write to the verdict alone, and one that declares `count`
  compares no count. No case marks `write_reasons` or `write_options` here.
- It asserts how many cases it ran and how many it skipped.
- It asks every write the contract's rules ask of the cases: the write of a text of every `input`,
  which appends the text as given where the read reads it, and the write again of a value read and
  refused for a length, as the README's section A write says. The identifier a read answers is a
  text, and the cases of it are inputs, so it asks no write of its own.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant --kind
  answer` makes the copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing.
- The library's own refusal for a length carries its count beside its bound
  ([`surface.md`](surface.md)). A port whose refusal does not carry it yet declares `count`, and
  its reader compares no count.
- The port's own tests hold what no case states: every question but the format's, by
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
3. The release that aligns it, on the owner's word: the current `MAJOR.MINOR`, at a patch of its
   own ([`releasing.md`](releasing.md)).
