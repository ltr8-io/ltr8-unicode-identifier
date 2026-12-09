# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in
`conformance/compare.mjs`, named in the entry, so that the comparison expects it and nothing else.

## One that changes answers

### `Script_Extensions` under a forced version

A `Unicode` forced to a version other than the host's answers `scriptExtensions`, and so the
scripts of a text, from that version's table in the Java and from the host in the TypeScript.

The Java carries `Script_Extensions` for every version, the JDK not offering the property. A
JavaScript host answers it, through the property escapes of a regular expression, and the
TypeScript carries no table of what its host answers: see the host's rule below.

On a host of Unicode 16.0 this changes the list `scripts(text)` gives for 298 of the 19,039 texts,
under 17.0 and under 18.0, and no restriction level or admission among them. The rule
`script-extensions-under-a-forced-version` allows the list to differ and nothing else: a level
that differed would be reported. A run on such hosts counts 598 under the rule: those 596 lines,
and the property itself over every code point under each of the two versions.

On a host of Unicode 17.0 it changes the list for 298 texts under 16.0 and for none under 18.0. A
run on such hosts counts 300 under the rule: those 298 lines, and the property itself under each
of 16.0 and 18.0.

On a host of Unicode 18.0 it changes the list for 298 texts under 16.0 and for none under 17.0. A
run on such hosts counts 300 under the rule: those 298 lines, and the property itself under each
of 16.0 and 17.0.

## The host's rule

A property the host answers is asked of the host, and a refusal the host's data decided says which
Unicode version judged. Where answering as another port does would mean answering against the host,
the host wins, and the difference is listed here. No port settles a difference by checking in a
table of a property its host answers.

What a host answers is the port's to say: the JDK answers the identifier properties,
General_Category, Script and the normalization forms; a JavaScript host answers those and
`Script_Extensions`, `Default_Ignorable_Code_Point` and `White_Space` as well.

## Ones that change no answer

- **The versions carried.** The Java carries Unicode 15.0 to 18.0, Java 21 carrying 15.0. The
  TypeScript carries 16.0 to 18.0, the oldest Node it runs on carrying 16.0. The comparison forces
  the versions every port carries.
- **A range of a text.** The Java judges `text[from, to)` as well as a whole text, for a level, the
  scripts and an admission. The TypeScript judges a whole text.
- **How a profile is made.** A builder in the Java; a declaration, a plain record, in the
  TypeScript, whose `start` and `continue` are the words a format's schema uses for what the
  profile calls `startBase` and `continueBase`. The TypeScript also builds a profile unchecked
  (`identifierProfileOf`), for a caller that reports the incoherence to an author of its own.
- **Methods and functions.** What is a method of a profile, a form or a level in the Java is a
  function taking it in the TypeScript, which has no class: [`surface.md`](surface.md) gives each.
- **An absent answer.** `Optional.empty` in the Java, `undefined` in the TypeScript; a violation
  with no place has the index `-1` in the Java and no `index` in the TypeScript.
- **A script.** `Character.UnicodeScript` in the Java; its Unicode Character Database long name as
  a string in the TypeScript, which lists the names, a JavaScript host naming none. The comparison
  compares the names without regard to case.
- **A caller's error.** The platform's own exception: `IllegalArgumentException`,
  `NullPointerException` or `IndexOutOfBoundsException` in the Java, `RangeError` in the
  TypeScript.
- **The words of a message.** A violation's `rule`, `index` and `codePoint` are compared; its
  message is each port's, and the TypeScript's says which Unicode version the host carries.
- **What the host is asked about itself.** `hostUnicodeVersion`, `detectUnicodeVersion`,
  `describeHostUnicode` and `hostJudgement` are the TypeScript's alone, as are `scriptOf` and
  `scriptNamed`, which stand where the Java reads the JDK's.
- **Equality and text.** The Java's values have `equals`, `hashCode` and `toString`; the
  TypeScript's are plain records, frozen.
