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

Of the 19,080 texts, those whose list of scripts differs, and in brackets those whose level or
admission does:

| Host | Forced 15.0  | Forced 15.1  | Forced 16.0  | Forced 17.0  | Forced 18.0  | Counted under the rule |
| ---- | ------------ | ------------ | ------------ | ------------ | ------------ | ---------------------- |
| 15.0 | none         | 297 (none)   | 2,611 (587)  | 2,611 (587)  | 2,611 (549)  | 12,999                 |
| 15.1 | 297 (none)   | none         | 2,339 (585)  | 2,339 (585)  | 2,339 (541)  | 12,169                 |
| 16.0 | 3,158 (573)  | 2,893 (573)  | none         | 298 (none)   | 298 (none)   | 10,053                 |
| 17.0 | 3,156 (557)  | 2,893 (555)  | 298 (none)   | none         | none         | 9,755                  |
| 18.0 | 3,156 (557)  | 2,893 (555)  | 298 (none)   | none         | none         | 9,755                  |

The last column is what a run of the Java and the TypeScript on such hosts prints: a line for each
question of a text that differs, and one for the property itself under each of the four versions
that are not the host's. With the Rust as well, a run on hosts of 18.0 prints 19,351: 9,755 between
the Java and the TypeScript, none between the Java and the Rust, and 9,596 between the TypeScript
and the Rust. The other 159 lines of the 9,755 are of texts that hold a lone surrogate, which the
Rust does not ask, and are counted under
[A text with no UTF-8, in Rust](#a-text-with-no-utf-8-in-rust).

### The joiners on a host of Unicode 15.0

On a host of Unicode 15.0 U+200C and U+200D are `XID_Continue` and `ID_Continue` in the Java and
neither in the TypeScript, the Go or the Python.

They are members of the two properties from Unicode 15.1. UAX #31 Revision 37, the one for 15.0,
says that they "are not in XID_Continue". The TypeScript, the Go and the Python answer as their
hosts do (a Python of 3.12 carries 15.0). The Java adds them on Java 21, so that a joiner is judged
alike on every Java.

So on such a host a profile of the Java admits a joiner in a context UTS #39 permits, as a Persian
or a Malayalam name has it. The TypeScript, the Go and the Python refuse the name as
`NOT_IDENTIFIER_CHARACTER` at the joiner, and an identifier ends before it. Where a joiner is
permitted, the skeleton, the level and the status are alike in the two.

The rule `joiners-on-a-host-of-15.0` allows that refusal, that end, and the two properties and a
profile's places to differ at the two code points alone. It reports a Java that passes a joiner
outside the contexts UTS #39 permits, or refuses one within them. It holds the Go and the Python as
it holds the TypeScript. It also requires the difference: on hosts of 15.0 a run fails where either
property, or any of the five profiles compared that are built on one, does not differ so. A run
there counts 2,284 under it for each pair: 2,277 lines, of 457 texts, and seven properties over
every code point. It allows nothing of the two profiles built on neither property, nor anything on
hosts of any other version.

A parser of identifiers differs in the same way: the TypeScript's refuses the value at its first
joiner, and the Java's reads it, or refuses it later. The rule allows that of the four profiles
built on one of the two properties whose form keeps a joiner, `NFKC_CASEFOLD` removing it, and
requires it of each. It allows no parser whose four ways in disagree, and no refusal that carries a
value equal to the text. The counts above leave the parsers out.

### A text with no UTF-8, in Rust

A `str` holds no lone surrogate and no byte that is no UTF-8, and a `char` is no surrogate. So no
question but a parser's can be asked of either in the Rust. Of the corpus's 19,080 texts 604 hold a
lone surrogate. Its driver gives a parser the three bytes that UTF-8 would give the surrogate, and
the parser is compared as any other. For every other question of such a text, of a pair of texts or
a list of names of which one holds one, and of every property at U+D800 to U+DFFF, the driver writes
`unasked` in place of the answer ([`conformance/README.md`](../conformance/README.md), Units).

A parser's joiners are judged on the value it read, or on the text where it refused one with no
value. That text is no `str`, so the driver judges them on the text with U+FFFD in place of each
lone surrogate. U+FFFD is, as a surrogate is, of no class that a joiner's context reads, so the
answers are alike: 182 lines of the parser's, of 26 texts, are judged so.

The rule `unasked-of-a-lone-surrogate` is of the Rust and another port alone. It allows a line of
the Rust's that is `unasked` only where a text it is asked of holds a lone surrogate. It allows a
property's runs to differ only so: the Rust's are the other port's, cut at U+D800 and U+DFFF, with
one run of `unasked` from U+D800 to U+DFFF between. Any other `unasked`, and any `unasked` of
another port, is reported, and so is any other difference of such a text. On hosts of 18.0 a run
counts 41,708 under it between the Java and the Rust: 41,666 lines, of 1,853 texts, and 42
properties over every code point. Between the TypeScript and the Rust it counts 41,704, four
properties of `Script_Extensions` falling under the rule above.

### Halves of a pair that come together, in Go and Python

Where a form or a skeleton removes the character between the two halves of a surrogate pair, the
halves come to stand beside each other. In a string of UTF-16 they are then a character, which the
second step of the form meets as one. In a Go `string` they are six bytes that are no UTF-8, and in
a Python `str` two lone surrogates, which nothing meets as a character, since a `str` is a sequence
of code points and pairs no halves. So U+D834, U+200C, U+DD5E in `NFKC_CASEFOLD` is U+1D157, U+1D165
in the Java and the TypeScript, and two lone surrogates in the Go and the Python.

No text that is well formed is answered otherwise, and a parser refuses the text before its form is
applied. One text of the corpus shows it, text 19062, in six lines of `texts`: the fold of `forms`
and of `direct`, and the skeletons of 15.1 and later, `v1` to `v4`.

The rule `halves-of-a-pair-that-come-together` is of a port that keeps the halves apart, the Go or
the Python, against a port that does not, the Java or the TypeScript. It allows a line only of a
text of a lone high surrogate, characters that are default ignorable, and a lone low one, and only
the place of the line that the fold or the skeleton answers. It requires that place to be the text
with its ignorables taken out, in the one that keeps the halves apart, and to be the pair the halves
have become, in the form NFKC for the fold and NFD for a skeleton, in the other. The rest of the
line is the other port's. It requires the six lines to differ so. The Go against the Python is no
pair of it: both keep the halves apart, so they answer alike, and any difference between them is
reported. A run counts 12 under it for each of the two, six lines against each of the Java and the
TypeScript, on every host: 24 where both are in the run. The Go port holds the answer by a test of
its own, `TestHalvesOfAPairThatComeTogetherStayApart`, and the Python by
`test_a_text_with_halves_that_come_together_is_answered_with_the_halves_apart`.

### A lone surrogate counted in UTF-8, in Go and Rust

Every port counts code points. No Go or Rust string holds a lone surrogate, so their drivers give
one as the three bytes UTF-8 would give it, which are three maximal subparts and count three where
the others count one: the ports count in one unit, and the texts differ. Of the eight rows of
`conformance/lengths.json` that hold lone surrogates after `a`, written at limits in bytes, four
have two answers (146, 147, 150 and 151): a length refused in one and the surrogate refused in the
other.

The rule `lone-surrogates-counted-in-utf-8-in-go-and-rust` is of the Go or the Rust against a port
that is neither. It allows the line of those four rows only where the Go or the Rust writes the
refusal of the length or the surrogate that three subparts give, and the other port the one that
one gives, as each row's answers are stated in the rule. It requires the four to differ so. The Go
against the Rust is no pair of it, since both count three. A run counts 4 under it for each of the
Go and the Rust against each other port that has a parser.

### A greatest length of 0, in Go

A `MaxLength` of 0 is one not set in the Go, and makes a parser of the default, 256. The other ports
refuse it, since no identifier has a length of 0. A Go program states its options in a struct, whose
fields are 0 until they are set. ltr8-number's Go has the same. Two rows of
`conformance/lengths.json`, 41 and 51, and three of the stated cases show it, which
[`conformance/cases/README.md`](../conformance/cases/README.md), Allowed differences, has the rule
for: the Go's reader runs each as a parser of the default, which reads 256 code points and refuses
257.

The rule `greatest-length-of-0-in-go` is of the Go and another port alone. It allows the line of
those two rows only where the other port writes `no parser` and the Go writes the answer of the
default parser to the text, "a", which a parser of the plain profile reads. It requires both rows to
differ so. A run counts 4 under it with the Go, the Java and the TypeScript, two rows against each
of the Java and the TypeScript, and 6 with the Python as well, since the Go and the Python also
differ on rows 41 and 51. A Rust port that reads a `usize` has the same rows as the Java does, and
no difference.

## Capability declarations

A port declares each capability of the stated cases it cannot ask, and its reader skips the cases
that it marks: [`conformance/cases/README.md`](../conformance/cases/README.md) lists them.

| Port | Declares it lacks |
| --- | --- |
| Java | `octets`: its parser reads a `CharSequence` |
| TypeScript | `octets`: its parser reads a `string`; and `joiners` on a host of 15.0 |
| Python | `octets`: its parser reads a `str`; and `joiners` on 3.12 |
| Go | `lone_surrogates`: its text is bytes; and `joiners` on 1.26. It runs `octets`, and the 3 cases of a greatest length of 0 as a parser of the default; the 6 of a length below 0 run as refusals of the options |
| Rust | `lone_surrogates`: no `str` holds one. It runs `octets`, since its parser reads bytes, and `joiners`; and the 6 cases of a length below 0 run as refusals of the options, since a `usize` holds none |

The Java, the TypeScript, the Go, the Rust and the Python have a reader, which their CI runs on
every host it has: `HubVectorsTest`, `test/hub/identifier.test.ts`, `TestHub`, `tests/hub/main.rs`
and `tests/test_conformance_suite.py`. Each answers every case it is asked as it is stated.

## The host's rule

A property the host answers is asked of the host, and a refusal the host's data decided says which
Unicode version judged. Where answering as another port does would mean answering against the host,
the host wins, and the difference is listed here. No port settles a difference by checking in a
table of a property its host answers, but for the Go's `Script`, which is the one place a port asks
its own table of what its host answers.

What a host answers is the port's to say: the JDK answers the identifier properties,
General_Category, Script and the normalization forms; a JavaScript host answers those and
`Script_Extensions`, `Default_Ignorable_Code_Point` and `White_Space` as well. The Python answers
the identifier properties, General_Category, Bidi_Class and the normalization forms from
`unicodedata`, of the version of the Python that runs it.
The Go answers `ID_Start`, `ID_Continue`, `Default_Ignorable_Code_Point`, `White_Space`,
`Pattern_White_Space` and General_Category from its `unicode` tables, and its forms are
`golang.org/x/text`'s, whose tables are of the version that the Go building it carries. It answers
`Script` from a table of 18.0 that the characters the Go assigns narrow, though `unicode.Scripts`
has scripts: they are of the Go's version, and would give a character of a later version no script
on a Go older than that, where the other ports give the script of 18.0. Rust's standard library
answers none, and its port is its own host.

## Ones that change no answer

- **A range of a text.** The Java judges `text[from, to)` as well as a whole text, wherever it
  judges one, and as it judges the substring: it reads the range in place, in any `CharSequence`,
  and an index it answers is into the larger text. The TypeScript judges a whole `string`, and reads
  from an index only to find where an identifier ends. The Rust judges a slice of a `str`, and an
  index it answers is into the slice.
- **`pos` and `endpos`, in Python.** A parser's four ways in take them after the text, and read the
  part of a larger text as `re.Pattern.match` reads its own: a `pos` below 0 is 0, a `pos` or an
  `endpos` past the end is the end, and an `endpos` below `pos` is the empty text, which `EMPTY`
  refuses. The length asked is the part's, and an index of a refusal that holds no value is into
  the whole text, as the Java's is.
- **How a profile is made.** A builder in the Java and in the Rust; a declaration, a plain record,
  in the TypeScript, whose `start` and `continue` are the words a format's schema uses for what the
  profile calls `startBase` and `continueBase`. The TypeScript also builds a profile unchecked
  (`identifierProfileOf`), for a caller that reports the incoherence to an author of its own.
- **Methods and functions.** What is a method of a profile, a form or a level in the Java is a
  function taking it in the TypeScript, which has no class: [`surface.md`](surface.md) gives each.
- **An absent answer.** `Optional.empty` in the Java, `undefined` in the TypeScript, `None` in the
  Rust; a violation with no place has the index `-1` in the Java, no `index` in the TypeScript and
  an `index` of `None` in the Rust.
- **A script.** `Character.UnicodeScript` in the Java; its Unicode Character Database long name as a
  string in the TypeScript, which lists the names, a JavaScript host naming none; `Script` in the
  Rust, whose `name()` is the long name. The comparison compares the names without regard to case.
- **`Bidi_Class`, in the Go.** Go's standard library has none, and `golang.org/x/text/unicode/bidi`
  is not the family's one dependency, which is for normalization alone. So the Go answers it from a
  table of 18.0 and the nine older answers of characters that moved, narrowed by the characters
  the Go assigns, as `BidiClassOf`. ltr8-internet asks for it. The Java and the TypeScript have no
  name for it, and the comparison asks it of neither, but it is held against the file by the port.
- **A refusal holds no text, in Python.** An `IdentifierSyntaxError` is a rule, an index and
  `in_value`, which says that the index is into the text in the profile's form, which the caller
  makes with `normalize`. The text is no attribute of it, and no `str`, `repr`, `args` or pickle
  holds a character. A `Violation` holds the one character it is of, as every port's does, and its
  `repr` leaves it out. The other ports' refusals have a `value`, which departs from the rule that a
  refusal holds nothing of the input, and the move onto ltr8-unicode-units removes it. The family
  rule holds the Python until then, and the driver makes the form of the text again where the
  index is into it, as the Go's does.
- **`Bidi_Class` and `General_Category`, in Python.** `unicodedata` answers both, so the Python has
  no name for either, and asks its host, as the Go cannot ([above](#ones-that-change-no-answer)).
- **A refusal holds no text, in the Go.** A `*SyntaxError` is a rule, an index and `InForm`, which
  says that the index is into the text in the profile's form. The text is no field of it, and no
  `%v`, `%+v`, `%#v` or `json.Marshal` of it holds a character. The other ports' refusals have a
  `value`, as [a parser's](#of-a-parser-of-identifiers) says, which departs from the rule that a
  refusal holds nothing of the input, and the move onto ltr8-unicode-units removes it. The family
  rule holds the Go until then, and the driver makes the form of the text again where the index is
  into it.
- **A `Unicode` is the caller's own, in the Go.** `Of`, `Latest` and `Runtime` each give a pointer
  to a copy, and two are equal as values and not as pointers. The zero `Unicode` is of 15.0, the
  zero `ConfusableScope` of the host's, and a null of `encoding/json/v2` sets a field to the zero.
- **`Bidi_Class` and `General_Category`, in the Rust.** Rust's standard library answers neither, so
  the Rust answers both, in public, as `bidi_class` and `general_category`, from its own tables.
  ltr8-internet asks for them. The Java and the TypeScript have no name for either, and the
  comparison asks neither.
- **A caller's error.** The platform's own exception: `IllegalArgumentException`,
  `NullPointerException` or `IndexOutOfBoundsException` in the Java, `RangeError` in the TypeScript.
  The Rust panics, where an index is no character's start, and the Go panics at an index outside the
  text, as indexing a string does.
- **The words of a message.** A violation's `rule`, `index` and `codePoint` are compared; its
  message is each port's, and the TypeScript's says which Unicode version the host carries. In the
  Rust no `Display` and no `Debug` of a refusal shows a character of the text: the `value` and the
  `code_point` are fields a caller reads.
- **What the host is asked about itself.** `hostUnicodeVersion`, `detectUnicodeVersion`,
  `describeHostUnicode` and `hostJudgement` are the TypeScript's alone, as are `scriptOf` and
  `scriptNamed`, which stand where the Java reads the JDK's.
- **Equality and text.** The Java's values have `equals`, `hashCode` and `toString`; the
  TypeScript's are plain records, frozen. Every type of the Rust's is `Clone`, `Eq` and `Hash`, but
  for the two builders, which are not `Hash`, and a `ConfusableScope`, which is neither `Eq` nor
  `Hash`; and every one has `Debug`.
- **The version that judges, in the Rust.** Rust's standard library answers none of the questions,
  so the port carries every table it reads, of 18.0, the newest version carried here, and is its own
  host. It judges by 18.0 on every compiler, until a release of the port moves it. A Java or a
  Python judges by its runtime's version, so one program may read a name that another refuses, where
  the name holds a character of a version between. Normalization is the crate
  `unicode-normalization`'s, 0.1.26 or later, whose version of Unicode is the crate's own: 0.1.26 is
  of 18.0. A newer one does no harm to a parser, since a character that the tables do not assign is
  refused. The comparison runs the port with hosts of 18.0, and with no other.

### Of a parser of identifiers

[`parser.md`](parser.md) says what it answers, and none of these changes an answer.

- **How a parser is made.** A builder in the Java and in the Rust; a record of options in the
  TypeScript; a struct of options, `ParserOptions`, in the Go, whose fields are 0 until set.
- **A range of a text.** The Java reads `text[from, to)` as it reads the substring, and where
  normalizing changed nothing the index of a refusal is into the larger text. The TypeScript reads a
  whole text. The Rust reads a slice, of a text or of its bytes.
- **Whether a refusal has a value.** The rule of every ltr8 library is that a refusal holds nothing
  of the input, and that its index counts in the caller's own text (the contract's Judging a case).
  A refusal's `value`, and an index into the normalized text, depart from it. The move of this
  library onto ltr8-unicode-units removes both. Until then: `Optional<String>` in the Java;
  `undefined` in the TypeScript where there is none; an `Option<String>` in the Rust. They have one
  for the same texts. The Go has none: its refusal says with `InForm` that the index is into the
  form of the text, which the caller makes, as the driver does. Nor has the Python: its refusal says
  it with `in_value`.
- **Options that make no parser.** `IllegalArgumentException` in the Java, and
  `NullPointerException` for no profile. In the TypeScript `RangeError`, which an incoherent profile
  is too, one built unchecked being possible there; and `TypeError` for a length that is no number,
  since a `NaN` would admit every text. A `ParserBuildError` in the Rust, whose lengths are each a
  `usize` and hold no negative. An `*OptionError` in the Go, which has no option for a profile that
  is none, a `Profile{}` being the plain one.
- **A refusal without an exception.** The Java calls a function the caller gives, and returns what
  it answers, so that nothing is made to hold the refusal; its `constraint` throws unless
  overridden. The TypeScript answers a frozen record, and the Rust the `Err` of `parse`; the Go the
  `error` of `Parse`, and the Python the error itself, not raised. They hold the same rule, index
  and constraint for the same texts, and the value but for the Go and the Python.
- **A value of the caller's own.** The Java calls a second function to make the value of a text that
  reads, and a reader binds the two once. The TypeScript answers the string, and the Rust a
  `Cow<str>`, for the caller to make what it likes of.
- **How a length is counted.** It is in code points in every port, and one answer: the input ceiling
  counts the text and `minLength` and `maxLength` the value, a lone surrogate counts one, and bytes
  that are no UTF-8 one for each maximal subpart (Unicode section 3.9). The Java's and the
  TypeScript's strings are UTF-16, and the Go's and the Rust's UTF-8, so no port's own length gives
  it but for a text of ASCII. A difference of unit between two ports is a defect; the one that
  remains is in A lone surrogate counted in UTF-8, in Go and Rust.
