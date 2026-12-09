# Adding a port

A port is the library in another language: the same questions, answered as that language's
platform answers them.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the host answer?** List the Unicode properties and normalization forms the
   platform gives, and for which Unicode version, and how a program tells that version. That list
   decides what the port carries: a table only for what the host does not answer, or answers for
   another version. It is the port's first design decision and goes in its `CLAUDE.md`.
3. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice.
4. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

No port is the reference. A new port is written to the standards, and reads the existing ports
for how each answers a question in its idiom.

## The repository

`ltr8-io/ltr8-unicode-identifier-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, its conventions, its invariants each with the test that
  holds it, and its release steps. It says the port is managed from here. A worker on the port
  reads that and not this repository's.
- in that `CLAUDE.md`, the checks the port makes before a pull request is opened, and how a
  change reaches its `main`: through a pull request, assessed where it is of code, which the
  manager merges.
- the data files read from `ucd/` here at a pinned commit, and tables generated from them by a
  program that gives the same output on every host. No table is written by hand.
- no runtime dependency.
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- CI on the oldest runtime the package admits and on the newest released line, each with its own
  Unicode data.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues, the wiki and Projects off, the creation of pull requests restricted to collaborators, and
`main` protected so that it takes only a pull request whose CI jobs passed. Its package's issues
URL is this repository's.

## Joining the comparison

A driver under `conformance/drivers/<port>/`, as [`conformance/README.md`](../conformance/README.md)
describes. A port is one of the ports when the comparison passes against the others on hosts of
one Unicode version, every difference being an entry of `differences.md`.

## Joining the project

1. A release candidate through a trusted publisher, with no token stored anywhere, approved by
   the owner.
2. Its rows in `README.md`, its row in `CLAUDE.md`'s table of ports, its option in the issue
   form, and its label `port: <language>`.
3. The release that aligns it: the current project version
   ([`releasing.md`](releasing.md)).
