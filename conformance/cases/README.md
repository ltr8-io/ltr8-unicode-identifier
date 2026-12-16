# The stated cases of a parser of identifiers

This directory holds cases of texts, octets and answers, in JSON, that the parser of identifiers of
every port must answer as stated. Each port has one test, its reader, that reads every file here and
checks every case against the library. This README is everything a reader's author needs. Its first
sections are the contract every ltr8 hub's suite shares, held byte for byte with ltr8-io-standards'
`docs/case-format.md`; the later ones are this hub's format, options, values, reasons and families.

The cases are of the parser alone ([`../../docs/parser.md`](../../docs/parser.md)). What a port
answers beside it, of a profile, a skeleton or a level, is held by the comparison of ports
([`../README.md`](../README.md)).

A port reads the suite at a hub commit it pins, or from a checkout the hub's checker has passed.

The cases are written to version 2 of the case format.

<!-- common: begin -->
## The version

This is version 2 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format. An option the object does not name is
  unset, and one this README gives a default then holds it. Which reads the question is asked of
  follows from the object (Judging a case). An option whose value is a list is the set the list
  holds, never a way of saying the option is unset. A list this README says admits what it holds
  admits nothing when it is empty, so no parser is made with it and the case refuses the options; a
  list that excludes what it holds excludes nothing when it is empty, and the parser is made as the
  options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it. A case that holds
    one holds no `options`, since a write is asked of no parser, unless this README says that the
    format's writer takes them.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value, and `index` is absent: a
    value has no position. The reason is the case's name for why the value is refused, and a
    port's writer refusal need not carry it as data (Judging a case).
  - beside a `reason` and its `index`, possibly `value`, a text value. A case holds it only where
    this README says that a refusal of the format carries a value, and the value holds nothing made
    of the input, since a refusal holds nothing of it (Judging a case). The index is into the
    caller's own text.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser
    holds every value to, which no option sets. The port refuses with its constraint refusal,
    naming that option or rule, and no index. What breaks it is the value read, from a text of the
    format, unless this README says that the constraint is on the text: then the text is refused
    for it whether or not it is of the format. A port names a constraint as it names the option or
    the rule, in its own casing: `allow_idn` is `ALLOW_IDN` or `allowIdn`, and nothing else.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case: the reader never reads it as no index.
A refusal's index is into the text read, the caller's own, whether or not the refusal holds a
`value`.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

## Judging a case

A case with no `options` is asked of every read the port has for the format: its plain reads and a
parser made with no option. A case with `options` is asked of the parser made with them alone.
The questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a read of a range
or a refusal answered without raising skips no case for it, and declares nothing; a port that
cannot answer a case at all declares a capability (below). The reader holds each answer to the
case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Where this README says that a refusal of the format carries a value, it has the case's, or
  none where the case states none. The refusal answered without raising gives the same. Every other
  read refuses. A port that gives the format no raising read, only a boolean or an absent value, is
  held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule, and the refusal answered without raising names the same. Every other read
  refuses. The judgement of the value names the same too. To have the value, the reader reads the
  text again with the case's options, leaving out each that names a constraint on the value. One
  that names a constraint on the text stays, and so does one that says how a text is read. The
  reader then asks the judgement of that value by all the case's options. It asks none where the
  constraint is on the text, since no value is judged, nor where no read of the port gives the
  value, as where each holds the rule that is broken.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for
  the format; the judgement of it by the case's options names nothing. Where the case holds
  `written`, the port's writer for the format, given the value read, writes exactly that text. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses. A writer's refusal is held to the verdict
  alone: it is the port's own error, which need not carry the reason as data, and the reader fails
  the case only where the value is written.

What a read's refusal carries, by this contract, is its reason and its index, or its constraint, and
the value of a format whose refusals carry one. A refusal holds nothing of the input, in every port,
and is safe to log. Its message states the reason, the index, counted in the caller's own text, and
a length or a count. No message, field or cause holds a character or an octet of the input, quoted
or otherwise: no field returns the text, and no refusal keeps a host's error as its cause. An
argument the caller gave, a limit, an index or a code point, is outside the rule. A caller that
shows its text quotes it itself, with ltr8-unicode-units' quotation. The words of a message are each
port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask that a port may be unable to ask. A case's content marks
each capability it asks, and there are four kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason. A port whose
  value cannot hold what the writer refuses for that reason lacks it.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other. A declaration that marks no case of the suite
fails the reader, and so does a skip that no declaration marks. No other case is skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default.
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key.
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a case of each format is refused with it; each ceiling is eight times its
  default; and each format with a `max_length` has a row.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. Every other answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each fault with its file, and, for each case that
failed, its id and what differed: the expected and the actual verdict, reason, index, constraint,
value or text, and the entry point that answered so. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The format

The suite has one format, `identifier`: a text, read to the identifier it is. It reads a text, and
octets where a port reads them. It writes nothing, and no case holds a `value` or a `written`.

A port makes a parser of a profile, so it has no plain read. A case with no `options` is asked of a
parser of the default profile and the default lengths.

A text is judged in this order, and refused for the first that refuses it:

1. Its length in code points, against the input ceiling of 8,192, before anything else is asked of
   it. The input ceiling is a limit, which no option moves.
2. A lone surrogate, or in octets the first that is part of no UTF-8 character, whatever the profile
   and its form would make of the text. The characters of UTF-8 are RFC 3629 section 4's
   `UTF8-octets`, so an overlong form, a surrogate's three octets, a value beyond U+10FFFF and a
   character cut short are refused at their first octet. An octet from 80 to BF that continues no
   character is refused at its own place.
3. More than 30 marks in a row, counted in the text as written, whatever the profile and its form
   would make of it. This is a limit too, which no option moves, and it holds under every form,
   `NONE` and `ASCII_CASEFOLD` among them. A character of `General_Category` `Mn`, `Mc` or `Me`
   counts one, and so do U+FF9E and U+FF9F. A `Default_Ignorable_Code_Point` that is no mark,
   assigned or not, neither counts nor ends a run. Anything else ends it: a letter, a space, a
   control. A lone surrogate or an octet of no UTF-8 is refused before this, so it never ends a run
   here.
4. It is put in the form that `normalization` names. Nothing is refused here.
5. The length in code points of what that makes, the value, against `min_length` and then
   `max_length`.
6. The value is judged from the left by the profile, whose shape is UAX #31's D1:
   `Start Continue* (Medial Continue+)*`. A U+200C or a U+200D that is a Continue character is
   judged by the contexts of UTS #39 section 3.1.1.1 too.

[`../../docs/answers.md`](../../docs/answers.md) says what each set and each form is, and what makes
a profile incoherent.

## The reasons

| Reason | What is wrong | `index` |
|---|---|---|
| `EMPTY` | there is no character, in the text or after its form | 0 |
| `INPUT_LENGTH` | the text has more than 8,192 code points, a limit | 8,192, the code point that passes it: in octets, where that code point starts |
| `MARKS_IN_A_ROW` | the text has more than 30 marks in a row, as it is written, a limit | the run's first mark: in octets, where that mark starts |
| `NOT_START_CHARACTER` | the first character starts no identifier, or is a lone surrogate or an octet of no character | 0 |
| `JOINER_OUT_OF_CONTEXT` | a U+200C or U+200D that is Continue stands in no permitted context | that character |
| `MEDIAL_AFTER_MEDIAL` | a medial character follows another | the second |
| `NOT_IDENTIFIER_CHARACTER` | a later character is neither Continue nor medial, or is a lone surrogate or an octet of no character | that character |
| `MEDIAL_AT_END` | the last character is medial | that character |

Every reason names an index. All but `INPUT_LENGTH` and `MARKS_IN_A_ROW` are the rules of a
`Violation`, by the same names; those two are a limit's reasons, and no `Violation` has them.

**A refusal of this format carries no value**, and no case holds one. Its index is into the text
read, the caller's own, as the contract has it (Judging a case), whether or not the form changed
the text. Where the form left the text as it was, the index is where the character refused stands.
Where the form changed it, the index is where the character written starts whose form holds the one
refused: the last place between two characters of the text whose prefix's form is a prefix of the
value, no longer than the index of the character refused in the value. So:

- the index is into the text, where the refused character's own character starts: `e`, U+0301,
  `!` under `NFC` is refused at 2, the `!`, and `a`, U+FDFA under `NFKC` at 1, U+FDFA, whose form
  holds the space;
- a run that the form composes or reorders as one is refused at its start: `a`, `e`, U+0301 under
  `NFC`, with U+00E9 excluded, is refused at 1, the `e`, which composes with U+0301 into U+00E9;
- a character that the form takes out is passed over to the next: `a`, U+00AD, `!` under
  `NFKC_CASEFOLD` is refused at 2;
- a text that the form empties is refused as `EMPTY` at 0.

A lone surrogate, and an octet of no character, are refused before there is a value, and so is a
run of marks: the index of each is where it stands in the text.

## The value

`accepted` is a text value, the identifier: what the form made of the text, whether or not that is
the text. It is equal character by character, and never by canonical equivalence. A reader compares
code points, so that its own language's comparison of strings folds nothing.

## The options

| Option | Value | Where a case does not set it |
|---|---|---|
| `start_base`, `continue_base` | `XID`, `ID`, `ASCII` or `NONE` | `XID` |
| `start_add`, `continue_add` | a text, whose characters are added to the base | none |
| `medial` | a text, whose characters are the medial ones | none |
| `exclude` | a text, whose characters are taken out of Start and Continue | none |
| `normalization` | `NONE`, `NFC`, `NFD`, `NFKC`, `NFKD`, `NFKC_CASEFOLD` or `ASCII_CASEFOLD` | `NFC` |
| `min_length` | an integer: code points of the value | 0 |
| `max_length` | the same | 256 |

`min_length` and `max_length` are constraints on the value, which is what the form makes of the
text: a text is refused for either whether or not it is an identifier. The text may be longer or
shorter than its value: `e` and U+0301 are two code points that `NFC` makes one, and 128 soft
hyphens are none under `NFKC_CASEFOLD`. A text that holds a lone surrogate, or octets that are no
UTF-8, has no value, and is refused for that before any length of one. The input ceiling of 8,192
counts the text and not the value, whatever the options: a lone surrogate counts one code point
there, and octets count one for each whole character and one for each maximal subpart of a sequence
that is no UTF-8: `E2 82`, a character cut short, is one, and `C0 80` two.

A parser is not made, and the case is `{"options": true}`, where:

- no character is Start;
- a medial character is Start or Continue;
- a character of `start_add`, `continue_add` or `medial` is default ignorable, a control, which is
  one whose `General_Category` is `Cc`, or a `White_Space` other than U+0020, excluded or not;
- `min_length` is below 0, `max_length` is outside 1 to 2,048, or `min_length` is above
  `max_length`, set or by default.

A port may refuse a profile when the profile is made, and not when the parser is. Either is the
refusal.

A port whose type for a length holds no negative cannot be given one, and that is its refusal: its
reader passes the 6 cases of a length below zero, as cases run and not skipped, and asserts their
number.

## The version of Unicode

**Every answer is the same on a host of Unicode 15.0, 15.1, 16.0, 17.0 or 18.0**, but for those that
the capability `joiners` marks, which are the same from 15.1. So a port runs the suite on every host
it has, and no case names a version. The checker holds each character that a case rests on, those of
its options and its value among them, to one category and one answer in all five versions. One that
no version assigns is used only where it is a noncharacter, which none will assign, or default
ignorable, as U+2065 is: such a code point is refused as an addition, and removed by
`NFKC_CASEFOLD`, before it is assigned as after. A later version may still change an answer, as 15.1
made U+30FB `XID_Continue`, and the case is then taken out
([`../../docs/adding-a-unicode-version.md`](../../docs/adding-a-unicode-version.md)).

**Each leading octet of UTF-8, C2 to F4, begins a character of an accepted case**, so that a port
which reads octets and misjudges one answers a case otherwise. For each there is a character whose
second octet is the least that a case can have and one whose second octet is the greatest
(`properties.lead`). EE, F1, F2 and F4 begin no `XID_Continue` in any version, so a profile adds
theirs (`profiles.lead`): private use of EE and F4, and noncharacters of F1 and F2, which begin
nothing else that a case can have. A profile adds one too where an end of the range begins no
`XID_Continue`. Seven leading octets have an end that no case can have. C2 80 to C2 A0 are controls
and a space, which no profile adds. CE 80, D7 BF, DE BF, F1 80, F2 80 and F3 80 begin only what no
version assigns.

### What is left out

- **A transparent character after a U+200C**, in the first context of UTS #39 section 3.1.1.1. Up to
  17.0 the context is `/$LJ $T* ZWNJ $T* $RJ/`, and from 18.0 `/$LJ $T* ZWNJ $RJ/`. The two ports
  there are answer by the older at every version
  ([#28](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/28)), so a case would hold a port
  to an answer that is to change. Each case here is answered alike by both. A port tests U+0628,
  U+200C, U+064E, U+0628 for itself, which it permits today.
- **A character that only some of the five versions assign**, or that one of them gives another
  answer: U+30FB and U+FF65 are `XID_Continue` from 15.1. The comparison of ports asks them.
- **What the case format cannot state**: an option of the wrong type, a parser of no profile, a
  range of a larger text, a value of the caller's own, and the words of a message. Each port tests
  those it has.

## Allowed differences

A port whose entry in [`../../docs/differences.md`](../../docs/differences.md) says that a greatest
length of 0 is one not set makes a parser of the default from it. Three cases refuse the options
for that alone: `options.lengths.1`, `options.lengths.11`, `options.lengths.15`. On each,
such a port is held to this in place of the refusal: the parser is made, reads a text of 256 `a`,
and refuses one of 257 for `max_length`. They are run and not skipped.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `joiners` | 110 | U+200C and U+200D are no `XID_Continue` there: on a host of Unicode 15.0 |
| `lone_surrogates` | 55 | its string cannot hold a lone surrogate, or its text is octets |
| `octets` | 296 | its parser reads no octets |

`joiners` is this hub's own. It marks a case whose `input` holds U+200C or U+200D, whose
`continue_base` is `XID` or `ID`, set or by default, and whose `normalization` is not
`NFKC_CASEFOLD`, which removes both. It is declared by the run and not by the port: the same port
lacks it on a host of 15.0 and has it on every other. The Java adds the two on a host of 15.0 and so
lacks it nowhere.

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`choice-ceiling`](choice-ceiling.json) | 38 | A text of more than 8,192 code points, refused as a limit at the 8,193rd before its form is asked for: at the edge, whose value is short or long, far over, in characters of one octet of UTF-8 to four, before a lone surrogate, a length and the profile, and in octets | `docs/parser.md`, What a length counts |
| [`choice-lengths`](choice-lengths.json) | 101 | The length of a value in code points at each edge of the default, of the greatest and of lengths between, in characters of one octet of UTF-8 to four, and of a text whose form makes it longer, shorter or none | `docs/parser.md`, What a length counts |
| [`choice-marks-in-a-row`](choice-marks-in-a-row.json) | 342 | Texts with more than 30 marks in a row, refused as a limit at the run's first mark: at 30 and 31, at the start, of each kind of mark, over default ignorables that are no mark, U+FF9E and U+FF9F, around what ends a run, long, counted as written, and two runs split by 1 to 24 ASCII letters, which are read, or joined, which are refused, each also from other offsets, for a port that skips aligned words of ASCII; and the order: the input ceiling first, then a lone surrogate or octets of no UTF-8, then the run, then the form, the value's length and the profile | `docs/answers.md`, Marks in a row; `docs/parser.md`, Reading a text |
| [`choice-octets`](choice-octets.json) | 257 | Octets that are no UTF-8, refused at the first that is part of no character: alone, before each octet of a text and at its end, beside whole characters, beside what the profile refuses, under each form, at each edge of a length, and each leading octet of UTF-8 before the octets just outside those that may follow it | `docs/parser.md`, A lone surrogate |
| [`choice-surrogates`](choice-surrogates.json) | 39 | Texts that hold a lone surrogate, refused at the first of them whatever the profile and its form would make of the text | `docs/parser.md`, A lone surrogate |
| [`first-fault`](first-fault.json) | 27 | Texts with more than one thing wrong, refused for the first from the left | UAX #31 D1; this README's order |
| [`forms`](forms.json) | 238 | The value each of the seven forms makes of a text: composed and decomposed characters, marks to put in order, Hangul, compatibility forms and case folding | UAX #15; the Unicode Standard 3.13, D147 |
| [`joiners`](joiners.json) | 107 | U+200C and U+200D in each context of UTS #39 section 3.1.1.1 and out of it, as every version from 15.1 has the contexts | UTS #39 section 3.1.1.1 |
| [`long-runs`](long-runs.json) | 98 | Runs of 30 marks and fewer as written that a form makes longer, to the 63 non-starters in a row that a parser puts in order: they are put in order and composed as a short run is | UAX #15; the Unicode Standard 3.13, D147; `docs/answers.md`, Marks in a row |
| [`no-joiners`](no-joiners.json) | 11 | U+200C and U+200D where no context is asked: before an identifier, under a base that has neither, and in a form that removes them | UAX #31 D1; the Unicode Standard 3.13 |
| [`options`](options.json) | 108 | Options that make no parser: a profile that admits nothing or is ambiguous, a character that cannot be seen added to one, and lengths that admit nothing | `docs/answers.md`, An incoherent profile; `docs/parser.md`, Making one |
| [`profiles`](profiles.json) | 160 | The bases, the additions, the medial characters and the exclusions of a profile, alone and together; additions that begin with the leading octets `properties` has none of | UAX #31 D1 and section 2.4 |
| [`properties`](properties.json) | 466 | Characters that start an identifier, only continue one or do neither, by XID and by ID, in scripts and categories of many kinds, and two of each leading octet of UTF-8 that begins one | UAX #31 section 2, Table 2; `ucd/` |
| [`sampled`](sampled.json) | 60 | Texts joined at random from pieces of the other families, under profiles of every form | as each case's |
| [`shapes`](shapes.json) | 85 | Every text to three characters over one that starts, one that only continues, a medial one and one of none | UAX #31 D1 |
| [`values`](values.json) | 74 | Texts that a form changes and the profile refuses: the index is into the text, at the character written whose form holds the one refused | UAX #15; UAX #31 D1 |
| Total | 2,211 | | |

## The limits

A limit is a refusal that no option moves, by the owner's rule of 2026-12-16
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

| Refusal | Reads | What it holds | Bound |
|---|---|---|---|
| `INPUT_LENGTH` | `identifier` | a text's code points, which the form is asked of | 8,192 |
| `MARKS_IN_A_ROW` | `identifier` | a run of marks in the text as written, which the form puts in order | 30 |

The input ceiling is the text's, judged before its form and not a multiple of `max_length`; its
index is that of the 8,193rd code point, the first that passes it, 8,192. It guards the cost of the
form.

The run of marks is the text's too, and is judged after the ceiling and a lone surrogate or an octet
of no UTF-8, and before the form. Its figure is 30, UAX #15's Stream-Safe Text Format, a run being
refused at the 31st mark; its index is the run's first mark, counted in code points, or in octets
for a read of octets, and not into any value. No option moves it, and no form: a text refused for
it under `NFC` is refused under every other, and under `NONE` and `ASCII_CASEFOLD`, which put
nothing in order. It guards the form's reordering, whose cost is linear in a text where no run is
longer. A text that the ceiling refuses is refused for the ceiling, whatever runs it holds.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `identifier` | 256 | 2,048 |

## The choices

| Choice | Cases |
|---|---|
| An exclusion is taken out of Start and Continue, and not out of the medial characters (`docs/answers.md`, Identifier profiles) | `profiles.exclude-to-medial.1`, `profiles.exclude-to-medial.2`, `profiles.exclude-to-medial.3` |
| A joiner's context is asked of the value as it is. UTS #39 section 3.1.1.1 asks it of the text's NFC, which is another answer where the form is `NFD`, `NFKD` or `NONE`: U+0B94, U+0BCD, U+200C, U+0B95 is read under `NFC`, and under `NFD` refused at 2, the joiner (`docs/answers.md`, A violation) | `joiners.of-nfc.1`, `joiners.of-nfd.1`, `joiners.of-nfd.2`, `joiners.of-nfd.3`, `joiners.of-none.3` |
| A character added and excluded too is judged as added (`docs/answers.md`, An incoherent profile) | `options.invisible-excluded.1` |

The standards give what is an identifier, what a form makes and where a joiner is permitted. They
name no reason, no index and no order of judging: those are the library's, by the rules above.

## How the answers are worked out

Every answer is worked out twice by [`../tools/judge.py`](../tools/judge.py), from the standards and
from `ucd/`, and a case is written only where the two agree. None is taken from a port.

- **One reading** goes through the text from the left, by the rules above. Its forms are Python's
  `unicodedata`, its `NFKC_Casefold` the table of `NFKC_CF`, and its bases the sets that
  `DerivedCoreProperties.txt` lists.
- **The other** has UAX #15's algorithm for the forms, the derivation that UAX #44 gives `NFKC_CF`,
  the derivations of the bases from `General_Category` and `PropList.txt` that UAX #31 gives, a
  regular expression of UAX31-D1, and UTS #39 section 3.1.1.1's own expressions. It has its own
  reader of `ucd/`, and its own account of the additions and the exclusions, of one script, of a
  vowel sign and of the joining type of a character that `ArabicShaping.txt` does not list.
- **A run of marks** is found twice. One reading counts from the left with the sets that
  `DerivedGeneralCategory.txt` and `DerivedCoreProperties.txt` list. The other matches a regular
  expression, `m(?:i*m){30}`, over the categories and the derivation of
  `Default_Ignorable_Code_Point` that the second reading has. A case is written only where the two
  agree and its characters are stable from 15.0 to 18.0.

They share what follows, so the two agreeing is no check of it:

- the files of `ucd/`, and the decomposition and the full case fold that Python gives a character;
- what of `Other_ID_Continue` 15.0 did not have, which is four characters written in the code;
- the input ceiling, the figure 30 and the two sound marks U+FF9E and U+FF9F, a text that is not
  well formed, and the length of the value;
- which options make no parser.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules. There are none, and the directory is absent: no port disputes a case.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, this README, every answer
python3 conformance/tools/check.py --cases DIR  # another directory, its form alone
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no id
moves; a new family is a new file here, written by the tool, with its row in the table above.
