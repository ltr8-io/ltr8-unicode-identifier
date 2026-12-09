# Releasing

A release is one port's, to its language's registry, by the steps in that port's `CLAUDE.md`. What
is common is here.

## The rules every port keeps

- **A published version is permanent**, on Maven Central and on npm alike. No step of a release is
  taken without the owner's word for that version of that port, and the word for one version is
  not the word for the next.
- **Only the owner publishes.** What an agent does ends at a version held by the registry and
  shown to nobody: a validated deployment on Maven Central, a staged version on npm.
- **No credential is stored in a repository**, and none is printed or exported into a shell.
- **A release is of a tagged commit on `main`**, `v<version>`, whose CI passed.

## Before a port releases

1. The comparison passes between the commit to be released and the other ports' `main` branches,
   on hosts of one Unicode version (`conformance/run.sh`), or the report says which hosts were not
   to be had.
2. Every difference is an entry of [`differences.md`](differences.md).
3. [`surface.md`](surface.md) has the names the version fixes. Before a port's first version the
   names are free; after it, a rename is a major version.

## After

`README.md`'s table of where each port stands, and the backlog entry for the release comes out.

## Across the ports

No port waits on another to release. A defect found in two ports is fixed and released in each,
and a port that reads another's files at a pinned commit moves its pin when that one releases.

| Port       | Registry      | Its steps                                           |
| ---------- | ------------- | --------------------------------------------------- |
| Java       | Maven Central | `ltr8-unicode-identifier-java/CLAUDE.md`, Releasing |
| TypeScript | npm           | `ltr8-unicode-identifier-typescript/CLAUDE.md`, Releasing |
