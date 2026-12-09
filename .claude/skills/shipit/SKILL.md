---
name: shipit
description:
  Take finished work in this repository from working tree to an open pull request - the checks
  before the commit (the corpus, the data files, the comparison, the docs), then issue, branch,
  commit, PR. It is also the flow every port's own /shipit skill is, with that port's checks. Use
  when the user says "ship it", "same flow", "issue, branch, PR" for a change here; for a change
  to a port, use the port's skill, through /port-work.
---

# Ship a change

The flow for work on what the ports share: `conformance/`, `ucd/`, `scripts/` and the skills. A
small change to prose alone (`README.md`, `CONTRIBUTING.md`, `CLAUDE.md`, `docs/`) skips it:
commit directly on `main` when asked to commit.

Every port's `/shipit` is this flow with the port's own checks in step 1, and with the issue
here: a port opens none, and its commit and pull request name this repository's as
`Refs ltr8-io/ltr8-unicode-identifier#N`. A port's change is shipped by the port's skill, in the
port's directory.

Two stops are built in, and neither is optional:

- **Stop before each commit.** Report what was verified and wait for the word. An earlier "commit"
  covered the earlier commit.
- **Stop at the open PR.** Green CI is the moment to report and stop, never the signal to merge. A
  merge needs the user's instruction _for that PR_; previous merges, a plan you narrated, or
  "waiting on CI" authorise nothing. Write "ready to merge on your word", not "I'll merge when CI
  passes".

## 1. Before the commit

Run these and report the results; fix what fails.

1. **`node conformance/corpus.mjs --check`.** A text was added in `corpus.mjs`, at the end, and
   `corpus.txt` regenerated; no earlier text moved.
2. **`scripts/check-ucd.sh`.** A data file added or moved is the file unicode.org serves, byte for
   byte, with its row in `ucd/SOURCES.txt`. Say how it was fetched and that it was not edited.
3. **`conformance/run.sh`, for a change to the comparison, a driver or the corpus.** Say which
   hosts ran and which Unicode version they carry. A change that should catch a difference is shown
   to catch it: plant the difference, watch the run end `1`, restore.
4. **A rule in `compare.mjs` and its entry in `docs/differences.md` are one change**, each naming
   the other, and the rule allows no more than the entry says.
5. **`README.md`, `docs/surface.md` and `docs/differences.md` say what is so.** A port's name, a
   version carried, a release and a comparison run each change them.
6. **Sweep the open issues** (`gh issue list`). Ask of each "does this change settle it, or make
   what it says false?" One it settles is named in the commit; one it makes false is edited.
7. **Prose is in the present tense and wrapped at 100 characters**, and nothing added names a
   person, a credential or a machine's own path.

## 2. Issue, branch, commit, PR

1. The issue, where there is none yet: `gh issue create`, the defect or the goal with the
   reproduction, labelled with the ports it affects (`CLAUDE.md`, Issues) and in the milestone of
   the project version that ships it. The issue is the durable record of _why_. A difference
   between ports quotes the standard that settles it, and each port's fix names it.
2. Branch off `main`.
3. One commit (or the cadence the user set). The message ends `Closes #N` where the issue names
   no port (`hub`, `conformance`) and this change settles it, and `Refs #N` where it names ports:
   that one closes when its fix is released in every port it names. Then the co-author line.
4. `git push -u origin <branch>`, then `gh pr create --base main`.

## 3. CI, verified against HEAD

`gh pr checks --watch` can return at once with the _previous_ commit's finished run. Match the run
to the commit:

```
SHA=$(git rev-parse HEAD)
gh run list --branch "$(git branch --show-current)" --json headSha,databaseId,status,conclusion \
  --jq ".[] | select(.headSha == \"$SHA\")"
gh run watch <id> --exit-status        # never piped: a pipe reports the last command's status
gh run view <id> --json headSha,status,conclusion
```

Report the PR link and the conclusion for that SHA. Then stop.

## 4. On the user's word to merge

`gh pr merge <n> --merge`: a merge commit, which keeps the branch visible in history. Then check
the issue closed, where the commit closes it.
