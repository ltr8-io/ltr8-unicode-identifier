# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in
`conformance/compare.mjs`, named in the entry, so that the comparison expects it and nothing else.

## Ones that change answers

### `Script_Extensions` under a forced version

A `Unicode` forced to a version other than the host's answers `scriptExtensions`, and so the
scripts of a text and its restriction level, from that version's table in the Java and from the
host in the TypeScript.

The Java carries `Script_Extensions` for every version, the JDK not offering the property. A
JavaScript host answers it, through the property escapes of a regular expression, and the
TypeScript carries no table of what its host answers: see the host's rule below.

Unicode 16.0 changed the property for characters that already existed, U+0301 among them, which it
gives the scripts it is used with. So a host and a forced version on the two sides of 16.0 may part
on a level as well as on the list of scripts: Hebrew with U+0301 is of a single script by 15.1's
data and not by 16.0's. Within 15.0 and 15.1, and within 16.0, 17.0 and 18.0, no level or admission
of a text compared differs.

The rule `script-extensions-under-a-forced-version` allows the property to differ, and the list of
scripts of a text that holds a character whose `Script_Extensions` the two ports answer differently.
It allows the level of such a text, and what a level admits of it, to differ only where the host and
the forced version are on the two sides of 16.0. Any other text that differed would be reported, as
would the restricted character found in one.

Of the 19,074 texts, those whose list of scripts differs, and in brackets those whose level or
admission does:

| Host | Forced 15.0  | Forced 15.1  | Forced 16.0  | Forced 17.0  | Forced 18.0  | Counted under the rule |
| ---- | ------------ | ------------ | ------------ | ------------ | ------------ | ---------------------- |
| 15.0 | none         | 297 (none)   | 2,611 (587)  | 2,611 (587)  | 2,611 (549)  | 12,999                 |
| 15.1 | 297 (none)   | none         | 2,339 (585)  | 2,339 (585)  | 2,339 (541)  | 12,169                 |
| 16.0 | 3,158 (573)  | 2,893 (573)  | none         | 298 (none)   | 298 (none)   | 10,053                 |
| 17.0 | 3,156 (557)  | 2,893 (555)  | 298 (none)   | none         | none         | 9,755                  |
| 18.0 | 3,156 (557)  | 2,893 (555)  | 298 (none)   | none         | none         | 9,755                  |

The last column is what a run on such hosts prints: a line for each question of a text that differs,
and one for the property itself under each of the four versions that are not the host's.

### The joiners on a host of Unicode 15.0

On a host of Unicode 15.0 U+200C and U+200D are `XID_Continue` and `ID_Continue` in the Java and
neither in the TypeScript.

They are members of the two properties from Unicode 15.1. UAX #31 Revision 37, the one for 15.0,
says that they "are not in XID_Continue". The TypeScript answers as its host does. The Java adds
them on Java 21, so that a joiner is judged alike on every Java.

So on such a host a profile of the Java admits a joiner in a context UTS #39 permits, as a Persian
or a Malayalam name has it. The TypeScript refuses the name as `NOT_IDENTIFIER_CHARACTER` at the
joiner, and an identifier ends before it. Where a joiner is permitted, the skeleton, the level and
the status are alike in the two.

The rule `joiners-on-a-host-of-15.0` allows that refusal, that end, and the two properties and a
profile's places to differ at the two code points alone. It reports a Java that passes a joiner
outside the contexts UTS #39 permits, or refuses one within them. It also requires the difference:
on hosts of 15.0 a run fails where either property, or any of the five profiles compared that are
built on one, does not differ so. A run there counts 2,254 under it: 2,247 lines, of 451 texts, and
seven properties over every code point. It allows nothing of the two profiles built on neither
property, nor anything on hosts of any other version.

A parser of identifiers differs in the same way: the TypeScript's refuses the value at its first
joiner, and the Java's reads it, or refuses it later. The rule allows that of the four profiles
built on one of the two properties whose form keeps a joiner, `NFKC_CASEFOLD` removing it, and
requires it of each. It allows no parser whose four ways in disagree, and no refusal that carries a
value equal to the text. The counts above leave the parsers out.

## The host's rule

A property the host answers is asked of the host, and a refusal the host's data decided says which
Unicode version judged. Where answering as another port does would mean answering against the host,
the host wins, and the difference is listed here. No port settles a difference by checking in a
table of a property its host answers.

What a host answers is the port's to say: the JDK answers the identifier properties,
General_Category, Script and the normalization forms; a JavaScript host answers those and
`Script_Extensions`, `Default_Ignorable_Code_Point` and `White_Space` as well.

## Ones that change no answer

- **A range of a text.** The Java judges `text[from, to)` as well as a whole text, wherever it
  judges one, and as it judges the substring: it reads the range in place, in any `CharSequence`,
  and an index it answers is into the larger text. The TypeScript judges a whole `string`, and reads
  from an index only to find where an identifier ends.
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

### Of a parser of identifiers

[`parser.md`](parser.md) says what it answers, and none of these changes an answer.

- **How a parser is made.** A builder in the Java; a record of options in the TypeScript.
- **A range of a text.** The Java reads `text[from, to)` as it reads the substring, and where
  normalizing changed nothing the index of a refusal is into the larger text. The TypeScript reads a
  whole text.
- **Whether a refusal has a value.** `Optional<String>` in the Java; `undefined` in the TypeScript
  where there is none. They have one for the same texts.
- **Options that make no parser.** `IllegalArgumentException` in the Java, and
  `NullPointerException` for no profile. In the TypeScript `RangeError`, which an incoherent profile
  is too, one built unchecked being possible there; and `TypeError` for a length that is no number,
  since a `NaN` would admit every text.
- **A refusal without an exception.** The Java calls a function the caller gives, and returns what
  it answers, so that nothing is made to hold the refusal; its `constraint` throws unless
  overridden. The TypeScript answers a frozen record. They hold the same rule, index, value and
  constraint for the same texts.
- **A value of the caller's own.** The Java calls a second function to make the value of a text that
  reads, and a reader binds the two once. The TypeScript answers the string, for the caller to make
  what it likes of.
- **How a length is counted.** It is in bytes of UTF-8 in every port, and one answer. Both ports'
  strings are UTF-16, so neither `length()` nor `.length` gives it but for a text of ASCII. A
  difference of unit between two ports is a defect.
