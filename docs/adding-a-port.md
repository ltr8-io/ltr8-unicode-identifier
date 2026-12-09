# Adding a port

A port is the library in another language: the same questions, answered as that language's
platform answers them.

## Before any code

1. **What does the host answer?** List the Unicode properties and normalization forms the
   platform gives, and for which Unicode version, and how a program tells that version. That list
   decides what the port carries: a table only for what the host does not answer, or answers for
   another version. It is the port's first design decision and goes in its `CLAUDE.md`.
2. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice.
3. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-unicode-identifier-<language>`, beside the others, with:

- a `CLAUDE.md` of its own: its build, its conventions, its invariants each with the test that
  holds it, and its release steps. A worker on the port reads that and not this repository's.
- a `/shipit` skill that is this repository's flow
  ([`.claude/skills/shipit`](../.claude/skills/shipit/SKILL.md)) with the port's own checks before
  a commit.
- the data files read from `ucd/` here at a pinned commit, and tables generated from them by a
  program that gives the same output on every host. No table is written by hand.
- no runtime dependency.

## Joining the comparison

A driver under `conformance/drivers/<port>/`, as [`conformance/README.md`](../conformance/README.md)
describes. A port is one of the ports when the comparison passes against the others on hosts of
one Unicode version, every difference being an entry of `differences.md`.

Then its rows in `README.md`.
