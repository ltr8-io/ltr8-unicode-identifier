# A parser of identifiers

A parser is made once from a profile and the lengths it admits, and then reads a text in one call.
It puts the text in the profile's form, judges what that makes, and answers it: the identifier. This
is what a port's parser answers. [`surface.md`](surface.md) gives its names.

**No port has one yet.** What is said here is proposed, and is written before either port so that
both are written to it. The comparison says which ports have no parser, and compares the ones that
do.

It adds one thing to the questions a port answers already. `violation` judges a text as it stands
and refuses one that is not in the profile's form. A parser normalizes for the caller, who asks it
to by making one. Every other question, `violation`, `identifierEnd`, the forms, a skeleton and the
levels among them, answers as it did and has no limit on a length.

## Making one

| Option      | Admits                                              | Default                 |
| ----------- | --------------------------------------------------- | ----------------------- |
| `profile`   | a coherent profile, whose `normalization` is the form | none: a caller gives it |
| `minLength` | a text of at least this length, 0 or more           | 0, which is every length |
| `maxLength` | a text of at most this length, 1 to 2,048           | 256                     |

The options make no parser where the profile is not coherent, where `minLength` is below 0, where
`maxLength` is below 1 or above 2,048, or where `minLength` is above `maxLength`, set or by default:
a `minLength` of 257 takes a `maxLength` too. No value says that there is no limit. That refusal is
of a caller's error, with the platform's own exception, when the parser is made.

A profile is nothing but its sets and its form, so what is wrong with one is what the question of
its incoherence answers. Only a port that builds a profile unchecked can meet one here.

A parser is immutable and keeps nothing of what it read.

## Reading a text

A text is judged in this order, and is refused for the first that refuses it:

1. Its length against `minLength`, then against `maxLength`. No character of it is read before this.
2. The text is put in the profile's form. Nothing is refused here: every text has each form.
3. The value that makes is judged as `violation` judges a text under the profile.

The value is the answer. Where the text is in the form already the value is the text, and a
port given it as a string answers that string and makes no other.

There are three ways in, which agree on every text:

- one that answers the value, and raises the refusal;
- one that answers the value, or nothing where the text is refused;
- one that answers whether the text reads.

That a text reads does not say the text is an identifier as it stands. `violation` refuses `É` in
two code points under a profile in NFC, and a parser of that profile reads it. A caller who compares
or keeps a name uses the value and never the text.

## The refusals

| Refused for | Kind | Carries | Index |
| ----------- | ---- | ------- | ----- |
| a length below `minLength` | constraint | `MIN_LENGTH` | none |
| a length above `maxLength` | constraint | `MAX_LENGTH` | none |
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
parser gives those six and no other. `NOT_NORMALIZED` cannot arise, the value being in the form. The
words of a message are each port's.

### The index, and the value

A syntax error always has an index. It is where the character refused starts, counted in UTF-16 code
units in the two ports there are. `violation` gives an empty text none; a parser gives it 0, or
where the range starts, the place a character that starts an identifier is wanted.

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

## What a length counts

The length is the text's own, as the port is given it and before it is normalized, in the unit its
language counts a string in: UTF-16 code units in the Java and the TypeScript. Nothing is counted
through or converted. In a range it is the range's.

It is not the value's, which may be longer or shorter. A profile in `NFKC_CASEFOLD` makes nothing of
256 soft hyphens, which is `EMPTY`, and 4,608 units of 256 times U+FDFA. The value has a bound that
follows from the text's. In UTF-16 code units, a form makes of a text at most:

| Form | Times as long | Of 256 | Of 2,048 |
| ---- | ------------- | ------ | -------- |
| `NONE`, `ASCII_CASEFOLD` | 1 | 256 | 2,048 |
| `NFC` | 3 | 768 | 6,144 |
| `NFD` | 4 | 1,024 | 8,192 |
| `NFKC`, `NFKD`, `NFKC_CASEFOLD` | 18 | 4,608 | 36,864 |

Those are measured over every code point on hosts of Unicode 15.0 to 18.0, and over a million random
texts on each. The Unicode Standard's stability policy does not fix them, so a caller who must bound
what it stores checks the value's length. A value longer than `maxLength` is refused by the same
parser if it is read again.

## Why 2,048

An upper bound is one a port keeps with no code written for it. The worst text of each length was
read by a first parser of each port, which is in no port: the parser above over the port's own
`normalize` and `violation`.

| Text | Java, 256 | Java, 2,048 | TypeScript, 256 | TypeScript, 2,048 |
| ---- | --------- | ----------- | --------------- | ----------------- |
| letters of ASCII | 0.01 ms | 0.03 ms | 0.01 ms | 0.05 ms |
| U+FDFA, 18 units each in NFKC | 1.1 ms | 8.2 ms | 2.6 ms | 18.2 ms |
| one letter, then marks to be put in order | 0.1 ms | 4.7 ms | 0.2 ms | 3.8 ms |
| a joiner between two runs of marks | 0.05 ms | 0.4 ms | 0.1 ms | 0.8 ms |

Each is the best of 200 reads, under the slowest of five forms, on Java 25 and Node 24.3.0. The
marks grow faster than the text, the host's sort of them being quadratic, and are still within the
cost of U+FDFA at 2,048. `violation` and `isNormalized` make the same sort and have no limit, so
they carry that cost on a long untrusted text: 131,073 units of marks that alternate take either of
them 3.2 to 3.8 s on Java 25, and 6.0 to 6.2 s on Node 24.3.0.

## What a parser does not do

- **Restriction levels and confusables.** They are asked of a `Unicode` and of a set of names. A
  caller asks them of the value.
- **A pattern, a list of names, or a length of the value.** They are the caller's, over the value.
- **Find where an identifier ends in a text.** `identifierEnd` does, and a tokenizer reads the range
  it finds.
