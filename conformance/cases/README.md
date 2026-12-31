# The stated cases of a parser of identifiers

This directory holds cases of texts, octets and answers, in JSON, that the parser of identifiers of
every port must answer as stated. Each port has one test, its reader, that reads every file here and
checks every case against the library. This README is everything a reader's author needs. Its first
sections are the contract every ltr8 hub's suite shares, held byte for byte with ltr8-io-standards'
`docs/case-format.md`; the later ones are this hub's format, options, values, reasons and families.

The cases are of the parser alone ([`../../docs/parser.md`](../../docs/parser.md)), a format in a
port that has formats: its reads, and its write of a text. What a port answers beside it, of a
profile, a skeleton or a level, is held by the comparison of ports ([`../README.md`](../README.md)).

A port reads the suite at a hub commit it pins, or from a checkout the hub's checker has passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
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
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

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
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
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
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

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
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The format

The suite has one format, `identifier`: a text, read to the identifier it is. It reads a text, and
octets where a port reads them. It writes no value: its one write is of a text, as given. An
identifier is a text and has no parts, so the format's write is the contract's write of a text
(Judging a case, A write of a text, and A write, below), and no case holds a `value` or a
`written`.

A port makes a parser of a profile, so it has no plain read and no plain write. A case with no
`options` is asked of a parser of the default profile and the default lengths.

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

## A write

A write is given a text, and appends it exactly as given where the read of the parser it is asked
of reads that text. Where that read refuses the text, the write refuses it as the read does, for
the same reason at the same index, or for the same constraint with the same `count`, and appends
nothing. A write puts no text in a form: the form makes the value that the lengths and the profile
judge, as it does for the read. This is the contract's write of a text, which a port that has one
asks of every case with `input` (Judging a case, A write of a text): an accepted case's write
appends its `input`, and not its `accepted`. A case with `octets` asks no write.

So each option bears on a write as it bears on the read of the same text, and on nothing else:

- **The profile**, its bases, additions, medial characters and exclusions, judges the value of the
  text written, as it judges the value of a text read.
- **`normalization`** makes that value. The text appended is the text given, in the form or not.
- **`min_length` and `max_length`** count the value, so a text and the identifier it reads to are
  held to the same length, and a write's `count` is the value's code points, as a read's is.
- **The input ceiling and the run of marks** count the text given: a write refuses a text of more
  than 8,192 code points, or of more than 30 marks in a row as written, as its read does, at the
  same index, and with the port's limit refusal (The limits).

No write chooses a spelling, so no case is a spelling out of bounds of the contract, and this README
has no section of the bounds of a run of digits: no option bounds one.

**The identifier read, written.** The identifier a read answers is a text, and a write of it is the
write of that text. It is in the form already, so it reads as itself under the same options and is
written as it is: the family `identifiers-written` holds it of the identifier of each accepted case
of the other families whose identifier is not its text, 144 cases, where no other case asks it. The
one exception is a run of marks that the form lengthened past 30. The text read holds 30 marks in a
row or fewer as written, and its identifier more, so the same parser refuses the identifier as a
text, as `MARKS_IN_A_ROW` at the first mark of that run in it, and a write of the identifier read is
refused so. `q` and 16 of U+0344 are 16 marks as written, and are read; under `NFC` their
identifier holds 32 marks in a row (`choice-marks-in-a-row.as-written.3`, and
`choice-marks-in-a-row.identifier-read.choice-marks-in-a-row.1`). An identifier of 30 marks in a
row reads as itself and one of 31 is refused: the identifiers of
`choice-marks-in-a-row.three-marks.1` and `.2`. A form lengthens a run from either side of it too:
a letter before it whose form ends in marks, and U+0E33 or U+0EB3 after it, whose form begins with
one. U+0E01, 30 of U+0E48 and U+0E33 under `NFKC` are 30 marks as written, and are read; their
identifier holds 31 (`choice-marks-in-a-row.letter-after.2`).
`choice-marks-in-a-row.identifier-read` holds each such identifier of the suite, 81 cases (The
families).

**A value written again.** A text refused for `min_length` or `max_length` may have a value of the
profile, longer or shorter than the case's bound, and the contract asks that value judged and
written again under all the case's options (Judging a case, Refused, with a constraint). To have it,
a reader reads the text again with the case's options but the two lengths, and with a `max_length`
of 2,048, the greatest, since left out it would be 256, its default, which refuses a value longer
than that. Where that read refuses the text, as for a value that is no identifier of the profile or
one of more than 2,048 code points, no read gives the value, and nothing of it is judged or written
again: of the 68 cases refused for a length, 44 have a value so read. Written again, each is
refused for the case's constraint with the case's `count`, since its write is judged as the read of
the identifier, whose value is the identifier itself. `write_cases.py` holds it of each, and holds
that none has a value whose run of marks a form lengthened past 30, whose write would be refused for
the run.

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
text: a text is refused for either whether or not it is an identifier. A refusal for either holds
its `count`, the code points of the value, of a read and of a write alike: `e` and U+0301 under a
`max_length` of 1 are read, a value of one code point, and U+FDFA under `NFKC` and a `max_length`
of 17 is refused with a count of 18 (`choice-lengths.the-value-small.1`,
`choice-lengths.the-value-grown.4`). The text may be longer or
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
such a port is held to this in place of the refusal: the parser is made, reads a text of 256 `a`
and writes it as given, and refuses one of 257 for `max_length` with a `count` of 257, read and
written. They are run and not skipped, and no capability marks them: the port's reader applies
this section to the three. A port with no write of a text and no count asks neither, since the
contract asks no write of a port that has none and a port that declares `count` compares none.
`check.py` holds that the three are the cases refused for a greatest length of 0 alone, that this
section's figures are the default length's, and that the parser of the default of each answers
them.

## The writer's reasons

No format of this library has a writer's reason.

A write is given a text, and any text can be given to a read: a write refuses only what the read of
the same text refuses, for a reason or a constraint of that read. `INPUT_LENGTH` and
`MARKS_IN_A_ROW` are a read's reasons and limits, which a write gives with the port's limit
refusal, as its read does. So no `value` case is refused, and `write_reasons` marks none.

## The writer's options

No option of this library is a writer's.

The list holds only options that this README listed as a writer's at version 2, when the format
wrote nothing, and it listed none. A write takes every option a read takes (A write), and no case is
a `value` case, so none marks `write_options`.

## The capabilities

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `count` | 68 | its refusal for `min_length` or `max_length` carries no count |
| `joiners` | 111 | U+200C and U+200D are no `XID_Continue` there: on a host of Unicode 15.0 |
| `lone_surrogates` | 55 | its string cannot hold a lone surrogate, or its text is octets |
| `octets` | 296 | its parser reads no octets |
| `write_reasons` | 0 | its write's refusal carries no reason or constraint as data |

`count` and `write_reasons` are capabilities of an answer, and skip no case: a port that declares
`count` compares no count, and one that declares `write_reasons` holds each refused write, of a
text, to the verdict alone. `count` marks the 68 cases refused for a length, each holding the code
points of the value. No case is a `value` case, so none marks `write_reasons`.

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
| [`choice-marks-in-a-row`](choice-marks-in-a-row.json) | 465 | Texts with more than 30 marks in a row, refused as a limit at the run's first mark: at 30 and 31, at the start, of each kind of mark, over default ignorables that are no mark, U+FF9E and U+FF9F, around what ends a run, long, counted as written, and two runs split by 1 to 24 ASCII letters, which are read, or joined, which are refused, each also from other offsets, for a port that skips aligned words of ASCII; and the order: the input ceiling first, then a lone surrogate or octets of no UTF-8, then the run, then the form, the value's length and the profile. Then marks that a form makes three marks of, U+0CCB and U+0DDD under `NFD` and `NFKD` and U+0F77 and U+0F79 under `NFKC`, `NFKD` and `NFKC_CASEFOLD`, ten, ten and one more, and eleven of them, which are read; U+0E33 and U+0EB3 after 29 and 30 marks, under `NFKC`, `NFKD` and `NFKC_CASEFOLD`, whose form begins with a mark, which are read; and the identifier of each accepted case whose run the form lengthened past 30, refused as a text under the same options, so that the write of the identifier read is refused (A write) | `docs/answers.md`, Marks in a row; `docs/parser.md`, Reading a text |
| [`choice-octets`](choice-octets.json) | 257 | Octets that are no UTF-8, refused at the first that is part of no character: alone, before each octet of a text and at its end, beside whole characters, beside what the profile refuses, under each form, at each edge of a length, and each leading octet of UTF-8 before the octets just outside those that may follow it | `docs/parser.md`, A lone surrogate |
| [`choice-surrogates`](choice-surrogates.json) | 39 | Texts that hold a lone surrogate, refused at the first of them whatever the profile and its form would make of the text | `docs/parser.md`, A lone surrogate |
| [`first-fault`](first-fault.json) | 27 | Texts with more than one thing wrong, refused for the first from the left | UAX #31 D1; this README's order |
| [`forms`](forms.json) | 238 | The value each of the seven forms makes of a text: composed and decomposed characters, marks to put in order, Hangul, compatibility forms and case folding | UAX #15; the Unicode Standard 3.13, D147 |
| [`identifiers-written`](identifiers-written.json) | 144 | The identifier of each accepted case of the other families whose form changed the text, read under the same options, where no other case asks it: it reads as itself, so a write of the identifier read appends it (A write); grouped by the family of the case it is the identifier of | UAX #15; the Unicode Standard 3.13, D147; UAX #31 D1 |
| [`joiners`](joiners.json) | 107 | U+200C and U+200D in each context of UTS #39 section 3.1.1.1 and out of it, as every version from 15.1 has the contexts | UTS #39 section 3.1.1.1 |
| [`long-runs`](long-runs.json) | 98 | Runs of 30 marks and fewer as written that a form makes longer, to the 63 non-starters in a row that a parser puts in order: they are put in order and composed as a short run is | UAX #15; the Unicode Standard 3.13, D147; `docs/answers.md`, Marks in a row |
| [`no-joiners`](no-joiners.json) | 11 | U+200C and U+200D where no context is asked: before an identifier, under a base that has neither, and in a form that removes them | UAX #31 D1; the Unicode Standard 3.13 |
| [`options`](options.json) | 108 | Options that make no parser: a profile that admits nothing or is ambiguous, a character that cannot be seen added to one, and lengths that admit nothing | `docs/answers.md`, An incoherent profile; `docs/parser.md`, Making one |
| [`profiles`](profiles.json) | 160 | The bases, the additions, the medial characters and the exclusions of a profile, alone and together; additions that begin with the leading octets `properties` has none of | UAX #31 D1 and section 2.4 |
| [`properties`](properties.json) | 466 | Characters that start an identifier, only continue one or do neither, by XID and by ID, in scripts and categories of many kinds, and two of each leading octet of UTF-8 that begins one | UAX #31 section 2, Table 2; `ucd/` |
| [`sampled`](sampled.json) | 60 | Texts joined at random from pieces of the other families, under profiles of every form | as each case's |
| [`shapes`](shapes.json) | 85 | Every text to three characters over one that starts, one that only continues, a medial one and one of none | UAX #31 D1 |
| [`values`](values.json) | 74 | Texts that a form changes and the profile refuses: the index is into the text, at the character written whose form holds the one refused | UAX #15; UAX #31 D1 |
| Total | 2,478 | | |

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

A write is held to both limits as its read is: a text given to a write past either is refused for
it, at the same index, with the port's limit refusal. Neither is a writer's reason.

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

**A length's count** is the code points of the value. The writer's is the length the first reading
judged; `check.py`'s, worked out apart, is the value that the second reading's form makes, counted
in UTF-32 units.

**The identifier read, written** is held from the files by `check.py`, apart from the rule that
writes it: each accepted case whose identifier is not its text has a case of the identifier under
the same options, which reads it as itself, or refuses it as `MARKS_IN_A_ROW` at the run that the
second reading's expression finds, and each case of `identifiers-written` and of
`choice-marks-in-a-row.identifier-read` is such a case. It holds the figures that A write gives of
the two, 144 and 81 cases, to the files. `write_cases.py` holds the rule of a value written again
(A write) of every case refused for a length; the 44 of the 68 that have a value, a figure of A
write's, no tool holds.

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
python3 conformance/tools/check.py --cases DIR  # another directory, its form and answers
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR  # a copy with faults of a write
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` and `ruff.toml` are ltr8-io-standards' shared code, copied byte for byte; they are
changed there and synced. A new case goes at the end of its group in `write_cases.py`, so that no id
moves; a new family is a new file here, written by the tool, with its row in the table above.
