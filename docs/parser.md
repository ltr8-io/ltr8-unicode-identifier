# A parser of identifiers

A parser is made once from a profile and the lengths it admits, and then reads a text in one call.
It puts the text in the profile's form, judges the length of what that makes and then what it is,
and answers it: the identifier. This is what a port's parser answers. [`surface.md`](surface.md)
gives its names, and [`conformance/cases/`](../conformance/cases/README.md) states its answers, text
by text.

**Every port has one.** The Java's came with
[ltr8-unicode-identifier-java#29](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/29),
and the TypeScript's with
[ltr8-unicode-identifier-typescript#17](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/17).
The Python, the Go and the Rust hold theirs in a first implementation. Each port counts the value
for `minLength` and `maxLength`, refuses a text over the input ceiling of 8,192 code points as the
limit `INPUT_LENGTH`, and refuses more than 30 marks in a row as the limit `MARKS_IN_A_ROW`. Every
port's 1.1.0 holds all of it.

It adds one thing to the questions a port answers already. `violation` judges a text as it stands
and refuses one that is not in the profile's form. A parser normalizes for the caller, who asks it
to by making one. Every other question, `violation`, `identifierEnd`, the forms, a skeleton and the
levels among them, answers as it did and has no limit on a length.

## Making one

| Option      | Admits                                              | Default                 |
| ----------- | --------------------------------------------------- | ----------------------- |
| `profile`   | a coherent profile, whose `normalization` is the form | none: a caller gives a parser one; a format's is the default profile unless it is set |
| `minLength` | a value of at least this many code points, 0 or more | 0, which is every length |
| `maxLength` | a value of at most this many code points, 1 to 2,048 | 256                     |

The options make no parser where the profile is not coherent, where `minLength` is below 0, where
`maxLength` is below 1 or above 2,048, or where `minLength` is above `maxLength`, set or by default:
a `minLength` of 257 takes a `maxLength` too. No value says that there is no limit. That refusal is
of a caller's error, with the platform's own exception, when the parser is made.

A profile is nothing but its sets and its form, so what is wrong with one is what the question of
its incoherence answers. Only a port that builds a profile unchecked can meet one here.

The value is what the profile's form makes of the text, and its length is what both options count
("What a length counts", below). A text has two limits that no option sets or moves: 8,192 code
points, and 30 marks in a row.

A parser is immutable and keeps nothing of what it read.

## Reading a text

A text is judged in this order, and is refused for the first that refuses it:

1. The text's length against the input ceiling of 8,192 code points, before anything else is asked
   of it. A text over it is a limit, and no option moves it.
2. A lone surrogate, at the first of them, whatever the profile and its form would make of it ("A
   lone surrogate", below).
3. More than 30 marks in a row, counted in the text as it is written ("Marks in a row", below). This
   is a limit too, and no option moves it, and no form: it holds under `NONE` and `ASCII_CASEFOLD`
   as under the rest.
4. The text is put in the profile's form, once. Nothing is refused here: every text has each form.
5. The value's length against `minLength`, then against `maxLength`.
6. The value is judged as `violation` judges a text under the profile.

The input ceiling is judged on the text as it is given because the form is what it guards: the cost
of a form turns on the text's length, and the value is not known until the form has been applied. A
lone surrogate stands before the value's length because a text that holds one has no value. The
marks stand after both, and before the form, because they bound what the form's reordering costs: a
port scans a text of at most 8,192 code points for a run, and puts in order only runs of at most 63
non-starters ("Marks in a row", below). A text that the form makes empty is refused for `minLength`
where that is above 0, and for `EMPTY` otherwise.

The value is the answer. Where the text is in the form already the value is the text, and a
port given it as a string answers that string and makes no other.

Each port's 1.1.0 has four ways in, which agree on every text:

- one that answers the value, and raises the refusal;
- one that answers the value, or nothing where the text is refused;
- one that answers whether the text reads;
- one that answers the refusal as a value and raises nothing ("A refusal without an exception",
  below). In the Java's 1.1.0 it is a parser built with `reading(value, refusal)`, whose refusal
  answers in place of the value; it takes a function that makes the value too, and can be bound
  once.

A language that answers an error as a value needs one way in for all four: a `Result` in Rust, and a
value with an `error` in Go.

Every port's `main`, not released, holds a format in place of the parser, which has the first
three and not the fourth: `readIdentifier` in the Java, `read` in the TypeScript, the Python and the
Rust, and `Parse` in the Go, each with its `tryRead…`, `try_read` or `TryParse`, and `isValid`,
`is_valid` or `Valid`. Beside them are a read of the text as given, `readString`, `read_str` or
`ParseString`, and one of a value of the caller's own, `readValue`, `read_value` or `ParseValue`,
each with its try read. Every read of the Java, the TypeScript, the Python and the Go takes a range
of a larger text, and the Rust's a slice; the format writes too ([`surface.md`](surface.md), A
write). A read of the Java, the TypeScript and the Python that refuses throws what the format's read
refusal answers, the caller's or the library's, and one of the Go returns the `error` it makes, so
the caller's refusal is handed the refusal as data, and no read answers it without an exception or
an error. The Rust's read answers the error as the `Err` of a `Result`.

That a text reads does not say the text is an identifier as it stands. `violation` refuses `É` in
two code points under a profile in NFC, and a parser of that profile reads it. A caller who compares
or keeps a name uses the value and never the text.

## The refusals

| Refused for | Kind | Carries | Index |
| ----------- | ---- | ------- | ----- |
| a text over 8,192 code points | limit | `INPUT_LENGTH` | 8,192, in the text |
| more than 30 marks in a row | limit | `MARKS_IN_A_ROW` | the run's first mark, in the text |
| a value shorter than `minLength` | constraint | `MIN_LENGTH` | none |
| a value longer than `maxLength` | constraint | `MAX_LENGTH` | none |
| a lone surrogate that comes first | syntax | `NOT_START_CHARACTER` | 0, in the text |
| a lone surrogate after that | syntax | `NOT_IDENTIFIER_CHARACTER` | its own, in the text |
| an empty value | syntax | `EMPTY` | 0 |
| a first character that does not start one | syntax | `NOT_START_CHARACTER` | `violation`'s |
| a joiner out of context | syntax | `JOINER_OUT_OF_CONTEXT` | `violation`'s |
| a medial after a medial | syntax | `MEDIAL_AFTER_MEDIAL` | `violation`'s |
| a character the profile does not admit | syntax | `NOT_IDENTIFIER_CHARACTER` | `violation`'s |
| a medial at the end | syntax | `MEDIAL_AT_END` | `violation`'s |

The three kinds are three errors, none a kind of another. A syntax error says that the text is no
identifier of the profile. A constraint error says that the parser declines the value's length, and
nothing about what it holds: `1` under a `minLength` of 2 is refused for its length. A limit error
says that the text is more than the library reads, which no option moves: its receiver stores the
value another way or reads it with another reader (`docs/limits.md` of ltr8-io-standards). There
are two. One carries the reason `INPUT_LENGTH`, the index where the text passes the input ceiling,
and the figure 8,192 as data. The other carries `MARKS_IN_A_ROW`, the index of the first mark of the
run, and the figure 30. Neither holds any of the text.

A syntax error carries a rule of the ones a `Violation` names, so that a caller has one list. A
parser gives those six and no other; `INPUT_LENGTH` and `MARKS_IN_A_ROW` are a limit's reasons, and
no `Violation` has them.
`NOT_NORMALIZED` cannot arise, the value of a well-formed text being in the form. The words of a
message are each port's, and one of a length says that it is in code points.

### A lone surrogate

A text that holds a lone surrogate is not well formed, and no parser reads it. It is refused before
the form is applied, as a character that no profile admits: the rule is `NOT_START_CHARACTER` at
index 0, and `NOT_IDENTIFIER_CHARACTER` after that. The index is in the caller's text, and there is
no value, nothing having been normalized.

The form could hide it. `NFKC_CASEFOLD` removes characters, and one that stood between the two
halves of a pair leaves them a pair. U+D835, U+200C, U+DC00 would make U+1D400, 𝐀, whose own form is
`a`, and U+D840, U+200C, U+DC00 would make U+20000, 𠀀, which is its own. Neither is a name that
anybody wrote.

- **It is refused first.** `1`, U+D835 is refused at 1 and not at 0, under every profile and form.
  So it is under a profile that adds a surrogate, which `violation` then admits.
- **It need cost an ordinary text nothing.** A text that the form leaves as it is holds no lone
  surrogate if a profile that adds none admits it, so a port looks for one only in a text that the
  form changes, whose value's length is refused, or the profile refuses. A text with a run of more
  than 30 marks is another: the run is refused after a lone surrogate, so a port looks the whole
  text over for one before it answers the run, a surrogate after the run being refused first. A text
  with no such run is as it was.
- **The value of any other text is in the form**, so a port does not ask. Each port's tests do, of
  random texts.
- **A port whose text is bytes** refuses the first byte that is part of no UTF-8 character, by the
  same two rules, at that byte's index. A lone surrogate has no UTF-8, so the bytes that would be
  one are refused so. Their length is the code points UTF-8 decodes them to, each maximal subpart
  of a sequence that is no UTF-8 one.
- **A port whose strings hold neither has nothing to do.**

`violation`, `isNormalized` and the forms judge a lone surrogate as they did.

### Marks in a row

A text with more than 30 marks in a row is refused, whatever its profile and its form. The 30 is
UAX #15's Stream-Safe Text Format, and the count is of the text as it is written, before any form is
applied ([`answers.md`](answers.md), Marks in a row).

- **It bounds the reordering.** A form puts the marks of a run in order by their combining class,
  and a host's sort of them is quadratic in the run, as the table under Why 8,192 shows. With no run
  past 30, a sort is over at most 63 non-starters in a row (62 under `NFKC_CASEFOLD`), so the
  sort is linear in the text. It does not bound expansion (What the guard bounds, under Why
  8,192). The 63: a counted mark gives at most 2 non-starters (U+0344), and a
  character before the run adds at most 3 (U+1F82), so U+1F82 and 30 of U+0344 reach it.
- **It is judged before the form** so that no form is asked for a run that is too long, and under
  every form, `NONE` and `ASCII_CASEFOLD` among them, so that one text is one answer. A text of any
  form has the same rule: a run that `NFC` would compose or `NFKC_CASEFOLD` would cut short is
  counted as it stands.
- **It follows the input ceiling and a lone surrogate.** The ceiling bounds the scan to 8,192 code
  points, and a text that holds a lone surrogate or octets of no UTF-8 is refused for them first,
  wherever the run stands. Neither ends a run, since neither is reached.
- **It is a limit**, beside the input ceiling, and its refusal holds nothing of the text: the
  reason, the index of the run's first mark and the figure 30. Its index counts as the input
  ceiling's does: in the unit of the port's strings, as every index is, which is octets for a port
  that reads octets. In a range of a larger text it counts from the larger text's start.
- **No question but a parser's asks it.** `violation`, `isNormalized`, the forms and a skeleton
  answer as they did, for a run of any length.

### A refusal without an exception

A caller that words its own diagnostics, as an engine over a larger language does, is answered the
refusal without an exception made or caught. It holds what the error would: the rule and the index,
the constraint and its bound, or the limit, its bound and its index. What refuses a text, and in
what order, is the same.

- **The Java**'s `main` has a format, `IdentifierFormat`, in place of its parser, and no release
  holds it yet. A format is built with a refusal of the caller's for each way it judges,
  `Builder.readRefusal` and `Builder.writeRefusal`, and throws what that answers.
  - `format.readIdentifier(text)` answers the identifier, a `String`; `readString(text)` the text as
    given, where it reads; and `readValue(text, value)` what `IdentifierValue<T>` makes. Its
    `of(text, from, to, value)` is given the sequence and the range the read was given, then the
    identifier in the profile's form. It is called once for a text that reads, never for one
    refused, and may not answer null. A caller judges its own patterns and lists of names there, and
    they are no option of the format. Each read has a range of a larger text, `from, to`.
  - `ReadRefusal` answers in its place where the text is refused, and every method of it is
    required: `syntax(text, from, to, format, rule, index, value, valueIndex)`,
    `length(text, from, to, format, constraint, count, bound)` and
    `limit(text, from, to, format, limit, bound, index)`. Every index is into the caller's text.
    `syntax` is given the value too, where the form changed the text, and `valueIndex`, the index of
    the character refused in it, or -1 where there is no value; `length` is given the count of the
    value's code points. They are for a caller that shows the text, and are no part of what is
    thrown by default. `ReadRefusal.throwing()` is the one that throws.
  - `WriteRefusal` is the same three of a write, `syntax(text, format, rule, index, value,
    valueIndex)`, `length(format, constraint, count, bound)`, which is handed no text, and
    `limit(text, format, limit, bound, index)`. A write, `write(sink, text)`, appends the text as
    given where `readString` reads it, and refuses it, leaving the sink as it was, where the read
    refuses it, for the same reason at the same index.
  - `tryReadIdentifier`, `tryReadString` and `tryReadValue` never call the refusal; `isValid` and
    `isWritable`, which answers as `isValid` does, call nothing of the caller's.
  - `ReadRefusal.detail(rule, index)` words a refusal for a person, as a predicate on the text that
    does not quote it, so a caller can lead with its own subject. The syntax error's message uses
    the same words, and its `detail()` answers them.
- **The TypeScript**'s `main` has a format too, `IdentifierFormat`, in place of its parser, and no
  release holds it yet. `identifierFormat({ profile, minLength, maxLength, readRefusal,
  writeRefusal })` makes one, and `STANDARD_IDENTIFIER_FORMAT` is of the default profile and
  lengths. Its reads, `read`, `readString` and `readValue(text, value)`, and their `tryRead`, take a
  range `from, to` after the text, or after the value function, each index into the whole string.
  `readRefusal` and `writeRefusal` are objects of the Java's three methods, in the Java's order,
  each required, and the library's own are `IDENTIFIER_READ_REFUSAL` and
  `IDENTIFIER_WRITE_REFUSAL`. `syntax` is given `value` and `valueIndex`, each `undefined` where
  the Java gives an empty value and -1. `write(text)` answers the text where `readString` reads it,
  and `isWritable` answers as `isValid` does. Its 1.1.0 has `parser.refusal(text)`, which answers
  `undefined` where the text reads, and otherwise a frozen record of one of three kinds:
  `{ rule, index }` for a text that is no identifier, `{ constraint, bound? }` for a refused length,
  and `IdentifierLimitRefusal`, `{ limit, bound, index }`, for a limit.
- **The Python**'s `main` has a format too, `IdentifierFormat`, in place of its parser, and no
  release holds it yet. `IdentifierFormat` is made of the keywords `profile`, `min_length`,
  `max_length`, `read_refusal` and `write_refusal`, and `IdentifierFormat.STANDARD` is of the
  default profile and lengths. Its reads, `read`, `read_str` and `read_value(text, value)`, and
  their `try_read`, `try_read_str` and `try_read_value`, take a range `pos, endpos` after the text,
  or after the value function, each index into the whole text. `IdentifierValue[T]` is handed the
  text, the range and the identifier, once for a text that reads, and may not answer `None`.
  `read_refusal` and `write_refusal` are objects of the three methods, `syntax`, `length` and
  `limit`, that `IdentifierFormat.ReadRefusal` and `IdentifierFormat.WriteRefusal` name, each
  required, and the library's own are `IdentifierFormat.DEFAULT_READ_REFUSAL` and
  `DEFAULT_WRITE_REFUSAL`. `syntax` is given `value` and `value_index`, each `None` where the Java
  gives an empty value and -1. `write(text)` answers the text where `read_str` reads it, and takes
  no range, and `is_writable` answers as `is_valid` does. Its 1.1.0 has `parser.refusal(text)`, the
  error itself, not raised.
- **The Go**'s `main` has a format too, `Format`, in place of its parser, and no release holds it
  yet. `NewFormat(Options{...})` makes one, of the fields `Profile`, `MinLength`, `MaxLength`,
  `ReadRefusal` and `WriteRefusal`, and `Standard` is of the default profile and lengths. Its reads,
  `Parse`, `ParseString` and `ParseValue(format, text, value)`, and their `TryParse`, each have a
  `Range` of a larger `string` and a `Bytes` of a `[]byte`, with `from, to`, each index a byte of the
  whole text. `ReadRefusal` and `WriteRefusal` are interfaces of the same three methods, `Syntax`,
  `Length` and `Limit`, and a nil one is the library's errors. `Syntax` is given `value` and
  `valueIndex`, `""` and -1 where the Java gives an empty value and -1. The read returns the `error`
  the refusal makes. `Append(dst, text)` appends the text where `ParseString` reads it, and
  `Writable` answers as `Valid` does. Its 1.1.0 answers the error as a value, the `error` of a
  parser's `Parse`.
- **The Rust**'s `main` has a format too, `IdentifierFormat`, in place of its parser, and no release
  holds it yet. `IdentifierFormat::builder()` sets `profile`, `min_length` and `max_length`, and
  `IdentifierFormat::default()` is of the default profile and lengths. Its reads, `read`, `read_str`
  and `read_value(text, value)`, and their `try_read`, take a text or its bytes, and `is_valid`
  answers whether it reads. It takes no refusal of the caller's: a read answers the error as a
  value, the `Err` of a `Result`. `write(sink, text)` appends the text to a `String` or a `Vec<u8>`
  where `read_str` reads it, and `is_writable` answers as `is_valid` does.

None of them holds the value. A caller of the Rust that shows it makes it with the profile's form,
and finds the character refused in it with `violation`, which judges the value as the parser did.

### The index

A syntax error always has an index, into the text the caller passed, whether or not the form changed
it. It is where a character starts, counted in the unit of the port's strings: UTF-16 code units in
the Java and the TypeScript, and as [`surface.md`](surface.md) says in another. In a range of a
larger text, which the Java, the TypeScript's `main`, the Python and the Go's `main` read, it is
into the larger text, as every index they answer of a range is. No refusal holds the value or an
index into it: a refusal holds nothing of the input, and is safe to log.

- **The form left the text as it was.** The index is where the character refused stands.
- **The form changed the text.** The character refused is the value's, and the index is where the
  character written starts whose form holds it: the last place between two characters of the text
  whose prefix's form is a prefix of the value, no longer than the index of the character refused in
  the value. A run that the form composes or reorders as one is refused at its start, and a
  character that the form takes out is passed over to the next.
- **The value is empty.** There is no character refused, and `EMPTY` is refused at 0, or where the
  range starts, the place a character that starts an identifier is wanted. `violation` gives an
  empty text no index.

`a`, U+FDFA, `!` under a profile in NFKC is refused as `NOT_IDENTIFIER_CHARACTER` at 1. The value is
20 units, and the character refused is a space that only the value holds, the fourth of the 18 that
U+FDFA becomes, so the index is U+FDFA's. `e`, U+0301, `!` under NFC is refused at 2, and `a`,
U+00AD, `!` under `NFKC_CASEFOLD` at 2: the soft hyphen is taken out, and passed over.

Whether the form changed the text is whether the value differs from it, unit by unit, and not
whether the form was applied. The index is the same character of the text in every port, whatever
the unit, since it is a place between two characters that the prefixes' forms decide.

**How a port finds it.** The scan of the form of every prefix is the definition, and is quadratic
in the text: over the longest text a parser reads, under `NFKC_CASEFOLD`, it takes most of a second,
and anyone who sends a name can ask for a refusal. A port bisects the places between characters by
the length of each prefix's form, and normalizes O(log n) prefixes, as the Java's `WrittenIndex`
does. Two properties of the forms make the bisection exact:

- a prefix whose form is a prefix of the value ends a segment that the form normalizes apart, so
  the form of every longer prefix begins with it; and
- a prefix's form is never more than 4 units longer than the form of a longer prefix that is a
  prefix of the value: `L` and U+0304 are two characters in NFC, and with U+0323 after them one,
  U+1E38.

The most that a prefix's form is found to shrink is one unit. The Java finds one UTF-16 code unit on
every version a JDK carries. Under Unicode 15.1, every first character of a canonical pair, followed
by any two of the characters that compose with one, shrinks by no more than one code point, one
UTF-16 code unit or one octet of UTF-8: U+014C, U+0323, U+0328 is five octets of NFC before the
U+0328 and four after it. So 4 leaves room in the unit of every port's strings. A port holds both
properties by a test over random texts in every form, and holds the bisection to the scan, as the
Java's `WrittenIndexTest` does.

A limit refusal holds the reason, the index and the figure the text passed, as `bound`: 8,192 for
`INPUT_LENGTH` and 30 for `MARKS_IN_A_ROW` ([`surface.md`](surface.md)). A refusal without an
exception answers a limit as it answers the other two kinds.

A limit error has an index too, and no value. The input ceiling's is the place of the 8,193rd code
point of the text, counted in the unit of the port's strings, which is 8,192 code points in. The
run's is the place of its first mark. No form has been applied.

A lone surrogate is refused before there is a value, at the place it stands in the text.

## What a length counts

**Two lengths are counted, both in code points in every language**, so that every port refuses the
same texts. One is the text's, against the input ceiling of 8,192. The other is the value's, against
`minLength` and `maxLength`. A lone surrogate counts one, and no character is replaced to be
counted. In a range the text's length is the range's, and the half of a pair that the range cuts is
a lone one. A port whose text is bytes counts one for each whole character and one for each maximal
subpart of a sequence that is no UTF-8 (Unicode section 3.9), the one U+FFFD a decoder puts in its
place. Every limit that is the library's own counts code points; no standard states this one in
bytes.

- **The input ceiling is fixed.** It is 8,192 code points of the text as it is given, before it is
  normalized, and no option sets it or moves it. It is not a multiple of `maxLength`: a parser of
  every `maxLength` refuses a text of 8,193 code points alike. A text over it is refused as a limit,
  whatever its value would be: 8,191 soft hyphens and a letter are read under a profile in
  `NFKC_CASEFOLD`, and 8,192 and a letter are not.
- **`minLength` and `maxLength` count the value.** It is what the profile's form makes of the text.
  `e` and U+0301 are two code points, and a profile in NFC makes one of them: a `maxLength` of 1
  admits them, and a `minLength` of 2 does not. A text of 128 soft hyphens has none under
  `NFKC_CASEFOLD`, and a `minLength` of 1 refuses it. An index is in the unit of the port's strings,
  and not in code points.
- **A text that has no value has no length of one.** A lone surrogate, or bytes that are no UTF-8,
  are refused before the form is applied, and are refused so under every `minLength` and
  `maxLength`.

A port counts only where it has to. For the input ceiling, `n` UTF-16 code units are from `n / 2` to
`n` code points, and `n` bytes of UTF-8 from `n / 4` to `n`, so the length in the port's own units
settles most texts with none of them read: a text of at most 8,192 units is under it, and of more
than 16,384 units, or 32,768 bytes, is over it. The value's length is known when the form has been
applied, and a port cannot settle it earlier but where the form keeps every code point's place,
`NONE` and `ASCII_CASEFOLD`, which make a value as long as the text. Under every other form the
value may be longer or shorter than the text, and the text's length says nothing of it. A port asks
two questions of the value, `minLength` first: whether it is shorter than the one, and whether it is
longer than the other.

## What the input ceiling guards

The form's cost grows with the text, and the input ceiling is the longest text that a parser puts in
a form. A value has no limit of its own but `maxLength`, which is at most 2,048. A form makes of a
text at most, in code points:

| Form | Times as long | Of 8,192 |
| ---- | ------------- | -------- |
| `NONE`, `ASCII_CASEFOLD` | 1 | 8,192 |
| `NFC` | 3 | 24,576 |
| `NFD` | 4 | 32,768 |
| `NFKC`, `NFKD`, `NFKC_CASEFOLD` | 18 | 147,456 |

U+FB2C sets the first of them, U+1F82 the second and U+FDFA the last: one code point that becomes
18. In UTF-16 code units a value has at most 18 for each code point of its text.

Those are measured over every code point on hosts of Unicode 15.0, 16.0, 17.0 and 18.0, and over a
million random texts on each. The Unicode Standard's stability policy does not fix them. A value
of more than `maxLength` is refused, and so is held by no caller; the figures above are what a
port holds for a moment while it reads.

## Why 8,192

The input ceiling is 8,192 code points. It is fixed, and follows no `maxLength` that a parser
holds. It leaves a text room to be longer than its value, and holds what a form is asked to do to a
bound that no option moves. The slowest text found of each kind, of each length,
was read by each port's parser, the Java's of 256 and 2,048 code points, and the TypeScript's of 256
and 2,048 bytes, the unit its limits counted when it was measured.

| Text | Java, 256 | Java, 2,048 | TypeScript, 256 bytes | TypeScript, 2,048 bytes |
| ---- | --------- | ----------- | --------------------- | ----------------------- |
| letters of ASCII | 0.009 ms | 0.02 ms | 0.003 ms | 0.03 ms |
| U+FDFA, 18 times as long in NFKC | 0.4 ms | 3.5 ms | 0.3 ms | 2.5 ms |
| one letter, then marks to be put in order | 0.2 ms | 2.4 ms | 0.05 ms | 0.8 ms |
| a joiner between two runs of marks | 0.1 ms | 1.5 ms | 0.03 ms | 0.2 ms |
| halves of pairs with a joiner between, refused | 0.1 ms | 0.4 ms | 0.02 ms | 0.2 ms |

Each is the best of 200 reads, under the slowest of the forms, on Java 25 and Node 24.3.0. The marks
grow faster than the text, the host's sort of them being quadratic. The rows of marks are of runs
that a parser refuses past 30, and show the growth that the limit bounds. None is of a text of 8,192
code points: a port measures its own cost there, with the longest run a parser sorts, 63
non-starters in a row. `violation` and `isNormalized` make the same sort and have no limit, so they
carry that cost on a long untrusted text: 131,073 UTF-16 units of marks that alternate take either
of them 3.2 to 3.8 s on Java 25, and 6.0 to 6.2 s on Node 24.3.0.

### What the guard bounds

The limit on marks in a row bounds one thing: the form's sort of non-starters, to 63 in a row, or 62
under `NFKC_CASEFOLD`. It does not bound expansion. A form still makes a text up to 18 times as long
(What the input ceiling guards), and the dearest texts a parser still reads come of that, under the
compatibility forms. 8,192 of U+FDFA under `NFKC` or `NFKC_CASEFOLD`, with a `maxLength` of 2,048,
takes about:

| Port | Time |
| ---- | ---- |
| Rust | 1.4 ms under `NFKC`, 1.7 ms under `NFKC_CASEFOLD` |
| Go | 3 ms |
| Python | 6.5 ms |
| Java | 11 ms |
| TypeScript | 31 ms, under `NFKC_CASEFOLD` |

Each port's README states its own figures. The Go also finds a family of Greek letters with an iota
subscript dear, as `a` and 8,191 of U+1FAF under `NFKC_CASEFOLD`. A port times U+FDFA and that
family as well as the text of the marks, and says so in its README.

## What a parser does not do

- **Restriction levels and confusables.** They are asked of a `Unicode` and of a set of names. A
  caller asks them of the value.
- **A pattern, or a list of names.** They are the caller's, over the value. `minLength` and
  `maxLength` are the parser's, and count the value.
- **Find where an identifier ends in a text.** `identifierEnd` does, and a tokenizer reads the range
  it finds.
