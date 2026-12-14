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

## Ones that ports not yet written would have

There is no Python, Go or Rust port. Each entry here is what one would answer, as far as it is known
from the language. The writer of the port holds it by a test and corrects the entry. The rule it
needs in `conformance/compare.mjs` is written here, with the port's driver, once the port is. None
has a rule today but the one that says so.

### The joiners, in Python 3.12 and Go 1.26

Both carry Unicode 15.0, where U+200C and U+200D are no `XID_Continue` and no `ID_Continue`. Each
port answers as its host does, as the TypeScript does, and differs from the Java as
[above](#the-joiners-on-a-host-of-unicode-150). The rule `joiners-on-a-host-of-15.0` is of the Java
and any other port, so it holds these two.

### More than 30 marks in a row, in Go

`golang.org/x/text/unicode/norm` puts a text in UAX #15's Stream-Safe form as it normalizes. After
the thirtieth of a run of nonspacing marks it puts U+034F COMBINING GRAPHEME JOINER, in every form.
`a` and 31 of U+0316 is 63 bytes, and is changed. With 30 it is not.

- `IsNormalString` answers false of the text of 31, which the other hosts find in NFC. `violation`
  refuses it as `NOT_NORMALIZED` in the Go, and passes it in every other port.
- A parser reads it in every port, within its default length. Its value in the Go has a U+034F in
  it, which is `XID_Continue`, so the name that it answers is another. The port leaves it there: the
  value is what `norm` makes.
- The run is cut before its marks are put in order, so two spellings of one name may have two
  values. `q` with 20 of U+0316 and then 20 of U+0301, and `q` with the same marks the other way
  about, are one text in NFC in the other ports and two in the Go.

No text of the corpus has such a run, so the comparison does not meet it. It stands until a limit on
marks settles it ([#34](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/34)), which would
refuse such a text in every port.

### The version that judges, in Rust

Rust's standard library answers none of the questions, so the port carries every table it reads, of
the newest version carried here, and is its own host. It judges by 18.0 on every compiler, until a
release of the port moves it. A Java or a Python judges by its runtime's version, so one program may
read a name that another refuses, where the name holds a character of a version between.

Normalization is the crate `unicode-normalization`'s, whose version of Unicode is the crate's own. A
newer one than the port's tables does no harm to a parser: a character that the tables do not assign
is refused. The comparison runs the port with hosts of 18.0, and with no other.

### `Bidi_Class`, in Go and Rust, and `General_Category`, in Rust

Neither language's standard library has `Bidi_Class`, and Rust's has no `General_Category`. Go's
`unicode` answers the second, and `golang.org/x/text`, whose `bidi` has the first, is a dependency
for normalization alone. So the Go answers `Bidi_Class` from a table of its own, and the Rust
answers both, in public. ltr8-internet asks for them.

The JDK and Python's `unicodedata` answer both, and the Java and the Python have no name for either.
A JavaScript host answers `General_Category`, and no `Bidi_Class`. The TypeScript does not answer
it: ltr8-internet's TypeScript carries a table of its own, of the classes that RFC 5893 names.

### Halves of a pair that come together, in Python and Go

Where a form or a skeleton removes the character between the two halves of a surrogate pair, the
halves come to stand beside each other. In a string of UTF-16 they are then a character, which the
second step of the form meets as one. In a `str` they stay two surrogates, and in a Go `string` six
bytes that are no UTF-8. So U+D834, U+200C, U+DD5E in `NFKC_CASEFOLD` is U+1D157, U+1D165 in the
Java and the TypeScript, and two lone surrogates in the Python and the Go.

No text that is well formed is answered otherwise, and a parser refuses the text before its form is
applied. One text of the corpus shows it, in six lines: the fold, and the skeletons of 15.1 and
later. The comparison has no rule for it, and needs one with the driver of either port.

### A text with no UTF-8, in Rust

A `str` holds no lone surrogate and no byte that is no UTF-8, and a `char` is no surrogate. So no
question but a parser's can be asked of either in the Rust. Of the corpus's 19,074 texts 604 hold a
lone surrogate. The comparison has no way for a driver to say that it was not asked, and needs one
with the driver of this port.

### A greatest length of 0, in Go

A `MaxLength` of 0 is one not set in the Go, and makes a parser of the default, 256. The other ports
refuse it, since no identifier has a length of 0. A Go program states its options in a struct, whose
fields are 0 until they are set. ltr8-number's Go has the same. Two rows of
`conformance/lengths.json` show it, and three of the stated cases, which
[`conformance/cases/README.md`](../conformance/cases/README.md), Allowed differences, has the rule
for.

## Capability declarations

A port declares each capability of the stated cases it cannot ask, and its reader skips the cases
that it marks: [`conformance/cases/README.md`](../conformance/cases/README.md) lists them.

| Port | Declares it lacks |
| --- | --- |
| Java | `octets`: its parser reads a `CharSequence` |
| TypeScript | `octets`: its parser reads a `string`; and `joiners` on a host of 15.0 |
| Python, not written | `octets`: its parser reads a `str`; and `joiners` on 3.12 |
| Go, not written | `lone_surrogates`: its text is bytes; and `joiners` on 1.26 |
| Rust, not written | `lone_surrogates`: its text is bytes |

No port has a reader yet. The Java and the TypeScript were asked every case that they are not said
to lack, and answered each as it is stated, on hosts of each version carried.

## The host's rule

A property the host answers is asked of the host, and a refusal the host's data decided says which
Unicode version judged. Where answering as another port does would mean answering against the host,
the host wins, and the difference is listed here. No port settles a difference by checking in a
table of a property its host answers.

What a host answers is the port's to say: the JDK answers the identifier properties,
General_Category, Script and the normalization forms; a JavaScript host answers those and
`Script_Extensions`, `Default_Ignorable_Code_Point` and `White_Space` as well. Of the languages with
no port yet, Python answers the identifier properties, General_Category and the normalization forms,
and Go those and Script. Go's forms are `golang.org/x/text`'s, whose tables are of the version that
the Go building it carries. Rust's standard library answers none, and its port is its own host.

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
