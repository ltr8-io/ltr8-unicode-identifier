# What each question answers

[`surface.md`](surface.md) names the questions. This says what each one answers, for someone who
writes a port and has no other port to read. [`parser.md`](parser.md) does the same for a parser of
identifiers. Where this and a standard disagree, the standard is right, and the fault is an issue
here.

The standards, each in its revision for the Unicode version asked:

- UAX #31, Unicode Identifiers and Syntax;
- UAX #15, Unicode Normalization Forms, and the Unicode Standard's chapter 3 for the folds;
- UTS #39, Unicode Security Mechanisms;
- UAX #24, Unicode Script Property, and UAX #44 for the files of `ucd/`.

## The two versions

- **The host's** answers the character properties, the forms, a profile and a joiner's context. The
  host is whatever carries the character data the program runs on: the JDK, the JavaScript engine,
  Python's `unicodedata`, Go's `unicode` package, or the port's own tables where the language has
  none, as in Rust.
- **A `Unicode`'s** answers UTS #39's two tables, `Script_Extensions`, and the rules of a skeleton
  and a level. It is the host's by default, or one that a caller forces. Forcing changes those
  tables and those rules, and nothing else.

The versions carried are 15.0, 15.1, 16.0, 17.0 and 18.0. On a host of another version, the one a
`Unicode` takes by default is the newest carried that is not newer than the host's, or the oldest
carried where there is none. A port says so once, as its platform warns of a thing, and goes on: in
Python by one warning through `warnings`. A Go package prints nothing, and there the `Unicode` says
which version it is of.

**One copy of a table serves every host.** What is read here from the files that `ucd/` holds at the
newest version alone gives a character the same value that each older version carried gives it, but
for two properties:

- **`Other_ID_Continue`**, in `PropList.txt`, gained U+200C, U+200D, U+30FB and U+FF65 at 15.1. A
  port that makes `ID_Continue` from that file leaves the four out on a host of 15.0, as Python 3.12
  is.
- **`Bidi_Class`** changed for nine characters, which [its section](#bidi_class) lists.

So a port generates one table from the newest, and uses it for the characters the host assigns. A
code point whose `General_Category` is `Cn` on the host has the property's default value: no joining
type, combining class 0, the script Unknown, itself for `NFKC_CF`. Four answers are not narrowed so:

- `Default_Ignorable_Code_Point` holds unassigned code points by design, and is the table's.
- `NFKC_CF` maps each of those to nothing, assigned or not, so the fold removes it: `a` and U+2065
  in `NFKC_CASEFOLD` is `a`.
- `Identifier_Status` and the mappings of `confusables.txt` are the `Unicode`'s version's, whatever
  the host assigns.
- A set that `ScriptExtensions.txt` lists is the `Unicode`'s version's too, but for a script that no
  character of the host's version has: that script is left out, and a set it leaves empty is
  answered as if the file did not list the character.

## Character properties

Each is the property's value for the host's version, exactly. A host's function of a like name is
often another set, so a port tests each over every code point against `ucd/`.

| Question | Is | What to watch |
| --- | --- | --- |
| `XID_Start`, `XID_Continue`, `ID_Start`, `ID_Continue` | `DerivedCoreProperties.txt` | U+005F is a Continue and no Start. U+200C, U+200D, U+30FB and U+FF65 are Continue from 15.1 |
| `Default_Ignorable_Code_Point` | `DerivedCoreProperties.txt` | |
| `White_Space` | `PropList.txt`: 25 characters, the same in every version carried | U+0085 and the no-break spaces are in it, and U+001C to U+001F are not |
| `Pattern_White_Space` | `PropList.txt`: 11 characters, which Unicode's stability policy fixes | |
| `Joining_Type` | `ArabicShaping.txt` | A code point it does not list is Transparent where its category is Mn, Me or Cf, and Non_Joining otherwise |
| Virama | `Canonical_Combining_Class` is 9, in `DerivedCombiningClass.txt` | |
| Script | `Scripts.txt`, and Unknown where it lists none | |
| `General_Category` | `DerivedGeneralCategory.txt`, and Unassigned, `Cn`, where it lists none | asked of a port whose language has no answer: Rust's alone |
| `Bidi_Class` | `DerivedBidiClass.txt`, by [its section](#bidi_class) | asked of a port whose language has no answer: Go's and Rust's |

The joining types are `NON_JOINING`, `JOIN_CAUSING`, `DUAL_JOINING`, `LEFT_JOINING`,
`RIGHT_JOINING` and `TRANSPARENT`. A script is named by its long name in `PropertyValueAliases.txt`,
`Old_Italic`, and so are a category, `Uppercase_Letter`, and a bidirectional class, `Right_To_Left`.

### `Bidi_Class`

A code point that the file does not list has the class of the last `@missing` line that covers it,
which is not always Left_To_Right. So has one that the file lists and the host does not assign,
where the newest version does.

Nine characters had another class in an older version carried. A port whose host is of a version
before the one named answers the older class:

| Characters | From | Before it | Since |
| --- | --- | --- | --- |
| U+1171E | 16.0 | Nonspacing_Mark | Left_To_Right |
| U+1D6C1, U+1D6FB, U+1D735, U+1D76F, U+1D7A9 | 16.0 | Left_To_Right | Other_Neutral |
| U+1B3A, U+1B3C, U+1B42 | 18.0 | Nonspacing_Mark | Left_To_Right |

### A joiner's context

Whether the U+200C or U+200D at an index stands where UTS #39 §3.1.1.1 permits it. The text is in
NFC, which is the caller's to see to. Any other character at the index is not permitted, and an
index that is not in the text is the caller's error. The three contexts, in the section's own
terms:

- **A1**, for U+200C: `$LJ $T* ZWNJ $T* $RJ`.
- **A2**, for U+200C: `$L $M* $V $M₁* ZWNJ $M₁* $L`.
- **B**, for U+200D: `$L $M* $V $M₁* ZWJ (?!$D)`. The end of the text satisfies the last part.

`$LJ` is a joining type of Dual or Left, `$RJ` one of Dual or Right, and `$T` Transparent. `$L` is a
letter, General_Category L, `$M` a nonspacing mark, Mn, and `$M₁` a nonspacing mark whose combining
class is not 0. `$V` is a virama, whatever its category, and `$D` is
`Indic_Syllabic_Category=Vowel_Dependent`. Most viramas are `$M₁` too, so the run before the joiner
is tried at every split, as a regular expression would backtrack. U+11F41 is a virama of the
category Mc, and no `$M` or `$M₁`.

`$D` is a property of 18.0's data, and a host answers for the code points it assigns. A code point
that the host leaves unassigned, General_Category Cn, is no `Vowel_Dependent`, whatever 18.0 lists
for it: a ZWJ before one is in its context. A port reads its table of the property for the
assigned code points alone, as it reads every property of the host. Six texts of the corpus show
it, a ZWJ after a virama and before U+0B53, U+0B54, U+11B60, U+113B8, U+1611E or U+16D63, of which
a host of Unicode 15.0 assigns none, 16.0 assigns the last three, 17.0 U+11B60 as well, and 18.0
the rest.

The characters that a context matched are of one Script, Common and Inherited aside. It is `Script`
and not `Script_Extensions`.

UTS #39 took the second `$T*` out of A1 at 18.0. No port has that yet, and every port answers by the
older rule at every version until
[#28](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/28) is done in all of them. A new
port does as they do, or the comparison fails.

## Normalization forms

| Form | Is |
| --- | --- |
| `NONE` | the text as it is, so every text is in it |
| `NFC`, `NFD`, `NFKC`, `NFKD` | UAX #15's |
| `NFKC_CASEFOLD` | `toNFKC_Casefold(NFD(text))`, as D147 compares identifiers: the text in NFD, each character mapped by `NFKC_CF`, then the whole in NFC |
| `ASCII_CASEFOLD` | `A` to `Z` lowered, and nothing else changed |

`NFKC_CF` is in `DerivedNormalizationProps.txt`. A host with a full case fold can make it instead:
NFKD, the fold, the default ignorable code points removed, then NFKC, again until nothing changes.
It is tested over every code point against the file. The NFD comes first because U+0345 is a mark
that folds to a letter, and two spellings of one text would fold apart without it.

A text is in a form when the form of it is the same text. An empty text is in every form.

## Marks in a row

A parser refuses a text that has more than 30 marks in a row, whatever its profile and its form
([`parser.md`](parser.md), Marks in a row). This says what counts, and where the count departs from
the standard it takes its figure from.

- **A mark counts one**: a character whose `General_Category` is `Mn`, `Mc` or `Me`, and so do
  U+FF9E and U+FF9F, which are letters by category and which NFKC makes the marks U+3099 and U+309A.
- **A default ignorable that is no mark neither counts nor ends a run**, assigned or not: U+00AD,
  U+200C and U+200D, the fillers, U+2060, a tag. `NFKC_CASEFOLD` takes each out, so a text that put
  one between two runs would be one run in its value. A default ignorable that is a mark, as U+034F,
  U+FE0F and U+E0100 are, counts.
- **Anything else ends a run**: a letter, a digit, a space, a symbol, a control, U+FFFD.
- **The run is counted in the text as written**, before any form, and by code point. A lone
  surrogate or an octet of no UTF-8 is refused before the count, so none is met in it.
- **The limit is 30**: the 31st mark of a run is the one that refuses, and the index is the run's
  first mark, so a text of 30 is read and a text of 31 is refused at its first. The index is in the
  unit of the port's strings, as every index is.

This is a choice, and a departure from UAX #15. Its Stream-Safe Text Format counts non-starters, the
characters of a combining class other than 0, in the NFKD of the text, and cuts a run with a U+034F
after 30. The library keeps the figure and refuses what the standard would cut, and counts
otherwise:

- **A mark is counted by its category, and not by its class.** U+0E31 and U+0903 are marks of class
  0, which the standard does not count, and here count.
- **The text is counted as written, and not its NFKD.** U+0344 is one mark here and two non-starters
  there, and a text of 16 of them is read, whose NFD holds 32 marks in a row. A form can lengthen a
  run so: a counted mark gives at most 2 non-starters, and a character before the run adds at most
  3, as U+1F82 does (2 under `NFKC_CASEFOLD`, U+01D5). A character after the run adds at most 1
  mark and no non-starter: U+0E33 and U+0EB3, letters whose `NFKC`, `NFKD` and `NFKC_CASEFOLD`
  begin with U+0E4D and U+0ECD, marks of class 0. No other character that ends a run has a form
  that begins with a mark, and no form of `NFC` or `NFD` does, by the Unicode Character Database
  of every version from 15.0 to 18.0. So the most non-starters in a row that a parser puts in order
  is 63 under `NFD`, `NFKD`, `NFC` and `NFKC`, and 62 under `NFKC_CASEFOLD`, and U+1F82 followed by
  30 of U+0344 reaches 63. A port measures its cost at that text. A mark that
  a form takes out, as `NFKC_CASEFOLD` takes out U+034F, counts all the same.
- **A counted mark gives at most 3 marks**, not all of them non-starters: U+0CCB and U+0DDD under
  `NFD` and `NFKD`, U+0F77 and U+0F79 under `NFKC`, `NFKD` and `NFKC_CASEFOLD`, and from 16.0
  U+16126, U+16127 and U+16128 under `NFD` and `NFKD`. Every other mark gives 2 at most. The four of
  15.0 are `choice-marks-in-a-row.three-marks`, each under every form named; the three of 16.0 are
  in no case, since 15.0 does not assign them. U+0E33 and U+0EB3 after a run are
  `choice-marks-in-a-row.letter-after`.
- **So a value need not read again.** A text read for its run as written may have a value whose
  run, as written, passes 30, and a parser refuses that value as a text. U+FF9E, U+FF9F, U+034E and
  27 of U+0344 are 30 marks and are read; their NFKC holds 57 marks in a row, and is refused
  `MARKS_IN_A_ROW`. Only a value whose run a form lengthened past 30 is refused so: any other value
  reads again as itself. The owner chose this over judging the run a second time on the value, on
  2026-12-16. A value is a text, so a write of it is refused for the run as well. The suite states
  both: `identifiers-written` holds each value of an accepted case that reads again as itself, and
  `choice-marks-in-a-row.identifier-read` each that is refused for its run
  ([`../conformance/cases/README.md`](../conformance/cases/README.md), A write).
- **A character that is no mark but decomposes to non-starters is not counted.** U+309B and U+309C
  are no mark, and their NFKD is a space and U+3099. U+FF9E and U+FF9F are the exception, and are
  counted: on every version from 15.0 to 18.0 they are the only characters that are no mark and
  whose NFKC is marks alone.
- **A default ignorable that is no mark is passed over**, where the standard has it end a run as a
  starter. A form that removes it, and a text that holds many of them between two runs, are the
  reason.

The figures that a case of the family `choice-marks-in-a-row` holds are the same from Unicode 15.0
to 18.0, and a case whose run turns on a character that one version of those marks and another does
not is not in the suite.

**No question of its own.** The parser's refusal carries the answer. A standalone question, whether
a text has such a run and where, is not a format of the suite and not a surface of any port: it
would be one more entry point to name and keep in five ports, for what the parser's refusal gives.
This is the manager's choice of 2026-12-16, and the owner may reverse it.

## Identifier profiles

A profile is seven things: a base for Start and one for Continue, additions to each, the medial
characters, the exclusions, and a form. Each set is given as a text, whose order and repetitions
mean nothing, and is answered in the order of its code points. Nothing said, it is `XID`, `XID`,
four empty sets and `NFC`.

```
identifier := Start Continue* (Medial Continue+)*
Start      := (the Start base ∪ its additions) − the exclusions
Continue   := (the Continue base ∪ its additions) − the exclusions
Medial     := the medial characters
```

The base `XID` is `XID_Start` and `XID_Continue`, and `ID` the two `ID` properties. `ASCII` is the
members of `XID` below U+0080: the letters, and for Continue the digits and `_` too. `NONE` is
empty.

### An incoherent profile

A profile that admits nothing, or that is ambiguous, is refused when it is made. The question of its
incoherence answers everything that is wrong with it, as violations with no index, in this order:

1. `EMPTY_START_SET`, with no code point, where no character is Start.
2. `MEDIAL_ALSO_START_OR_CONTINUE` for each medial character that is Start or Continue.
3. `INVISIBLE_ADDITION` for each character of the Start additions, then of the Continue additions,
   then of the medial characters, that is default ignorable, a control (`Cc`), or a `White_Space`
   other than U+0020. An excluded one is named all the same.

Each set is gone through in the order of its code points.

### A violation

It has a rule, an index, a code point and a message. The message is each port's own. The text is
judged whole first, and then from the left, and the first thing wrong is the answer:

| Rule | Where | Index and code point |
| --- | --- | --- |
| `EMPTY` | the text is empty | none |
| `NOT_NORMALIZED` | it is not in the profile's form | none |
| `NOT_START_CHARACTER` | the first character is not Start | that character's |
| `JOINER_OUT_OF_CONTEXT` | a U+200C or U+200D after the first that is Continue, in no permitted context | the joiner's |
| `MEDIAL_AFTER_MEDIAL` | a medial character follows another | the second's |
| `NOT_IDENTIFIER_CHARACTER` | a character is neither Continue nor medial | that character's |
| `MEDIAL_AT_END` | the last character is medial | the last character's |

The joiner's context is asked of the text as it is, whatever the profile's form.

### The other questions of a profile

- **Where an identifier that starts at an index ends**: the end of the longest run from there with
  the shape above, or the index itself where no Start character stands there. A medial character is
  part of the run only where a Continue character follows it. Neither the form nor a joiner's
  context is asked. The end of the text is an index, and an index past it is the caller's error.
- **Whether a code point starts, continues or joins**: it is in Start, in Continue, or medial.
- **Whether it is in any of its sets**: any of those three.
- **Whether the profile adds it**: it is in the Start additions, the Continue additions or the
  medial characters, excluded or not.

## Security mechanisms

Each is asked of a `Unicode`, and what follows is for its version.

- **`Identifier_Status=Allowed`**: the code points that `IdentifierStatus.txt` lists as Allowed.
- **A skeleton**: UTS #39 §4. The text in NFD; from 15.1 the default ignorable code points removed;
  each character left replaced by what `confusables.txt` maps it to; and the whole in NFD again.
  Case is not folded. It is `internalSkeleton`, the name UTS #39 gives it from 16.0: text is taken
  in the order it is stored, and nothing is reordered for display.
- **Whether two texts are confusable**: their skeletons are the same and the texts are not.
- **A set of names that reports a look-alike**. It keeps the first name added of each skeleton.
  - `add` answers the name kept and the name added, where a name with that skeleton is kept already
    and is another text. The name added is then not kept. A repeat of the name kept answers
    nothing.
  - `look-alike` answers that name kept, and adds nothing.
  - Its size is the number of names kept.
- **The first two names of a list that collide**: what `add` first answers, the names added in
  order.
- **The restricted character of a text under a profile**: the first character that is not Allowed
  and that the profile does not add, as a violation, `RESTRICTED_CHARACTER`, with its index and code
  point. U+200C and U+200D are passed over, since a violation judges them.
- **`Script_Extensions`** of a code point: the set that `ScriptExtensions.txt` lists, or the
  character's `Script` alone, Common, Inherited and Unknown among them.
- **The scripts of a text**: the union of those sets, without the characters whose set holds Common
  or Inherited.

### A restriction level

The levels, the tightest first, are `ASCII_ONLY`, `SINGLE_SCRIPT`, `HIGHLY_RESTRICTIVE`,
`MODERATELY_RESTRICTIVE`, `MINIMALLY_RESTRICTIVE` and `UNRESTRICTED`. Only the last two restrict no
scripts, and only the last restricts no characters.

Each character has the augmented script set of UTS #39 §5.1. It starts as its `Script_Extensions`.
Han adds Hanb, Jpan and Kore; Hiragana and Katakana add Jpan; Hangul adds Kore; Bopomofo adds Hanb.
From 18.0 Han and Latin each add Hntl. A set that holds Common or Inherited is every script.

The level of a text is the first of these that it meets:

1. `ASCII_ONLY`: every character is below U+0080. An empty text is.
2. `SINGLE_SCRIPT`: some script is in every character's set.
3. `HIGHLY_RESTRICTIVE`: of the characters whose set has no Latin, one of Jpan, Hanb or Kore is in
   every set.
4. `MODERATELY_RESTRICTIVE`: of the same characters, one Recommended script other than Latin,
   Cyrillic and Greek is in every set.
5. `MINIMALLY_RESTRICTIVE`: anything else.

The Recommended scripts are those of UAX #31's Table 5 for the version: Arabic, Armenian, Bengali,
Cyrillic, Devanagari, Ethiopic, Georgian, Greek, Gujarati, Gurmukhi, Hangul, Han, Hebrew, Hiragana,
Katakana, Kannada, Khmer, Lao, Latin, Malayalam, Myanmar, Oriya, Sinhala, Tamil, Telugu, Thaana,
Thai and Tibetan, and Bopomofo to 16.0.

That is the scripts alone, so it never answers `UNRESTRICTED`. Asked with a profile, the level is
`UNRESTRICTED` where the text has a restricted character under that profile, and otherwise the
same.

**Whether a level admits a text** is asked in three ways:

- **Alone**: the text's level is that one or a tighter one. The last two admit every text.
- **With combinations of scripts also admitted**: as alone, or where one of the combinations covers
  the text, which is where it shares a script with the `Script_Extensions` of every character whose
  set is not every script. An empty combination covers only a text of no character. `ASCII_ONLY`
  admits ASCII alone, whatever is listed.
- **With a profile**: as alone, and, but for `UNRESTRICTED`, where the text has no restricted
  character under the profile. It is not asked whether the text is an identifier of the profile.

## What is no text, and what is the caller's error

- A lone surrogate, in a port whose strings can hold one, is a character of the category `Cs`: in no
  set but one a profile adds it to, of the script Unknown, and left as it is by every form and by a
  skeleton. A parser refuses a text that holds one.
- A byte that is part of no UTF-8 character, in a port whose strings can hold one, is a character of
  its own in the same way: of the script Unknown, and left as it is by every form and by a skeleton.
  It is in no set, not even where a profile adds U+FFFD, which is the code point that Go's `range`
  reads it as. A violation at one gives U+FFFD. Of the languages here only Go has such strings.
- Anything that is data has an answer, and none raises but in a parser's own read. What is the
  caller's error raises at once, as the language does it: an index outside the text, a level or a
  version that is none, a value of the wrong type.
