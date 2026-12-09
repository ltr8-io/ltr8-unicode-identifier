# ltr8-unicode-identifier — one library, several ports

This repository is the manager's: what the ports of `ltr8-unicode-identifier` share and none of
them owns. `README.md` is the account; this file is how to work here.

A session here manages the ports. It keeps them answering alike, holds what they share, and gives
a port's work to a worker. It writes no port's code itself.

## The ports

Each is its own repository, a sibling directory of this one, with its own `CLAUDE.md`, build,
`/shipit` skill, issues, history and release steps.

| Port       | Directory                              | Repository                                   |
| ---------- | -------------------------------------- | -------------------------------------------- |
| Java       | `../ltr8-unicode-identifier-java`       | `ltr8-io/ltr8-unicode-identifier-java`       |
| TypeScript | `../ltr8-unicode-identifier-typescript` | `ltr8-io/ltr8-unicode-identifier-typescript` |

## What is here, and what is not

| Here                                                            | In a port                                  |
| --------------------------------------------------------------- | ------------------------------------------ |
| `ucd/` — the Unicode data files, byte for byte                  | its tables, generated from them            |
| `conformance/` — the questions, the drivers, the comparison     | its own tests                              |
| `docs/surface.md` — each question's name in each language       | its public surface and its README          |
| `docs/differences.md` — where ports differ on purpose           | its design, in its `CLAUDE.md`             |
| `docs/adding-a-unicode-version.md`, `docs/adding-a-port.md`     | how its build does each                    |
| `docs/releasing.md` — the rules every release keeps             | its release steps and its registry         |
| `.claude/skills/shipit` — the flow every port's skill is        | its `/shipit`, with its own checks         |
| `BACKLOG.md` — work that belongs to no single port              | its backlog and its issues                 |

## The rules

- **No port is the reference.** The standards are: UAX #31, UAX #15, UTS #39, and the Unicode
  Standard's chapter 3 for the folds. Two ports that differ are settled by reading the standard for
  the version asked, and the reading is quoted in the issue. Never by which port is older, or
  published, or in the majority. The first difference this project settled went against the port
  that was already on Maven Central.
- **The host wins over parity.** A port answers as its platform does. Where matching another port
  would mean answering against the host, the port keeps the host's answer and the difference is
  listed in `docs/differences.md`. A table of a property the host answers is never the fix.
- **A worker does not inherit a port's context from here.** A session in this directory loads this
  file, not the port's. A worker given a port's work is told, first, to read that port's
  `CLAUDE.md` and its `.claude/skills/shipit/SKILL.md` in full, and is held to them. The
  `/port-work` skill is the brief.
- **The stops are the owner's, in every repository.** Before each commit and at each open pull
  request; a merge, a tag and a release each on the owner's word for that one. A word given to the
  manager for one port's change is not a word for another port's, and a worker is never told to
  merge, tag or publish.
- **A difference is deliberate only when it is written down**: an entry of `docs/differences.md`,
  and, where it changes an answer, a rule in `conformance/compare.mjs` naming the entry. Both in
  one change.
- **What a port publishes is permanent.** Read `docs/releasing.md` before any step of a release.

## Commands

```bash
JAVA_HOME=<a JDK of the Node's Unicode version> conformance/run.sh   # the comparison
node conformance/corpus.mjs --check    # corpus.txt is what its generator writes
scripts/check-ucd.sh                   # every port's copy of the data files is ucd/
```

JDKs on the development machine are SDKMAN's, one directory a version under
`~/.sdkman/candidates/java/`. The Node on the path carries Unicode 16.0; the others are fnm's
(`fnm list`), and `fnm exec --using=<version> conformance/run.sh` runs the comparison on one.
`node -p process.versions.unicode` says what a Node carries; the runner says what each host
carries and refuses hosts that differ.

## Working here

- **A change to a shared answer starts here and ends here.** The difference or the goal is an
  issue; each port's change is that port's, through its flow, by a worker; the comparison is run
  on the working trees before any commit is proposed, and again on the merged `main` branches.
- **A port's change that a consumer can see** is reported with the consumers known to import it.
  The TSON implementations import these libraries; their repositories are other people's work, and
  what they must change is told to the owner, not done from here.
- **`README.md`'s two tables are kept true**: a port's release, a version carried and a comparison
  run each change them in the same change.
- **`BACKLOG.md` is the outstanding work and nothing else.** An item that ships comes out
  entirely.

## Conventions

- Prose says what is so now: present tense, no dates, no "used to", no "no longer". A comment says
  why, never what. An edit deletes what it makes untrue.
- Markdown is wrapped at 100 characters, tables excepted.
- A data file under `ucd/` is never edited: it is the file unicode.org serves, or it is wrong.
- `conformance/corpus.txt` is generated; a text is added in `corpus.mjs`, at the end.
- A driver calls its port's public surface and nothing else.
- Nothing here names a person, a credential, or a machine's own paths beyond the sibling
  directories.
