# ltr8-unicode-identifier — the project hub

This repository is the hub of ltr8-unicode-identifier, one library in several languages. It holds
what the ports share and none of them owns, and the project is managed from here: its issues, its
data files, its comparison and its versions, for every port. `README.md` is the account anyone
arriving from a port reads, and its tables are the record of what is released and what was
compared. `CONTRIBUTING.md` is the rule for third parties. This file is how to work here.

A session here manages the ports. It keeps them answering alike, holds what they share, keeps the
issues of every port, and gives a port's work to a worker. It writes no port's code itself.

The project's documentation is published at https://ltr8.io. Another agent tracks this repository
for changes and updates the website from them, so what is on `main` here is the website's source.
The manager does not edit the website: what the website should say is written here.

## The ports

Each is its own repository, a sibling directory of this one, with its own `CLAUDE.md`, build,
history and release steps. Its issues are here.

| Port       | Directory                              | Repository                                   | Package                                          |
| ---------- | -------------------------------------- | -------------------------------------------- | ------------------------------------------------ |
| Java       | `../ltr8-unicode-identifier-java`       | `ltr8-io/ltr8-unicode-identifier-java`       | `io.ltr8:ltr8-unicode-identifier`, Maven Central |
| TypeScript | `../ltr8-unicode-identifier-typescript` | `ltr8-io/ltr8-unicode-identifier-typescript` | `@ltr8/unicode-identifier`, npm                  |
| Python     | `../ltr8-unicode-identifier-python`     | `ltr8-io/ltr8-unicode-identifier-python`     | `ltr8-unicode-identifier`, PyPI                  |
| Go         | `../ltr8-unicode-identifier-go`         | `ltr8-io/ltr8-unicode-identifier-go`         | `ltr8.io/unicode-identifier`, a tag |
| Rust       | `../ltr8-unicode-identifier-rust`       | `ltr8-io/ltr8-unicode-identifier-rust`       | `ltr8-unicode-identifier`, crates.io             |

A new port's directory is `../ltr8-unicode-identifier-<language>` and its repository
`ltr8-io/ltr8-unicode-identifier-<language>`. The Python, the Go and the Rust each hold a first
implementation, and have released nothing. `docs/adding-a-port.md` is what the writer of a port is
sent to.

## What is here, and what is not

| Here                                                            | In a port                                  |
| --------------------------------------------------------------- | ------------------------------------------ |
| `ucd/` — the Unicode data files, byte for byte                  | its tables, generated from them            |
| `conformance/` — the questions, the drivers, the comparison     | its own tests                              |
| `conformance/cases/`, `tools/` — the parser's stated cases      | its reader of them, at a pinned commit     |
| `docs/surface.md` — each question's name in each language       | its public surface and its README          |
| `docs/answers.md` — what each question answers                  | the code that answers it                   |
| `docs/differences.md` — where ports differ on purpose           | its design, in its `CLAUDE.md`             |
| `docs/parser.md` — what a parser of identifiers answers         | its parser                                 |
| `docs/adding-a-unicode-version.md`, `docs/adding-a-port.md`     | how its build does each                    |
| `docs/releasing.md` — the rules every release keeps             | its release steps and its registry         |
| `.claude/skills/` — the brief for a worker, and the comparison  | no skill: its `CLAUDE.md` holds its checks |
| the issues, for every port, with their labels and milestones    | none: its repository takes no issues       |
| `CONTRIBUTING.md` — the rule for third parties                  | a `CONTRIBUTING.md` that points here       |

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
  `CLAUDE.md` in full, and is held to it. The `/port-work` skill is the brief.
- **All work goes through a pull request**, here and in every port, prose included. Nothing is
  committed to `main` directly, and `main` is protected in every repository: it takes only a pull
  request, and in a port only one whose CI jobs passed. The jobs required are the names the port's
  CI matrix gives them, and move when the matrix does.
- **A pull request of code is assessed by an agent that did not write it.** The assessor is given
  the repository and the pull request and nothing else: not the writer's session, and not the
  manager's brief or conclusions. Code is what a build, a test, a workflow, the comparison or a
  package reads. A pull request of documentation alone, prose that none of them reads, needs no
  assessment.
- **The manager merges every pull request**, as a merge commit, when its checks passed and its
  assessment is clean. A finding goes back to the writer, and the pull request is assessed again.
  A worker never merges.
- **Only a release waits for the owner's word**: its tag, for that version of that port, and its
  publishing. A commit to a branch, a pull request and a merge wait for nothing. A worker is never
  told to tag or publish.
- **Publishing to a registry is the owner's own act**: a Central deployment published, an npm
  stage approved. No agent takes it.
- **A difference is deliberate only when it is written down**: an entry of `docs/differences.md`,
  and, where it changes an answer, a rule in `conformance/compare.mjs` naming the entry. Both in
  one change.
- **What a port publishes is permanent.** Read `docs/releasing.md` before any step of a release.
- **A merged branch is deleted once its issue is closed**, on GitHub and in the local clones, here
  and in each port. The merge commit keeps its history on `main`.

## Issues

- Issues live here only. Issues are switched off on every port's repository; a report about any
  port, or about the project, is filed at
  https://github.com/ltr8-io/ltr8-unicode-identifier/issues.
- An issue is labelled with the ports it affects, and links the pull request that fixes it in
  each. The labels, each with its description on GitHub:

  | Label              | Description                                            |
  | ------------------ | ------------------------------------------------------ |
  | `port: java`       | Affects the Java port                                  |
  | `port: typescript` | Affects the TypeScript port                            |
  | `port: python`     | Affects the Python port                                |
  | `port: go`         | Affects the Go port                                    |
  | `port: rust`       | Affects the Rust port                                  |
  | `all ports`        | Affects every port                                     |
  | `conformance`      | The conformance suite or a disagreement between ports  |
  | `hub`              | The hub itself: its documents, its process             |
  | `new port`         | A port to another language                             |

- `all ports` stands in place of the per-port labels. It means every port in the README's table
  when the fix is released, a port added meanwhile included.
- A milestone is a minor or major version, titled `MAJOR.MINOR.0`. An issue that a patch of one
  port fixes is labelled with that port and sits in no milestone; it closes when that port
  releases the patch. A milestone made before the rule, such as `1.0.1`, keeps its name.
- An issue that names ports is closed when its fix is released in every port it names, not when a
  pull request merges. A port's commits and pull request name the issue as
  `Refs ltr8-io/ltr8-unicode-identifier#N`, never with a closing keyword (`Closes`, `Fixes`),
  which would close it at the merge.
- An issue that names no port (`hub`, `conformance`) is closed when the change that settles it is
  on `main` here. A `new port` issue is closed when the port has released the project version.
- The outstanding work is the open issues and nothing else: no repository keeps a backlog file.

## A change, from issue to release

1. The issue here: the defect or the goal, with its reduction, labelled with the ports it affects,
   in the milestone of the project version that will ship it. A difference between ports quotes
   the standard that settles it.
2. Where the defect is one of an answer, the text that shows it, added to the corpus
   (`conformance/corpus.mjs`, at the end), and to each port's own tests.
3. A pull request in each port affected, each made by that port's own `CLAUDE.md`, by a worker
   (`/port-work`). Each names the issue, and the issue links each.
4. The comparison on the working trees before a pull request merges. All ports green. Each pull
   request of code is assessed, and merges when its CI passed for its head commit and its
   assessment is clean. The comparison is run again on the merged `main` branches.
5. The release of the project version in every port, each by that port's own Releasing section,
   on the owner's word for that version of that port. A port with nothing to change releases it
   too. A patch is released by one port alone. `docs/releasing.md` is the rule.
6. `README.md`'s tables name the version each port has released, and this repository is tagged
   `vMAJOR.MINOR.0` for a minor or major version.

The exception is a change of prose alone in a port: its README, its `CLAUDE.md`, a comment. It
goes through a pull request as every change does, needs no issue here and no assessment, and does
not move the project version; what a registry shows of it changes with the port's next release.

## A change here

A change to this repository goes through a pull request too. `conformance/`, `ucd/` and
`scripts/` are code, and a pull request that touches one is assessed. The documents and the
skills are documentation. Before the pull request is opened:

1. **`node conformance/corpus.mjs --check`.** A text is added in `corpus.mjs`, at the end, and
   `corpus.txt` regenerated; no earlier text moves.
2. **`scripts/check-ucd.sh`.** A data file added or moved is the file unicode.org serves, byte for
   byte, with its row in `ucd/SOURCES.txt`. The pull request says how it was fetched and that it
   was not edited.
3. **`conformance/run.sh java typescript go python`, and `conformance/run.sh java typescript rust`
   on hosts of 18.0, for a change to the comparison, a driver or the corpus**, with the hosts that
   ran and the Unicode version they carry. The Rust carries 18.0 alone, so a run that names no
   port ends `2` on any other version. A change that should catch a difference is
   shown to catch it: plant the difference, watch the run end `1`, restore.
4. **`python3 conformance/tools/check.py`, for a change to the stated cases, their tools or
   `ucd/`.** A case is added in `write_cases.py`, at the end of its group, and the families written
   again; no id moves. An answer is worked out from the standards and never taken from a port. Where
   a port answers otherwise, the case is right until the standard says it is not.
5. **A rule in `compare.mjs` and its entry in `docs/differences.md` are one change**, each naming
   the other, and the rule allows no more than the entry says.
6. **`README.md`, `docs/surface.md`, `docs/answers.md` and `docs/differences.md` say what is so.** A
   port's name, an answer, a version carried, a release and a comparison run each change them.
7. **The open issues are swept** (`gh issue list`): one the change settles is named in the commit,
   and one it makes false is edited.
8. **Prose is in the present tense and wrapped at 100 characters**, and nothing added names a
   person, a credential or a machine's own path.

The commit ends `Closes #N` where the issue names no port (`hub`, `conformance`) and the change
settles it, and `Refs #N` where it names ports. A CI result, in a repository that has CI, is
matched to the head commit's SHA before it is believed: `gh pr checks` can answer with an earlier
commit's run. The merge is `gh pr merge <n> --merge`.

## Versions

- The ports agree on `MAJOR.MINOR`, and the patch is each port's own, by the owner's ruling of
  2026-12-16. Every port at `1.0.x` has the same surface and gives the answers of the suite at
  `1.0`, on hosts of one Unicode version, but for the differences `docs/differences.md` lists, and
  a comparison that passed between the commits released. The project version is that
  `MAJOR.MINOR`.
- A minor or major version changes what a caller sees: a feature, a member of a closed set, or an
  answer the suite asks for. It is released in every port together, and a port with nothing to
  change still releases the number.
- A patch is one port's: a fix to a defect against the suite, to the cost or to the build, or
  packaging that its language alone needs and that breaks no dependent, such as a Cargo feature
  that is on by default. It changes nothing of the surface and no answer the suite asks for. It is
  released in that port alone and moves no other port's number.
- A Go port is tagged with a minor or major version only when every port is ready to release it,
  and with a patch when it is ready itself.
- The comparison at project version `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`.
  The hub's patch stays 0, and a patch of a port moves no tag here.
- A prerelease is a port's own and carries no claim of alignment. Its spelling differs by
  ecosystem: `-SNAPSHOT` in Maven, `1.0.2-rc.0` on npm.
- A new port joins at the current `MAJOR.MINOR`, at a patch of its own, normally `.0` and higher
  where its registry already holds that number, once the comparison passes.
- Where things stand is `README.md`'s table: the project version is 1.0, released as 1.0.1 by the
  Java and the TypeScript.

## Contributions

Pull requests from third parties are not accepted, here or in any port: a change is made by the
project across every port at once, from an issue here. `CONTRIBUTING.md` says so to third parties,
and GitHub's setting that restricts pull-request creation to collaborators enforces it.

## Commands

```bash
# the comparison, which names the Rust on hosts of 18.0 alone
JAVA_HOME=<a JDK of the Node's Unicode version> conformance/run.sh java typescript go python
JAVA_HOME=<a JDK of 18.0> conformance/run.sh java typescript rust
node conformance/corpus.mjs --check    # corpus.txt is what its generator writes
python3 conformance/tools/check.py     # the stated cases: their form, and every answer again
scripts/check-ucd.sh                   # ucd/ is what SOURCES.txt lists, and every port pins main
gh issue list --milestone X.Y.Z        # what a project version waits on
```

JDKs on the development machine are SDKMAN's, one directory a version under
`~/.sdkman/candidates/java/`. The Node on the path carries Unicode 16.0; the others are fnm's
(`fnm list`), and `fnm exec --using=<version> conformance/run.sh java typescript` runs the
comparison on one. `node -p process.versions.unicode` says what a Node carries; the runner says
what each host carries and refuses hosts that differ. The Go's host is the `go` on the path, and
`GOTOOLCHAIN=go1.26.0` gives the older, whose Unicode is 15.0; the Go's driver builds in the
temporary directory. The Python's is `PYTHON`, or the `python3` on the path: 3.12
carries 15.0, 3.13 15.1, 3.14 16.0 and 3.15 17.0, and its driver writes nothing but its output. The
Rust's host is its own tables, of 18.0, so it is named only on hosts of 18.0.

## Working here

- **A change starts here and ends here.** The difference or the goal is an issue here; each
  port's change is that port's, by a worker; the comparison is run on the working trees before a
  pull request merges, and again on the merged `main` branches.
- **What comes back from a worker is a claim.** Its diff is read line by line and its result
  verified by running it, before its pull request merges.
- **A port's change that a consumer can see** is reported with the consumers known to import it.
  The TSON implementations import these libraries; their repositories are other people's work, and
  what they must change is told to the owner, not done from here.
- **`README.md`'s tables and its account of the comparison are kept true**: a port's release, a
  version carried and a comparison run each change them in the same change. The comparison is
  recorded with the commit of each port compared.

## Conventions

- Prose says what is so now: present tense, no dates, no "used to", no "no longer". A comment says
  why, never what. An edit deletes what it makes untrue.
- Markdown is wrapped at 100 characters, tables excepted.
- A data file under `ucd/` is never edited: it is the file unicode.org serves, or it is wrong.
- `conformance/corpus.txt` is generated; a text is added in `corpus.mjs`, at the end. So are the
  families of `conformance/cases/`, by `write_cases.py`.
- `conformance/tools/ltr8cases.py`, `ruff.toml` and the contract in `conformance/cases/README.md`
  are ltr8-io-standards', copied byte for byte. A change to them is made there.
- A driver calls its port's public surface and nothing else.
- Nothing here names a person, a credential, or a machine's own paths beyond the sibling
  directories.
- Plain voice: short declarative sentences, no marketing, no emoji.
- No literal control character in any file but a data file under `ucd/`, nor a BOM, NEL, LS or
  PS: an escape where one must be shown.
- Every repository carries the project's copyright line, `Copyright (c) 2026, Litterat Pty Ltd.`,
  in its `NOTICE` and in its README's Licence section, where the company's name links to
  https://litterat.io. Every README says the documentation is published at https://ltr8.io.
- What is true is verified by running it before it is written down: a version from the registry
  or the build file, a link by following it, a figure from a run.
