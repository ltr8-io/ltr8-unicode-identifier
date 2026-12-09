---
name: port-work
description:
  Give work on one port of ltr8-unicode-identifier to a worker agent, and take it back - the brief
  that makes the worker read the port's own CLAUDE.md, the scope, the stop it keeps, what it
  reports, the assessment by an agent that did not write the change, and the merge. Use whenever a
  change is needed in a port's repository (a fix, a feature, a Unicode version, a rename), and when
  the same change is needed in several ports at once.
---

# Give a port's work to a worker

The manager writes no port's code. A worker does, in the port's directory, under the port's rules.

A worker started from here knows only what its brief says. It has not read the port's `CLAUDE.md`,
and this repository's is not the port's: the port's conventions, its invariants, its build and its
checks are in the port, and the brief sends the worker there before anything else.

## 1. Before the brief

- **One worker a port at a time.** Two in one working tree overwrite each other. Several ports at
  once is one worker each, started together.
- **The port's tree is clean and on `main`, up to date**, or the brief says what is there and why.
- **The why is written down**: an issue here, labelled with the ports it affects and in its
  milestone. A port's repository takes no issues.
- **A release is not a worker's.** A tag and a publish wait for the owner's word, and neither is
  ever in a brief.

## 2. The brief

Write it for a capable engineer who has never seen this project. In this order:

1. **Where.** The port's directory, absolute. "Work only in this directory."
2. **Read first.** "Before anything else, read `CLAUDE.md` in this directory, in full. It is the
   rule for this repository and it overrides your defaults." For a design question, the README
   too.
3. **The goal and why.** The issue, as `ltr8-io/ltr8-unicode-identifier#N`, the reduction, both
   ports' answers, and the standard's words that settle it. What done looks like, as a behaviour
   and a test.
4. **What is known and ruled out.** What was tried, what the other port does and where, what must
   not change. Point at files; do not paste them.
5. **The scope.** What is in, and what is not: other findings are reported, not fixed.
6. **The checks.** The port's own, those its `CLAUDE.md` lists before a pull request is opened,
   every one, with the fix's test shown to fail without the fix.
7. **The stop.** "An open pull request, with CI passed for its head commit, matched to the SHA.
   Commit and push as the work needs: nothing waits. Open no issue in the port. The commit and
   the pull request name the issue as `Refs ltr8-io/ltr8-unicode-identifier#N`, never with a
   closing keyword. Never merge, tag, publish or release, and never change another repository or
   a repository's settings."
8. **The report.** The pull request and its head commit; what changed, file by file; each check
   and its result, with the count of tests and the host they ran on; what was not done or not
   verified; anything found outside the scope.

## 3. When the worker reports

Its report is a claim. Before the pull request merges:

- **Read the diff**, line by line (`gh pr diff <n>`, in the port).
- **Run the comparison** on the working trees, the port on its branch (`/conformance`). A fix to
  a shared answer shows as a difference gone, and nothing else moved.
- **Match the CI result to the head commit.** `gh pr checks` can answer with an earlier commit's
  finished run:

  ```
  SHA=$(gh pr view <n> --json headRefOid -q .headRefOid)
  gh run list --branch <branch> --json headSha,databaseId,status,conclusion \
    --jq ".[] | select(.headSha == \"$SHA\")"
  gh run watch <id> --exit-status        # never piped: a pipe reports the last command's status
  ```

- **Update what is here**: `docs/surface.md` for a name, `docs/differences.md` and its rule for a
  difference, `README.md`'s tables, and the issue, which links each port's pull request.

## 4. The assessment

A pull request of code is assessed by an agent that did not write it. Code is what a build, a
test, a workflow, the comparison or a package reads; a pull request of prose alone is not
assessed.

The assessor is a new agent: not the worker, and not a copy of the manager's session. Its brief
is the repository and the pull request and nothing else. It holds none of the manager's brief to
the worker, the worker's report, or what the manager concluded from either, since an assessor
told what to find finds it:

> Work in `<the port's directory>`, and change nothing in it or anywhere else. Read `CLAUDE.md`
> there in full. Assess pull request `<n>` of this repository (`gh pr view <n>`,
> `gh pr diff <n>`): whether it does what it says, whether what it does is correct, whether it
> keeps this repository's rules, and what it leaves untested. Read the code around the change,
> and run what you need to. Comment nowhere and push nothing. Report each finding with its file
> and line, what goes wrong and how you know, or report that there is none.

A finding goes back to the worker, as the assessor wrote it. The pull request, changed, is
assessed again, by another new agent.

## 5. The merge

The manager merges, in the port: `gh pr merge <n> --merge`, when CI passed for the head commit
and the assessment is clean. Then the comparison on the merged `main` branches.

The issue stays open: it closes when its fix is released in every port it names. The branch is
deleted, on GitHub and in the local clone, once the issue is closed.
