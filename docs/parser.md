# A parser of identifiers

A parser is made once from a profile and the lengths it admits, and then reads a text in one call.
It puts the text in the profile's form, judges what that makes, and answers it: the identifier. This
is what a port's parser answers. [`surface.md`](surface.md) gives its names, and
[`conformance/cases/`](../conformance/cases/README.md) states its answers, text by text.

**The Java, the TypeScript and the Rust have one.** The Java's came with
[ltr8-unicode-identifier-java#29](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/29),
and the TypeScript's with
[ltr8-unicode-identifier-typescript#17](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/17).
No release holds either yet. What is said here was written before them, and both are written to it.
The Rust has one in its first implementation, written to it as well, and not released.

It adds one thing to the questions a port answers already. `violation` judges a text as it stands
and refuses one that is not in the profile's form. A parser normalizes for the caller, who asks it
to by making one. Every other question, `violation`, `identifierEnd`, the forms, a skeleton and the
levels among them, answers as it did and has no limit on a length.

## Making one

| Option      | Admits                                              | Default                 |
| ----------- | --------------------------------------------------- | ----------------------- |
| `profile`   | a coherent profile, whose `normalization` is the form | none: a caller gives it |
| `minLength` | a text of at least this many code points, 0 or more | 0, which is every length |
| `maxLength` | a text of at most this many code points, 1 to 2,048 | 256                     |

The options make no parser where the profile is not coherent, where `minLength` is below 0, where
`maxLength` is below 1 or above 2,048, or where `minLength` is above `maxLength`, set or by default:
a `minLength` of 257 takes a `maxLength` too. No value says that there is no limit. That refusal is
of a caller's error, with the platform's own exception, when the parser is made.

A profile is nothing but its sets and its form, so what is wrong with one is what the question of
its incoherence answers. Only a port that builds a profile unchecked can meet one here.

A parser is immutable and keeps nothing of what it read.

## Reading a text

A text is judged in this order, and is refused for the first that refuses it:

1. Its length against `minLength`, then against `maxLength`, before anything else is asked of it.
2. A lone surrogate, at the first of them, whatever the profile and its form would make of it ("A
   lone surrogate", below).
3. The text is put in the profile's form, once. Nothing is refused here: every text has each form.
4. The value that makes is judged as `violation` judges a text under the profile.

The value is the answer. Where the text is in the form already the value is the text, and a
port given it as a string answers that string and makes no other.

There are four ways in, which agree on every text:

- one that answers the value, and raises the refusal;
- one that answers the value, or nothing where the text is refused;
- one that answers whether the text reads;
- one that answers the refusal as a value and raises nothing ("A refusal without an exception",
  below). In the Java it takes a function that makes the value too, and can be bound once.

A language that answers an error as a value needs one way in for all four: a `Result` in Rust, and a
value with an `error` in Go.

That a text reads does not say the text is an identifier as it stands. `violation` refuses `É` in
two code points under a profile in NFC, and a parser of that profile reads it. A caller who compares
or keeps a name uses the value and never the text.

## The refusals

| Refused for | Kind | Carries | Index |
| ----------- | ---- | ------- | ----- |
| a length below `minLength` | constraint | `MIN_LENGTH` | none |
| a length above `maxLength` | constraint | `MAX_LENGTH` | none |
| a lone surrogate that comes first | syntax | `NOT_START_CHARACTER` | 0, in the text |
| a lone surrogate after that | syntax | `NOT_IDENTIFIER_CHARACTER` | its own, in the text |
| an empty value | syntax | `EMPTY` | 0 |
| a first character that does not start one | syntax | `NOT_START_CHARACTER` | `violation`'s |
| a joiner out of context | syntax | `JOINER_OUT_OF_CONTEXT` | `violation`'s |
| a medial after a medial | syntax | `MEDIAL_AFTER_MEDIAL` | `violation`'s |
| a character the profile does not admit | syntax | `NOT_IDENTIFIER_CHARACTER` | `violation`'s |
| a medial at the end | syntax | `MEDIAL_AT_END` | `violation`'s |

The two kinds are two errors, neither a kind of the other. A syntax error says that the text is no
identifier of the profile. A constraint error says that the parser declines its length, and nothing
about what it holds: `1` under a `minLength` of 2 is refused for its length.

A syntax error carries a rule of the ones a `Violation` names, so that a caller has one list. A
parser gives those six and no other. `NOT_NORMALIZED` cannot arise, the value of a well-formed text
being in the form. The words of a message are each port's, and one of a length says that it is in
code points.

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
  form changes or the profile refuses.
- **The value of any other text is in the form**, so a port does not ask. Each port's tests do, of
  random texts.
- **A port whose text is bytes** refuses the first byte that is part of no UTF-8 character, by the
  same two rules, at that byte's index. A lone surrogate has no UTF-8, so the bytes that would be
  one are refused so. Their length is the code points UTF-8 decodes them to, each maximal subpart
  of a sequence that is no UTF-8 one.
- **A port whose strings hold neither has nothing to do.**

`violation`, `isNormalized` and the forms judge a lone surrogate as they did.

### A refusal without an exception

A caller that words its own diagnostics, as an engine over a larger language does, is answered the
refusal without an exception made or caught. It holds what the error would: the rule, the index and
the value where there is one, or the constraint. What refuses a text, and in what order, is the
same.

- **The Java** takes two functions of the caller's, as the family's other Java parsers do:
  `parse(text, value, refusal)`, of a whole text or of a range. `parser.reader(value, refusal)`
  binds the two once, for a caller that reads many texts with them, and answers an
  `IdentifierReader<T>` whose `read(text)` is that parse.
  - `IdentifierValue<T>` makes the read's answer. Its `of(text, from, to, value)` is given the
    sequence and the range the read was given, then the identifier in the profile's form. It is
    called once for a text that reads, and never for one refused. A caller judges its own patterns
    and lists of names there, and they are no option of the parser.
  - `IdentifierRefusal<T>` answers in its place where the text is refused. Its
    `syntax(text, from, to, rule, index, value)` is given the sequence and the range, then the
    refusal, its `value` an `Optional<String>`. Its `constraint(text, from, to, constraint)` throws
    the constraint error unless it is overridden, so a caller that must not be thrown at overrides
    it. `IdentifierRefusal.throwing()` is the one that throws as `parse` does.
  - Whatever either returns or throws is the read's: a null is an answer, and an exception is the
    caller's own.
  - `IdentifierRefusal.detail(text, from, to, rule, index, value)` words a refusal for a person, as
    a predicate on the text that does not quote it, so a caller can lead with its own subject. The
    syntax error's message uses the same words, and its `detail()` answers them.
- **The TypeScript** has `parser.refusal(text)`, which answers `undefined` where the text reads, and
  otherwise a frozen record: `{ rule, index }`, `{ rule, index, value }` or `{ constraint }`.
  `'rule' in refusal` tells a text that is no identifier from one of a refused length. A `value` is
  there only where the error has one.

### The index, and the value

A syntax error always has an index. It is where the character refused starts, counted in the unit of
the port's strings: UTF-16 code units in the Java and the TypeScript, and as
[`surface.md`](surface.md) says in another. `violation` gives an empty text none; a parser gives it
0, or where the range starts, the place a character that starts an identifier is wanted.

Normalizing can move a character, so the error also carries the value, and carries it only where it
is not the text:

- **No value.** The index is into the text the caller passed. In a range of a larger text, which the
  Java reads, it is into the larger text, as every index the Java answers of a range is.
- **A value.** The value is what the profile's form made of the text, or of the range, and the index
  is into the value, from 0.

So a caller who shows a refusal has one rule: the character is at the index of the value, where
there is a value, and of the text otherwise. `a`, U+FDFA, `!` under a profile in NFKC is refused as
`NOT_IDENTIFIER_CHARACTER`. The text is three units and the value is 20, the character refused is a
space that only the value holds, and its index is 4.

A port does not answer an index into the text for a value it changed. One character of the value may
come of several of the text, and one of the text be spread over several, so there is often no such
place, and no host says where there is one.

A value is there when it differs from the text, unit by unit, and not whenever the form was applied.
A lone surrogate is refused before there is a value, and its index is always into the text.

## What a length counts

**A length is the text's in code points, in every language**, so that every port refuses the same
texts. A lone surrogate counts one, and no character is replaced to be counted. In a range the
length is the range's, and the half of a pair that the range cuts is a lone one. A port whose text
is bytes counts one for each whole character and one for each maximal subpart of a sequence that is
no UTF-8 (Unicode section 3.9), the one U+FFFD a decoder puts in its place. Every limit that is the
library's own counts code points; no standard states this one in bytes.

It is of the text as it is given, before it is normalized. `e` and U+0301 are two code points,
though a profile in NFC makes one of them. An index is in the unit of the port's strings, and not
in code points.

A port counts only where it has to. `n` UTF-16 code units are from `n / 2` to `n` code points, and
`n` bytes of UTF-8 from `n / 4` to `n`, so the length in the port's own units settles most texts
with none of them read. A port asks two questions, `minLength` first: whether the text is shorter
than the one, and whether it is longer than the other. Each reads only where the units leave it
open, and stops as soon as what is left can change nothing either way: a limit of `n` code points
reads at most `2n` UTF-16 units or `4n` bytes.

## How long a value can be

A value may be longer or shorter than its text. A profile in `NFKC_CASEFOLD` makes nothing of 128
soft hyphens, which is `EMPTY`. The value has no limit of its own, and a bound that follows from the
text's. A form makes of a text at most, in code points:

| Form | Times as long | Of 256 | Of 2,048 |
| ---- | ------------- | ------ | -------- |
| `NONE`, `ASCII_CASEFOLD` | 1 | 256 | 2,048 |
| `NFC` | 3 | 768 | 6,144 |
| `NFD` | 4 | 1,024 | 8,192 |
| `NFKC`, `NFKD`, `NFKC_CASEFOLD` | 18 | 4,608 | 36,864 |

U+FB2C sets the first of them, U+1F82 the second and U+FDFA the last: one code point that becomes
18. In UTF-16 code units a value has at most 18 for each code point of its text, 4,608 of 256 and
36,864 of 2,048.

Those are measured over every code point on hosts of Unicode 15.0, 16.0, 17.0 and 18.0, and over a
million random texts on each. The Unicode Standard's stability policy does not fix them, so a caller
who must bound what it stores checks the value's length. A value longer than `maxLength` is refused
by the same parser if it is read again.

## Why 2,048

An upper bound is one a port keeps with no code written for it. The slowest text found of each kind,
of each length, was read by each port's parser: the Java's of 256 and 2,048 code points, and the
TypeScript's of 256 and 2,048 bytes, the unit its limits counted when it was measured.

| Text | Java, 256 | Java, 2,048 | TypeScript, 256 bytes | TypeScript, 2,048 bytes |
| ---- | --------- | ----------- | --------------------- | ----------------------- |
| letters of ASCII | 0.009 ms | 0.02 ms | 0.003 ms | 0.03 ms |
| U+FDFA, 18 times as long in NFKC | 0.4 ms | 3.5 ms | 0.3 ms | 2.5 ms |
| one letter, then marks to be put in order | 0.2 ms | 2.4 ms | 0.05 ms | 0.8 ms |
| a joiner between two runs of marks | 0.1 ms | 1.5 ms | 0.03 ms | 0.2 ms |
| halves of pairs with a joiner between, refused | 0.1 ms | 0.4 ms | 0.02 ms | 0.2 ms |

Each is the best of 200 reads, under the slowest of the forms, on Java 25 and Node 24.3.0. The two
checks of a length read a text of 2,048 code points in at most 0.002 ms in the Java, and of 2,048
bytes in 0.005 ms in the TypeScript. The marks grow faster than the text, the host's sort of them
being quadratic, and are still within the cost of U+FDFA at 2,048. `violation` and `isNormalized`
make the same sort and have no limit, so they carry that cost on a long untrusted text: 131,073
UTF-16 units of marks that alternate take either of them 3.2 to 3.8 s on Java 25, and 6.0 to 6.2 s
on Node 24.3.0.

## What a parser does not do

- **Restriction levels and confusables.** They are asked of a `Unicode` and of a set of names. A
  caller asks them of the value.
- **A pattern, a list of names, or a length of the value.** They are the caller's, over the value.
- **Find where an identifier ends in a text.** `identifierEnd` does, and a tokenizer reads the range
  it finds.
