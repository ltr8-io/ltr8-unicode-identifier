---
name: port-work
description:
  Give work on one port of ltr8-unicode-identifier to a worker agent, and take it back - the brief
  that makes the worker read the port's own CLAUDE.md and shipit skill, the scope, the stops it
  keeps, what it reports, and what the manager checks before telling the owner. Use whenever a
  change is needed in a port's repository (a fix, a feature, a Unicode version, a rename), and when
  the same change is needed in several ports at once.
---

# Give a port's work to a worker

The manager writes no port's code. A worker does, in the port's directory, under the port's rules.

A worker started from here knows only what its brief says. It has not read the port's `CLAUDE.md`,
and this repository's is not the port's: the port's conventions, its invariants, its build and its
flow are in the port, and the brief sends the worker there before anything else.

## 1. Before the brief

- **One worker a port at a time.** Two in one working tree overwrite each other. Several ports at
  once is one worker each, started together.
- **The port's tree is clean and on `main`, up to date**, or the brief says what is there and why.
- **The why is written down**: an issue here, labelled with the ports it affects and in its
  milestone. A port's repository takes no issues.
- **Know what the owner has said.** The word to prepare a change is not the word to commit it.

## 2. The brief

Write it for a capable engineer who has never seen this project. In this order:

1. **Where.** The port's directory, absolute. "Work only in this directory."
2. **Read first.** "Before anything else, read `CLAUDE.md` and
   `.claude/skills/shipit/SKILL.md` in this directory, in full. They are the rules for this
   repository and they override your defaults." For a design question, the README too.
3. **The goal and why.** The issue, as `ltr8-io/ltr8-unicode-identifier#N`, the reduction, both
   ports' answers, and the standard's words that settle it. What done looks like, as a behaviour
   and a test.
4. **What is known and ruled out.** What was tried, what the other port does and where, what must
   not change. Point at files; do not paste them.
5. **The scope.** What is in, and what is not: other findings are reported, not fixed.
6. **The checks.** The port's own, from its shipit skill, step 1, every one, with the fix's test
   shown to fail without the fix.
7. **The stop.** One of:
   - "Leave the change in the working tree. Do not commit, branch or push." — the default.
   - "The owner has said to ship this change: follow the port's shipit skill to an open pull
     request with CI green for the head commit, and stop there." — only when the owner said so
     for this change in this port.

   With the second: "Open no issue in the port. The commit and the pull request name the issue as
   `Refs ltr8-io/ltr8-unicode-identifier#N`, never with a closing keyword."

   And always: "Never merge, tag, publish or release, and never change another repository or a
   repository's settings."
8. **The report.** What changed, file by file; each check and its result, with the count of tests
   and the host they ran on; what was not done or not verified; anything found outside the scope.

## 3. When the worker reports

Its report is a claim. Before telling the owner:

- **Read the diff** in the port (`git -C <port> diff`, or the pull request's).
- **Run the comparison** on the working trees (`/conformance`). A fix to a shared answer shows as
  a difference gone, and nothing else moved.
- **Check the port's own stops were kept**: nothing committed or pushed that the owner did not
  ask for.
- **Update what is here**: `docs/surface.md` for a name, `docs/differences.md` and its rule for a
  difference, `README.md`'s tables, and the issue, which links each port's pull request.

Then report to the owner: what each port's change is, what was verified and on which hosts, what
was not, what a consumer will see, and what waits on their word. The word to commit, to merge and
to release is asked for each port's change separately.

## 4. On the owner's word

"Ship it" for a port's prepared change goes back to the worker, or to a new one, as the second
stop of step 7 above. "Merge it" is the manager's to do, for the pull request named
(`gh pr merge <n> --merge`, in the port), and then the comparison on the merged `main` branches.
The issue stays open: it closes when its fix is released in every port it names.
