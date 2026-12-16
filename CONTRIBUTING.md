# Contributing to ltr8-unicode-identifier

Thank you for wanting to help. ltr8-unicode-identifier is one library in several languages, and
its value is that every port answers alike. The way to contribute is to file an issue here, at
[ltr8-io/ltr8-unicode-identifier/issues](https://github.com/ltr8-io/ltr8-unicode-identifier/issues).
This page says what to file, what a report should hold, and what happens to it.

## What to file

- **A wrong answer.** A text and a question on which a port is wrong: it admits a name the
  standard refuses or refuses one the standard admits, gives a skeleton, a level, a script or a
  form that is not the standard's, or says two names collide that do not.
- **A disagreement.** A text and a question on which two ports answer differently, on runtimes of
  one Unicode version. You need not know which port is wrong.
  [`docs/differences.md`](docs/differences.md) lists the differences that are deliberate.
- **Wrong documentation.** A place where a README, a doc comment or a document here says something
  the library does not do.
- **A proposal.** Something the project should do that it does not.

Every report goes here, whichever port it concerns. The ports' own repositories take no issues.

## What a report should hold

For a wrong answer or a disagreement, the issue form asks for each of these:

- **The text**, exactly, as its code points: U+0061 U+200D U+0430. A character that is hard to
  see, or that a web page would alter, is otherwise lost.
- **The question**: the method or function, the profile or the restriction level, and the Unicode
  version forced, where one was.
- **What should happen**, and where UAX #31, UAX #15 or UTS #39 says so for that Unicode version,
  if you can point to it.
- **What each port you tried did**: its answer, or the error it threw.
- **The versions**: of each port, and of the runtime it ran on. Each port answers as its runtime's
  Unicode data does, so two runtimes of different Unicode versions may rightly differ: say which
  Unicode version each carries where you know it.

A smaller case is better than a larger one: the shortest text that still shows it.

## What happens to it

Your report becomes an issue labelled with the ports it affects. Two ports that differ are settled
by reading the standard for the Unicode version asked, and the reading is quoted in the issue. The
fix is made in every port it affects and ships in the next project version, which every port
releases together, or in a patch of one port. Where the report is of a wrong answer or a
disagreement, the comparison of the ports gains the text.

## Pull requests

Pull requests are not accepted from outside the project, in this repository or in any port's, and
one opened will be closed without review.

The reason is that the ports must answer alike. A change is made by the project across every port at
once, from an issue here, and released in every port at the same `MAJOR.MINOR`. A pull request to
one port cannot do that: it changes one language and leaves the others behind. An issue lets the
project make the same change everywhere. GitHub's setting that lets only collaborators open pull
requests enforces this rule.

## Licence

ltr8-unicode-identifier is under the Apache License 2.0; see [LICENSE](LICENSE). The data files
under `ucd/` are Unicode's, under the Unicode License V3; see [NOTICE](NOTICE).
