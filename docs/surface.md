# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change.

What each question answers is in [`answers.md`](answers.md), and what a parser answers in
[`parser.md`](parser.md).

"A `Unicode`" is the object of one Unicode version, the way in to what a version's tables answer.

## The columns

**There is a Java, a TypeScript, a Python, a Go and a Rust port.** The Python column is in the idiom
of [ltr8-number](https://github.com/ltr8-io/ltr8-number/blob/main/docs/surface.md)'s in each
language. A port that changes a name changes it here too.

- **`—`** says that the port has no such entry point. A port need not have one for every row.
- **Python**: the distribution `ltr8-unicode-identifier`, imported as `ltr8.unicode_identifier`. A
  text is given by position. A question of a `Unicode` or of a profile is a method, and one of
  neither is a function of the module. A code point is a `str` of one character, as `unicodedata`
  takes it. A value with a name, such as a level or a rule, is that name as a string, of a `Literal`
  type. A refusal holds no value, and its index is into the text passed.
- **Go**: the module `ltr8.io/unicode-identifier`, whose package is `identifier`,
  which [The Go](#the-go) says more of. A code point is a `rune`. An answer that may be absent comes
  with a `bool`.
- **Rust**: the port's own names, which [The Rust](#the-rust) says more of. The crate is
  `ltr8-unicode-identifier`, with `no_std` and `alloc`. A code point is a `char`. An answer that may
  be absent is an `Option`, and every public enum is `#[non_exhaustive]`.

## A text, and an index into it

A text is a `CharSequence` in the Java and a `string` in the TypeScript. A text that is kept, or
that configures, is a `String` in the Java: a name in a set, a profile's characters, a version's
text. So is the one `form.apply(text)` takes; of a range, `form.apply` takes any `CharSequence`.

| Port             | A text                                     | An index counts    | A text that is not well formed |
| ---------------- | ------------------------------------------ | ------------------ | ------------------------------ |
| Java             | a `CharSequence`                           | UTF-16 code units  | holds a lone surrogate         |
| TypeScript       | a `string`                                 | UTF-16 code units  | holds a lone surrogate         |
| Python           | a `str`                                    | code points        | holds a lone surrogate         |
| Go               | a `string`                                 | bytes of its UTF-8 | holds bytes that are no UTF-8  |
| Rust             | a `&str`, and for a parser alone anything that gives bytes, `AsRef<[u8]>` | bytes of its UTF-8, from the start of the slice | a parser's alone can be: bytes that are no UTF-8 |

A parser refuses a text that is not well formed, at the first place that is not
([`parser.md`](parser.md), A lone surrogate). No other question refuses one, and each answers of it
as [`answers.md`](answers.md) says.

- **Python**: the refusal is at the first surrogate. The two halves of a pair beside each other in a
  `str` are two characters and no pair, so each is a lone one.
- **Go and Rust**: the refusal is at the first byte that is part of no UTF-8 character, which is
  where the part before it, all valid, ends. The rule is the one for a lone surrogate. The three
  bytes that UTF-8 would give a surrogate, `ED A0 80` for U+D800, are such bytes.
- **An index inside a character**, which a byte's can be, is a caller's error in Rust, which panics,
  as a slice of a `str` does. So is an index past the end, and `joiner_permitted` panics at the end
  too, where no character stands. The Go answers as of a byte that is no UTF-8: no identifier starts
  there, and no joiner stands there.

## The Unicode version

| Question                                   | Java                           | TypeScript                              | Python | Go | Rust |
| ------------------------------------------ | ------------------------------ | --------------------------------------- | --- | --- | --- |
| The host's version's `Unicode`             | `Unicode.runtime()`            | `unicodeRuntime()`                      | `Unicode.runtime()` | `Runtime()` | `Unicode::latest()`: the port's tables are its host |
| One version's `Unicode`, whatever the host | `Unicode.ofVersion(version)`   | `unicodeOf(version)`                    | `Unicode.of(version)` | `Of(version)`, a `*Unicode` | `Unicode::of(version)` |
| The newest carried                         | `Unicode.latest()`             | `unicodeLatest()`                       | `Unicode.latest()` | `Latest()` | `Unicode::latest()` |
| A version from its text, `"16.0"`          | `UnicodeVersion.of(text)`      | `unicodeVersionOf(text)`                | the text is the version; `Unicode.of` refuses another with `ValueError` | `ParseVersion(text)`, and an `error` | `text.parse::<UnicodeVersion>()`, a `Result` whose error is `ParseVersionError` |
| The versions carried                       | `UnicodeVersion.values()`      | `UNICODE_VERSIONS`                      | `UNICODE_VERSIONS` | `Versions()` | `UnicodeVersion::ALL` |
| Which version a `Unicode` is of            | `unicode.version()`            | `unicode.version`                       | `unicode.version` | `unicode.Version()` | `unicode.version()` |
| What the host carries, and how it was told | —                              | `hostUnicodeVersion()`, `detectUnicodeVersion(…)`, `describeHostUnicode()`, `hostJudgement(…)` | `unicodedata.unidata_version`, the standard library's | `HostVersion()`, the newest version carried that `unicode.Version` is not older than | — |

## Character properties

Asked of the host, so of the host's version, and of no `Unicode`.

| Question                                 | Java                                 | TypeScript                       | Python | Go | Rust |
| ---------------------------------------- | ------------------------------------ | -------------------------------- | --- | --- | --- |
| `XID_Start`, `XID_Continue`              | `Unicode.isXidStart`, `isXidContinue` | `isXidStart`, `isXidContinue`    | `is_xid_start`, `is_xid_continue` | `IsXIDStart`, `IsXIDContinue` | `is_xid_start`, `is_xid_continue` |
| `ID_Start`, `ID_Continue`                | `Unicode.isIdStart`, `isIdContinue`  | `isIdStart`, `isIdContinue`      | `is_id_start`, `is_id_continue` | `IsIDStart`, `IsIDContinue` | `is_id_start`, `is_id_continue` |
| `Default_Ignorable_Code_Point`           | `Unicode.isDefaultIgnorable`         | `isDefaultIgnorable`             | `is_default_ignorable` | `IsDefaultIgnorable` | `is_default_ignorable` |
| `White_Space`, `Pattern_White_Space`     | `Unicode.isWhitespace`, `isPatternWhitespace` | `isWhitespace`, `isPatternWhitespace` | `is_whitespace`, `is_pattern_whitespace` | `IsWhitespace`, `IsPatternWhitespace` | `is_whitespace`, `is_pattern_whitespace` |
| `Joining_Type`                           | `Unicode.joiningType` → `JoiningType` | `joiningType` → its name         | `joining_type` → its name | `JoiningTypeOf` → `JoiningType` | `joining_type` → `JoiningType` |
| `Canonical_Combining_Class=Virama`       | `Unicode.isVirama`                   | `isVirama`                       | `is_virama` | `IsVirama` | `is_virama` |
| The joiners                              | `Unicode.ZWNJ`, `Unicode.ZWJ`        | `ZWNJ`, `ZWJ`                    | `ZWNJ`, `ZWJ`, each a `str` | `ZWNJ`, `ZWJ`, each a `rune` | `ZWNJ`, `ZWJ`, each a `char` |
| Whether a joiner stands in a permitted context (UTS #39 §3.1.1.1) | `Unicode.joinerPermitted(text, index)` | `joinerPermitted(text, index)` | `joiner_permitted(text, index)` | `JoinerPermitted(text, index)` | `joiner_permitted(text, index)` |
| The same within a range of a text        | `Unicode.joinerPermitted(text, from, to, index)` | —                    | — | a slice of the text | a slice of the text |
| The script of a code point               | `Character.UnicodeScript.of`, the JDK's | `scriptOf(codePoint)`          | `script_of(character)` | `ScriptOf(r)` | `Script::of(character)` |
| A script from its name                   | `Character.UnicodeScript.forName`, the JDK's | `scriptNamed(name)`       | `script_named(name)` → its name or `None` | `ScriptNamed(name)`, and whether there is one | `name.parse::<Script>()`, a `Result` whose error is `ParseScriptError` |
| `General_Category` | `Character.getType`, the JDK's | `\p{…}` of a regular expression, the language's | `unicodedata.category`, the standard library's | `unicode`'s tables, the standard library's | `general_category(character)` → `GeneralCategory` |
| `Bidi_Class` | `Character.getDirectionality`, the JDK's, which is -1 for a character it does not assign, where the file gives a default | — | `unicodedata.bidirectional`, the standard library's, which is `''` for one | `BidiClassOf(r)` → `BidiClass` | `bidi_class(character)` → `BidiClass` |

## Normalization forms

The forms are `NONE`, `NFC`, `NFD`, `NFKC`, `NFKD`, `NFKC_CASEFOLD` and `ASCII_CASEFOLD`.

| Question                        | Java                                    | TypeScript                 | Python | Go | Rust |
| ------------------------------- | --------------------------------------- | -------------------------- | --- | --- | --- |
| Text in a form                  | `form.apply(text)`                      | `normalize(form, text)`    | `normalize(form, text)` | `form.Apply(text)` | `form.apply(text)` → `Cow<str>` |
| Whether text is in a form       | `form.isNormalized(text)`               | `isNormalized(form, text)` | `is_normalized(form, text)` | `form.IsNormalized(text)` | `form.is_normalized(text)` |
| The same of a range of a text   | `form.isNormalized(text, from, to)`     | —                          | — | a slice of the text | a slice of the text |
| Text in a form, of a range of a text | `form.apply(text, from, to)`, of any `CharSequence`, as `form.apply` answers the range's own text | — | — | a slice of the text | a slice of the text |
| NFC, NFKC, NFKC_Casefold        | `Unicode.nfc`, `nfkc`, `nfkcCasefold`   | `nfc`, `nfkc`, `nfkcCasefold` | `normalize('NFC', text)`, and so on | `NFC.Apply(text)`, and so on | `Normalization::Nfc.apply(text)`, and so on |
| NFD, NFKD, the ASCII fold       | `Normalization.NFD.apply`, and so on    | `nfd`, `nfkd`, `asciiCasefold` | `normalize('NFD', text)`, and so on | `NFD.Apply(text)`, and so on | `Normalization::Nfd.apply(text)`, and so on |
| Whether text is NFC             | `Normalization.NFC.isNormalized(text)`  | `isNfc(text)`              | `is_normalized('NFC', text)` | `NFC.IsNormalized(text)` | `Normalization::Nfc.is_normalized(text)` |

Go's `Apply` and `IsNormalized` answer by UAX #15 for a run of marks of any length, as every port
does. `golang.org/x/text/unicode/norm` cuts a run after 30, and
[`adding-a-port.md`](adding-a-port.md#a-long-run-of-marks-in-go) says how the port answers past it.

## Identifier profiles (UAX #31)

The bases are `XID`, `ID`, `ASCII` and `NONE`.

| Question                                   | Java                                         | TypeScript                               | Python | Go | Rust |
| ------------------------------------------ | -------------------------------------------- | ---------------------------------------- | --- | --- | --- |
| A profile, refused if incoherent           | `Unicode.identifierProfile()…build()`        | `identifierProfile(declaration)`         | `IdentifierProfile(...)`, every part by keyword | `NewProfile(ProfileOptions{...})`, and an `error`; `Profile{}` is the default one | `IdentifierProfile::builder()` ... `.build()`, a `Result`; `IdentifierProfile::default()` |
| A profile unchecked                        | —                                            | `identifierProfileOf(declaration)`       | — | — | — |
| What is incoherent about one               | `builder.incoherence()`                      | `profileIncoherence(profile)`            | `error.violations`, of the `IncoherentProfileError` raised | `Violations`, of the `*ProfileError` | `error.violations()`, of the `IncoherentProfile` |
| What a profile is made of                  | `startBase()`, `continueBase()`, `startAdd()`, `continueAdd()`, `medial()`, `exclude()`, `normalization()` | the members of the same names | `start_base`, `continue_base`, `start_add`, `continue_add`, `medial`, `exclude`, `normalization` | `StartBase`, `ContinueBase`, `StartAdd`, `ContinueAdd`, `Medial`, `Exclude`, `Normalization`, fields of `ProfileOptions`, which `profile.Options()` answers | `start_base()`, `continue_base()`, `start_add()`, `continue_add()`, `medial()`, `exclude()`, `normalization()` |
| What is wrong with a text as an identifier | `profile.violation(text)`                    | `identifierViolation(profile, text)`     | `profile.violation(text)` → a `Violation` or `None` | `profile.Violation(text)`, and whether there is one | `profile.violation(text)` → `Option<Violation>` |
| The same of a range of a text              | `profile.violation(text, from, to)`          | —                                        | — | a slice of the text | a slice of the text |
| Where an identifier starting at an index ends | `profile.identifierEnd(text, from)`       | `identifierEnd(profile, text, from)`     | `profile.identifier_end(text, index)` | `profile.IdentifierEnd(text, from)` | `profile.identifier_end(text, from)` |
| The same in text that ends at an index     | `profile.identifierEnd(text, from, to)`      | —                                        | — | a slice of the text | a slice of the text |
| Whether a code point starts, continues, joins | `profile.isStart`, `isContinue`, `isMedial` | `profileStart`, `profileContinue`, `profileMedial` | `profile.is_start`, `is_continue`, `is_medial` | `profile.IsStart`, `IsContinue`, `IsMedial` | `profile.is_start`, `is_continue`, `is_medial` |
| Whether a code point is in any of its sets | `profile.isIdentifierCharacter(codePoint)`   | `profileAdmits(profile, codePoint)`      | `profile.is_identifier_character(character)` | `profile.IsIdentifierCharacter(r)` | `profile.is_identifier_character(character)` |
| Whether the profile itself adds a code point | `profile.adds(codePoint)`                  | `profileAdds(profile, codePoint)`        | `profile.adds(character)` | `profile.Adds(r)` | `profile.adds(character)` |
| A refusal                                  | `Violation(rule, index, codePoint, message)` | a record of the same four members        | `Violation`: `rule`, `index`, `code_point`, `message`, `None` where there is no index or code point | `Violation{Rule, Index, CodePoint}`, -1 where there is none, and `String()` | `Violation`: `rule`, `index`, `code_point`, each of the last two an `Option`, and `Display`, which shows no character |

## Security mechanisms (UTS #39), of a `Unicode`

The levels are `ASCII_ONLY`, `SINGLE_SCRIPT`, `HIGHLY_RESTRICTIVE`, `MODERATELY_RESTRICTIVE`,
`MINIMALLY_RESTRICTIVE` and `UNRESTRICTED`.

| Question                                      | Java                                             | TypeScript                             | Python | Go | Rust |
| --------------------------------------------- | ------------------------------------------------ | -------------------------------------- | --- | --- | --- |
| `Identifier_Status=Allowed`                   | `isIdentifierAllowed(codePoint)`                 | the same                               | `is_identifier_allowed(character)` | `IsIdentifierAllowed(r)` | `is_identifier_allowed(character)` |
| A skeleton                                    | `skeleton(text)`                                 | the same                               | `skeleton(text)` | `Skeleton(text)` | `skeleton(text)` |
| Whether two texts are confusable              | `confusable(first, second)`                      | the same                               | `confusable(first, second)` | `Confusable(first, second)` | `confusable(first, second)` |
| A set of names that reports a look-alike      | `confusableScope()` → `add`, `lookAlike`, `size` | the same                               | `confusable_scope()` → `add`, `look_alike`, `len()` | `NewConfusableScope()` → `Add`, `LookAlike`, `Len` | `confusable_scope()` → `add`, `look_alike`, `len` |
| The first two names of a list that collide    | `firstCollision(names)`                          | the same                               | `first_collision(names)` | `FirstCollision(names)`, and whether there is one | `first_collision(names)` |
| The first character a profile admits and UTS #39 restricts | `restrictedCharacter(text, profile)` | the same                              | `restricted_character(text, profile)` | `RestrictedCharacter(text, profile)`, and whether there is one | `restricted_character(text, &profile)` |
| `Script_Extensions`                           | `scriptExtensions(codePoint)`                    | the same                               | `script_extensions(character)` → a `frozenset` | `ScriptExtensions(r)` → a sorted `[]Script` | `script_extensions(character)` → `&'static [Script]` |
| The scripts of a text                         | `scripts(text)`                                  | the same                               | `scripts(text)` → a `frozenset` | `Scripts(text)` → a sorted `[]Script` | `scripts(text)` → a `Vec<Script>`, in the order of `Script` |
| The restriction level of a text               | `restrictionLevel(text)`, `restrictionLevel(text, profile)` | `restrictionLevel(text, profile?)` | `restriction_level(text, profile=None)` | `RestrictionLevel(text)`, `RestrictionLevelIn(text, profile)` | `restriction_level(text)`, `restriction_level_in(text, &profile)` |
| Whether a level admits a text                 | `admits(level, text)`, with combinations of scripts also admitted, or with a profile | `admits(level, text, also?)` | `admits(level, text)`, with `also=` or `profile=`, and never both | `Admits(level, text)`, `AdmitsAlso(level, text, also)`, `AdmitsIn(level, text, profile)` | `admits(level, text)`, `admits_also(level, text, also)`, `also` a `&[&[Script]]`, `admits_in(level, text, &profile)` |
| The same of a range of a text                 | `restrictedCharacter`, `scripts`, `restrictionLevel` and `admits` with `from, to` after the text | — | — | a slice of the text | a slice of the text |
| What a level restricts                        | `level.restrictsScripts()`, `restrictsCharacters()` | `restrictsScripts(level)`, `restrictsCharacters(level)` | `restricts_scripts(level)`, `restricts_characters(level)` | `level.RestrictsScripts()`, `RestrictsCharacters()` | `level.restricts_scripts()`, `restricts_characters()` |
| The levels in order                           | `RestrictionLevel.values()`                      | `RESTRICTION_LEVELS`                   | `RESTRICTION_LEVELS` | the order of the constants | the order of `RestrictionLevel`; `RestrictionLevel::ALL` |

## A parser of identifiers

The Java has it by
[ltr8-unicode-identifier-java#29](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/29)
and the TypeScript by
[ltr8-unicode-identifier-typescript#17](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/17),
and the Python, the Go and the Rust in their first implementations. Every port refuses a text over
the input ceiling and more than 30 marks in a row as limits, and counts the value for `minLength`
and `maxLength`. Every port's 1.1.0 holds it. A syntax refusal's index is into the text passed, and
no refusal holds the value
([#58](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/58)).

The Java's `main` holds a format, `IdentifierFormat`, in place of its parser, since
[ltr8-unicode-identifier-java#51](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/51),
which no release holds; the Java column below is of it. The TypeScript's `main` holds one too,
`IdentifierFormat`, made by `identifierFormat`, since
[ltr8-unicode-identifier-typescript#38](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/38),
which no release holds; the TypeScript column below is of it, and its 1.1.0 holds the parser,
`identifierParser`. The Python's `main` holds one too, `IdentifierFormat`, since
[ltr8-unicode-identifier-python#15](https://github.com/ltr8-io/ltr8-unicode-identifier-python/pull/15),
which no release holds; the Python column below is of it, and its 1.1.0 holds the parser,
`IdentifierParser`. The Go's `main` holds one too, `Format`, made by `NewFormat`, since
[ltr8-unicode-identifier-go#19](https://github.com/ltr8-io/ltr8-unicode-identifier-go/pull/19),
and the Rust's `main` holds `IdentifierFormat`, since
[ltr8-unicode-identifier-rust#14](https://github.com/ltr8-io/ltr8-unicode-identifier-rust/pull/14),
which no release holds; their columns below are of them, and their 1.1.0 holds the parsers, `Parser`
and `IdentifierParser`. A format reads as the parser did, and answers the same for the same text.

| Question                                   | Java                                         | TypeScript                               | Python | Go | Rust |
| ------------------------------------------ | -------------------------------------------- | ---------------------------------------- | --- | --- | --- |
| A parser of a profile                      | `IdentifierFormat.builder().profile(profile)…build()`, an `IdentifierFormat`; `IdentifierFormat.STANDARD` is of the default profile and lengths | `identifierFormat({ profile, … })`, an `IdentifierFormat`, whose profile is the default unless it is set; `STANDARD_IDENTIFIER_FORMAT` is of the default profile and lengths | `IdentifierFormat(profile=..., min_length=..., max_length=..., read_refusal=..., write_refusal=...)`, an `IdentifierFormat`, every option by keyword, whose profile is `IdentifierProfile()` unless it is set; `IdentifierFormat.STANDARD` is of the default profile and lengths | `NewFormat(Options{Profile: profile, ...})`, a `*Format` and an `error`, an `*OptionError`; `Standard` is of the default profile and lengths | `IdentifierFormat::builder().profile(profile)` ... `.build()`, a `Result` whose error is `ParserBuildError`; `IdentifierFormat::default()` is of the default profile and lengths |
| The least length of a value in code points, 0 by default | `.minLength(long)` | `minLength`                              | `min_length` | `MinLength`, an `*int64` field of `Options`, nil where it is not set | `min_length(u64)` |
| The greatest, 256 by default and 2,048 at most | `.maxLength(long)` | `maxLength`                              | `max_length` | `MaxLength`, an `*int64` field of `Options`, nil where it is not set | `max_length(u64)` |
| The identifier a text is, or the refusal raised | `format.readIdentifier(text)` → `String`, the value; `format.readString(text)` → the text as given | `format.read(text)` → `string`, the value; `format.readString(text)` → the text as given | `format.read(text)` → `str`, the value; `format.read_str(text)` → the text as given | `format.Parse(text)`, a `string`, the value, and an `error`; `format.ParseString(text)`, the text as given | `format.read(text)` → `Result<Cow<str>, IdentifierParserError>`, the value; `format.read_str(text)` → the text as given, borrowed |
| The identifier, or nothing                 | `format.tryReadIdentifier(text)`, `tryReadString(text)` → `Optional<String>`; neither calls the refusal | `format.tryRead(text)`, `tryReadString(text)` → `string` or `undefined`; neither calls the refusal | `format.try_read(text)`, `try_read_str(text)` → `str` or `None`; neither calls the refusal | `format.TryParse(text)`, `TryParseString(text)` → a `string` and a `bool`; neither calls the refusal | `format.try_read(text)`, `try_read_str(text)` → an `Option`; neither makes an error |
| Whether a text reads                       | `format.isValid(text)`, which calls no refusal | `format.isValid(text)`, which calls no refusal | `format.is_valid(text)`, which calls no refusal | `format.Valid(text)`, which calls no refusal | `format.is_valid(text)` |
| The same of a range of a text              | each read, try read, `isValid` and `isWritable` with `from, to` after the text | each read, try read, `isValid` and `isWritable` with `from, to` after the text, and of `readValue` after the value function | `pos` and `endpos` after the text, of each read, try read, `is_valid` and `is_writable`, and of `read_value` and `try_read_value` after the value function | `ParseRange`, `ParseBytes` and the same of each read, try read and `Valid`, with `from, to` after the text, each index into the whole text | a slice of the text or of its bytes, each read taking either |
| A value of the caller's own                | `format.readValue(text, value)` → `T`, what `value` makes of the identifier, and `tryReadValue(text, value)` → `Optional<T>` | `format.readValue(text, value)` → `T`, what `value` makes of the identifier, and `tryReadValue(text, value)` → `T` or `undefined` | `format.read_value(text, value)` → `T`, what `value` makes of the identifier, and `try_read_value(text, value)` → `T` or `None` | `ParseValue(format, text, value)`, a `V` and an `error`, what `value` makes of the identifier, and `TryParseValue(format, text, value)`, a `V` and a `bool`; a `Range` and a `Bytes` of each | `format.read_value(text, value)` → `Result<V, IdentifierParserError>`, what the closure makes of the text and the identifier, and `try_read_value(text, value)` → `Option<V>` |
| A value function that answers the host's null (ltr8-io-standards `docs/project-model.md`, A format, The reads) | `readValue` and `tryReadValue` throw a `NullPointerException` whose message is `the value function answered null` | `readValue` and `tryReadValue` throw a `TypeError`, of `null` and of `undefined` | `read_value` and `try_read_value` raise a `TypeError` | none: `ParseValue` and `TryParseValue` answer the `nil` beside a nil `error` or `true`, which tell it from a refusal | none: `read_value` answers an `Option`'s `None` as `Ok(None)`, and `try_read_value` as `Some(None)`, which tell it from a refusal |
| The refusal, answered without an exception | none: a read that refuses throws. The caller's `ReadRefusal`, set by `Builder.readRefusal`, is handed the refusal as data, its rule, index, constraint, count, bound or limit, and the format throws the exception it answers | none: a read that refuses throws. The caller's `readRefusal`, an option of `identifierFormat`, is handed the refusal as data, its rule, index, constraint, count, bound or limit, and the format throws the error it answers | none: a read that refuses raises. The caller's `ReadRefusal`, the keyword `read_refusal` of `IdentifierFormat`, is handed the refusal as data, its rule, index, value, constraint, count, bound or limit, and the format raises the exception it answers | the `error` of `Parse`, which the caller's `ReadRefusal`, the field of `Options`, makes where it is given one, handed the refusal as data, its rule, index, value, constraint, count, bound or limit | the `Err` of `read` |
| The refusal that raises as `parse` does    | `ReadRefusal.throwing()`, and `WriteRefusal.throwing()`, each a format's where it is given none | `IDENTIFIER_READ_REFUSAL` and `IDENTIFIER_WRITE_REFUSAL`, frozen, each a format's where it is given none | `IdentifierFormat.DEFAULT_READ_REFUSAL` and `DEFAULT_WRITE_REFUSAL`, each a format's where it is given none | a nil `ReadRefusal` and `WriteRefusal`, the library's errors | — |
| The words of a refusal, for a message of the caller's | `ReadRefusal.detail(rule, index)`, `e.detail()`, and `profile.explain(rule, codePoint)`, why the profile refuses under a rule | — | `str(error)` | `err.Error()` | `Display` of the error, which shows no character of the text |
| What a parser was made with                | `profile()`, `minLength()`, `maxLength()`, and `maxLengthCeiling()`, 2,048, the greatest `maxLength` the builder takes | `format.options`, frozen, every default filled in | `format.profile`, `min_length`, `max_length` | `format.Profile()`, `MinLength()`, `MaxLength()`, each length an `int64` | `format.profile()`, `min_length()`, `max_length()`, each length a `u64` |
| Why a text is no identifier: the rule      | `e.rule()`, a `Violation.Rule`               | `error.rule`, a `ViolationRule`          | `error.rule` | `err.Rule` | `rule`, a `Rule` |
| Where, in the text passed, whether or not the form changed it | `e.index()`, in UTF-16 units | `error.index`, in UTF-16 units | `error.index`, in code points, from the start of the text and not of `pos` | `err.Index`, in bytes | `index`, in bytes |
| The value, and where in it the character refused is | `ReadRefusal.syntax` and `WriteRefusal.syntax` are given `value`, an `Optional<String>`, empty where the form left the text as it was, and `valueIndex`, -1 where there is no value; no refusal holds either | `readRefusal.syntax` and `writeRefusal.syntax` are given `value`, a `string`, `undefined` where the form left the text as it was, and `valueIndex`, `undefined` where there is no value; no refusal holds either | `ReadRefusal.syntax` and `WriteRefusal.syntax` are given `value`, a `str`, `None` where the form left the text as it was, and `value_index`, an `int`, `None` where there is no value; no refusal holds either | `ReadRefusal.Syntax` and `WriteRefusal.Syntax` are given `value`, a `string`, `""` where the form left the text as it was, and `valueIndex`, an `int`, -1 there; no refusal holds either | none held: `profile.normalization().apply(text)`, and `profile.violation(&value)` |
| Which length refused a text                | `e.constraint()`: `MIN_LENGTH`, `MAX_LENGTH`; `e.bound()`, the `minLength` or `maxLength` figure; `e.count()`, the value's code points, which `ReadRefusal.length` and `WriteRefusal.length` are given as `count`, beside the bound | `error.constraint`: `'MIN_LENGTH'`, `'MAX_LENGTH'`; `error.bound?`, a `number`, the `minLength` or `maxLength` figure; `error.count?`, a `number`, the value's code points, which `readRefusal.length` and `writeRefusal.length` are given as `count`, beside the bound | `error.constraint`: `'MIN_LENGTH'`, `'MAX_LENGTH'`; `error.bound`, the figure a length was held to; `error.count`, an `int`, the value's code points, or `None` for an error made with none, which `ReadRefusal.length` and `WriteRefusal.length` are given as `count`, beside the bound | `err.Constraint`: `MinLength`, `MaxLength`; `err.Bound`, an `int64`, the figure; `err.Count`, an `int64`, the value's code points, which `ReadRefusal.Length` and `WriteRefusal.Length` are given as `count`, beside the bound | `IdentifierParserError::Length`: `constraint`, `Constraint::MinLength` or `MaxLength`; `count`, a `u64`, the value's code points; `bound`, a `u64`, the figure |
| A text over the input ceiling of 8,192 code points, a limit | `IdentifierLimitException`, an `IdentifierParserException`: `limit()`, `INPUT_LENGTH`; `bound()`, 8192; `index()` | `IdentifierLimitError`, a `RangeError`: `limit`, `'INPUT_LENGTH'`; `bound`, a `number`, 8192; `index`, the 8,193rd code point's, in UTF-16 units as every index of the TypeScript is; a caller's `limit` refusal is handed the same three | `IdentifierLimitError`, an `IdentifierParserError` and so a `ValueError`, beside `IdentifierSyntaxError` and `IdentifierConstraintError`: `error.limit`, `'INPUT_LENGTH'`, a `Limit`; `error.bound`, an `int`, 8192; `error.index`, an `int`, the 8,193rd code point's, in code points, from the start of the text passed and not of its range | `*LimitError`, a `ParserError`: `Limit`, `LimitInputLength`, the text `INPUT_LENGTH`; `Bound`, an `int64`, 8192, or -1 where a caller built the error with none; `Index`, the byte where the 8,193rd code point starts, counted in bytes as every index of the Go is | `IdentifierParserError::Limit`: `limit`, a `Limit`, `Limit::InputLength`, named `INPUT_LENGTH` by `name()`; `bound`, a `u64`, 8192; `index`, a `usize`, the byte where the 8,193rd code point starts, counted in bytes as every index of the Rust is |
| A text with more than 30 marks in a row, a limit | `IdentifierLimitException`: `limit()`, `MARKS_IN_A_ROW`; `bound()`, 30; `index()`, the run's first mark | `IdentifierLimitError`: `limit`, `'MARKS_IN_A_ROW'`; `bound`, 30; `index`, the run's first mark, in UTF-16 units; a caller's `limit` refusal is handed the same three | `IdentifierLimitError`: `error.limit`, `'MARKS_IN_A_ROW'`; `error.bound`, 30; `error.index`, an `int`, the run's first mark, in code points, from the start of the text passed and not of its range | `*LimitError`: `Limit`, `LimitMarksInARow`, the text `MARKS_IN_A_ROW`; `Bound`, 30; `Index`, the byte where the run's first mark starts | `IdentifierParserError::Limit`: `limit`, `Limit::MarksInARow`, named `MARKS_IN_A_ROW` by `name()`; `bound`, 30; `index`, the byte where the run's first mark starts |

A parser refuses for three kinds of cause, each its own kind of refusal: a text that is no
identifier, a value whose length a constraint declines, and a text that is more than the parser
reads, a limit that no option moves. There are two limits. The input ceiling of 8,192 code points
carries the reason `INPUT_LENGTH`, the index of the 8,193rd code point, and the figure 8,192 as
data. More than 30 marks in a row carries `MARKS_IN_A_ROW`, the index of the run's first mark in the
unit of the port's strings, and the figure 30. Neither holds any of the text. `minLength` and
`maxLength` count the value that the form makes, and the input ceiling counts the text as it is
given ([`parser.md`](parser.md), What a length counts). Each port names the limit's refusal in its
own cell above, and the base its refusals share permits it.

A caution for Java callers. A `switch` statement over `Limit` with no `default` compiles, and
silently skips a reason added later, as it would have skipped `MARKS_IN_A_ROW` had that been added
after `INPUT_LENGTH`. Only a
`switch` expression is made to list every reason, and fails to compile where one is missing. A
caller that names the reasons uses an expression.

A text is a `CharSequence` in the Java, as of every question that judges one.

| Value                              | Java                                                       | TypeScript                                | Python | Go | Rust |
| ---------------------------------- | ---------------------------------------------------------- | ----------------------------------------- | --- | --- | --- |
| A parser                           | `IdentifierFormat` | `IdentifierFormat`                        | `IdentifierFormat` | `*Format` | `IdentifierFormat` |
| What it is made with               | `IdentifierFormat.Builder` | `IdentifierFormatOptions`                 | the keywords of `IdentifierFormat` | `Options` | `IdentifierFormatBuilder` |
| The error of a text that is no identifier | `IdentifierSyntaxException`, an `IdentifierParserException` | `IdentifierSyntaxError`, a `SyntaxError` | `IdentifierSyntaxError`, an `IdentifierParserError`, which is a `ValueError` | `*SyntaxError` | `IdentifierParserError::Syntax` |
| The error of a refused length      | `IdentifierConstraintException`, an `IdentifierParserException` | `IdentifierConstraintError`, a `RangeError` | `IdentifierConstraintError`, an `IdentifierParserError` | `*ConstraintError` | `IdentifierParserError::Length` |
| The option that refused it         | `IdentifierConstraintException.Constraint`                 | `IdentifierConstraint`; `error.bound?`, a `number`, the figure a length was held to, and `error.count?`, a `number`, the value's code points | `error.constraint`, a `Constraint`, `error.bound`, the figure a length was held to, an `int`, and `error.count`, the value's code points, an `int` or `None` | `Constraint`, `Bound`, the figure a length was held to, and `Count`, the value's code points, each an `int64` | `constraint`, a `Constraint`, `count`, the value's code points, and `bound`, the figure a length was held to, each a `u64` |
| Every refusal of a parse | `IdentifierParserException`, sealed, an `IllegalArgumentException`: the syntax, constraint and limit exceptions, and no other; a `switch` over it needs no default. A read and a write throw the same three | `IdentifierParserError`, the type `IdentifierSyntaxError \| IdentifierConstraintError \| IdentifierLimitError`, and `isIdentifierParserError(e)`, a guard that stands for catching the base: `instanceof` narrows over the union, and a later minor version may add a kind, so a caller keeps a default arm | `IdentifierParserError`, a `ValueError`: an `IdentifierSyntaxError`, an `IdentifierConstraintError` or an `IdentifierLimitError`, and no other | `ParserError`, an interface that `*SyntaxError`, `*ConstraintError` and `*LimitError` alone implement, the target of `errors.As`; a type switch over it has a `default` | `IdentifierParserError`, the enum of `Syntax`, `Length` and `Limit`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| What makes a caller's own value    | `IdentifierValue<T>`, a function of the caller's: `of(text, from, to, value)` | `IdentifierValue<T>`, a function of the caller's: `(text, from, to, value) => T` | `IdentifierValue[T]`, a protocol of the caller's: `(text, pos, endpos, identifier, /) -> T` | `Value[V]`, a function of the caller's: `func(text string, from, to int, identifier string) V` | a closure of the caller's, `FnOnce(&str, Cow<str>) -> V`, handed the text and the identifier |
| A refusal without an exception     | `IdentifierFormat.ReadRefusal`, of the caller's, every method required: `syntax(text, from, to, format, rule, index, value, valueIndex)`, `length(text, from, to, format, constraint, count, bound)` and `limit(text, from, to, format, limit, bound, index)`, each index into the caller's text; and `IdentifierFormat.WriteRefusal`, the same three of a write: `syntax(text, format, rule, index, value, valueIndex)`, `length(format, constraint, count, bound)`, handed no text, and `limit(text, format, limit, bound, index)` | `IdentifierReadRefusal`, of the caller's, every method required: `syntax(text, from, to, format, rule, index, value, valueIndex)`, `length(text, from, to, format, constraint, count, bound)` and `limit(text, from, to, format, limit, bound, index)`, each index into the caller's text; and `IdentifierWriteRefusal`, the same three of a write: `syntax(text, format, rule, index, value, valueIndex)`, `length(format, constraint, count, bound)`, handed no text, and `limit(text, format, limit, bound, index)` | `IdentifierFormat.ReadRefusal`, a protocol of the caller's, every method required: `syntax(text, pos, endpos, fmt, rule, index, value, value_index)`, `length(text, pos, endpos, fmt, constraint, count, bound)` and `limit(text, pos, endpos, fmt, limit, bound, index)`, each index into the caller's text; and `IdentifierFormat.WriteRefusal`, the same three of a write: `syntax(text, fmt, rule, index, value, value_index)`, `length(fmt, constraint, count, bound)`, handed no text, and `limit(text, fmt, limit, bound, index)` | `ReadRefusal`, an interface of the caller's: `Syntax(text, from, to, f, rule, index, value, valueIndex)`, `Length(text, from, to, f, constraint, count, bound)` and `Limit(text, from, to, f, limit, bound, index)`, each index a byte of the caller's text; and `WriteRefusal`, the same three of a write: `Syntax(text, f, rule, index, value, valueIndex)`, `Length(f, constraint, count, bound)`, handed no text, and `Limit(text, f, limit, bound, index)`; a nil one is the library's errors | none: the same `IdentifierParserError` |

### A write

A format writes a text, as given, where its read reads it, and refuses it where the read refuses
it, for the same reason at the same index, or the same constraint with the same count. The
identifier a read answers is a text, and is written as one; where its form lengthened a run of
marks past 30, the write refuses it as `MARKS_IN_A_ROW`
([`../conformance/cases/README.md`](../conformance/cases/README.md), A write). The Java and the
TypeScript have it on their `main`, in no release, and so have the Python, by
[ltr8-unicode-identifier-python#15](https://github.com/ltr8-io/ltr8-unicode-identifier-python/pull/15),
the Go, by
[ltr8-unicode-identifier-go#19](https://github.com/ltr8-io/ltr8-unicode-identifier-go/pull/19), and
the Rust, by
[ltr8-unicode-identifier-rust#14](https://github.com/ltr8-io/ltr8-unicode-identifier-rust/pull/14).

| Question | Java, on `main` | TypeScript, on `main` | Python, on `main` | Go, on `main` | Rust, on `main` |
| --- | --- | --- | --- | --- | --- |
| A text written, or the refusal raised | `format.write(sink, text)`, appending to a `StringBuilder`, which a refused write leaves as it was | `format.write(text)` → `string` | `format.write(text)` → `str`, the text as given; it takes no range | `format.Append(dst, text)`, a `[]byte` and an `error`, appending to `dst`, which a refused write answers as it was | `format.write(sink, text)`, a `Result<(), IdentifierParserError>`, appending to a `String` or a `Vec<u8>`, which a refused write leaves as it was |
| Whether a text would be written | `format.isWritable(text)`, as `isValid` answers | `format.isWritable(text)`, as `isValid` answers | `format.is_writable(text)`, with `pos` and `endpos` of a range, as `is_valid` answers | `format.Writable(text)`, as `Valid` answers | `format.is_writable(text)`, as `is_valid` answers |
| The refusal of a write, without an exception | what the format's `WriteRefusal`, set by `Builder.writeRefusal`, answers | what the format's `writeRefusal`, an `IdentifierWriteRefusal`, answers | what the format's `WriteRefusal`, the keyword `write_refusal`, answers | the `error` that the format's `WriteRefusal`, the field of `Options`, makes, or the library's where it is given none | the `Err` |

## The types

A value a question takes or gives. Where the Java has an enum the TypeScript has the constant's
name as a string, and where the Java has a class or a record the TypeScript has a plain record.

The rules a refusal names are `EMPTY`, `NOT_NORMALIZED`, `NOT_START_CHARACTER`,
`JOINER_OUT_OF_CONTEXT`, `MEDIAL_AFTER_MEDIAL`, `NOT_IDENTIFIER_CHARACTER`, `MEDIAL_AT_END`,
`RESTRICTED_CHARACTER`, `EMPTY_START_SET`, `MEDIAL_ALSO_START_OR_CONTINUE` and
`INVISIBLE_ADDITION`.

Every port calls what a refusal names a `rule`, where the other ltr8 libraries call it a `reason`:
a syntax refusal holds its `rule`, and a caller's `syntax` refusal, in each port that takes one, is
handed a `rule`. It is this library's word for a rule of UAX #31 and UTS #39, and it stays.

| Value                                       | Java                                      | TypeScript                                    | Python | Go | Rust |
| ------------------------------------------- | ----------------------------------------- | --------------------------------------------- | --- | --- | --- |
| The object of one Unicode version           | `Unicode`                                 | `Unicode`                                     | `Unicode` | `Unicode` | `Unicode` |
| A version carried                           | `UnicodeVersion`                          | `UnicodeVersion`, its text: `'16.0'`          | `UnicodeVersion`, its text: `'16.0'` | `Version`, its text: `"16.0"` | `UnicodeVersion`: `V16_0` |
| What detecting the host's version finds     | —                                         | `DetectedUnicodeVersion`: `version`, `carried` | — | — | — |
| A normalization form                        | `Normalization`                           | `Normalization`                               | `Normalization`, its name: `'NFC'` | `Normalization`: `NFC`, the zero value, `NFD`, `NFKC`, `NFKD`, `NFKCCasefold`, `ASCIICasefold`, `NoNormalization` | `Normalization`: `Nfc`, `NfkcCasefold`, `None` and so on |
| A base                                      | `IdentifierProfile.Base`                  | `IdentifierBase`                              | `Base`, its name: `'XID'` | `Base`: `XID`, the zero value, `ID`, `ASCII`, `NoBase` | `Base`: `Xid`, `Id`, `Ascii`, `None` |
| A profile                                   | `IdentifierProfile`                       | `IdentifierProfile`                           | `IdentifierProfile` | `Profile` | `IdentifierProfile` |
| What a profile is declared by               | `IdentifierProfile.Builder`               | `IdentifierProfileDeclaration`                | the keywords of `IdentifierProfile` | `ProfileOptions` | `IdentifierProfileBuilder` |
| A refusal                                   | `Violation`                               | `Violation`                                   | `Violation` | `Violation` | `Violation` |
| The rule a refusal names                    | `Violation.Rule`                          | `ViolationRule`                               | `Rule`, its name: `'EMPTY'` | `Rule`: `RuleEmpty`, whose text is the name above | `Rule`: `Empty`, whose `Display` is the name above |
| A joining type                              | `JoiningType`                             | `JoiningType`                                 | `JoiningType`, its name | `JoiningType`: `DualJoining`, whose text is the name | `JoiningType`: `DualJoining` |
| A general category | — | — | — | — | `GeneralCategory`: `UppercaseLetter` |
| A bidirectional class | — | — | — | `BidiClass`: `RightToLeft`, whose text is its long name | `BidiClass`: `RightToLeft` |
| A restriction level                         | `RestrictionLevel`                        | `RestrictionLevel`                            | `RestrictionLevel`, its name | `RestrictionLevel`: `ASCIIOnly`, whose text is the name | `RestrictionLevel`: `AsciiOnly` |
| A script                                    | `Character.UnicodeScript`, the JDK's      | `ScriptId`, its long name: `'Old_Italic'`     | `str`, its long name: `'Old_Italic'` | `Script`, its long name: `"Old_Italic"` | `Script`, whose `name()` is its long name: the property's 179 values, and none of Hanb, Hntl, Jpan and Kore |
| A combination of scripts a caller also admits | `Set<Character.UnicodeScript>`          | `ScriptCombination`, a list of `ScriptId`     | a collection of script names | `[]Script` | `&[Script]`, in a `&[&[Script]]` of them |
| A set of names that reports a look-alike    | `ConfusableScope`                         | `ConfusableScope`                             | `ConfusableScope` | `ConfusableScope` | `ConfusableScope` |
| Two names that collide                      | `ConfusableScope.Collision(first, second)` | `ConfusableCollision`, the same two members  | `Collision`: `first`, `second` | `Collision{First, Second}` | `Collision`: `first`, `second`, each a `String` |

## The Rust

The Rust's column follows the proposal, and every name the proposal gives is the port's. It
settles what the proposal left unsaid:

- **`admits_also` takes `&[&[Script]]`**: a list of combinations, each a `&[Script]`, as the Java
  takes a list of sets.
- **`Script` holds the property's 179 values**, `Common`, `Inherited` and `Unknown` among them, and
  none of Hanb, Hntl, Jpan and Kore. Those four are UTS #39's augmented scripts, and decide a level
  within the library: no question answers one.
- **`read` answers a `Cow<str>`**, as the proposal's `parse` does: the text itself, borrowed, where
  it is in the profile's form, and what the form made of it where it is not.
- **Every public enum is `#[non_exhaustive]`**, and so are each variant of `IdentifierParserError`,
  the structs `Violation` and `Collision`, and the errors `ParseVersionError` and
  `ParseScriptError`: a `match` on one has an arm for the rest, and no caller makes one.
- **`joiner_permitted` and `identifier_end` panic** on an index that is no character's start, as a
  slice of a `str` does. `joiner_permitted` panics at the end of the text, and `identifier_end` past
  it.
- **The errors.** `IdentifierParserError` is `Syntax { rule, index }`,
  `Length { constraint, count, bound }` or `Limit { limit, bound, index }`, and a `Syntax` index is
  into the text as given. An incoherent
  profile is an `IncoherentProfile`, whose `violations()` list what is wrong in order. Options that
  make no parser are a `ParserBuildError`: `MaxLengthOutOfRange` or `MinLengthAboveMaxLength`. A
  text that names no version is a `ParseVersionError`, and one that names no script a
  `ParseScriptError`. Each is a `core::error::Error`.
- **No `Display` and no `Debug` shows a character of the text.** A `Violation` holds its
  `code_point` in a field, which a caller reads by name.
- **`Collision`** holds `first` and `second`, each a `String`.

It has some public items that the proposal does not name: `UnicodeVersion::text()`, and `Display`
and `FromStr` of a `UnicodeVersion` and of a `Script`; `Rule::name()` and `Display`, the names
above; `Constraint::name()`, `min_length` and `max_length`, the names of the options;
`Limit::name()`, `INPUT_LENGTH` or `MARKS_IN_A_ROW`; `Normalization::ALL`; and `ConfusableScope::is_empty`. Every type
is `Clone`, `Eq` and `Hash`, but for the two builders, which are not `Hash`, and a
`ConfusableScope`, which is neither `Eq` nor `Hash`.

## The Go

The Go's column follows the proposal, and settles what the proposal left unsaid:

- **A length not set is nil.** `MinLength` and `MaxLength` of `Options` are each an `*int64`, so a
  0 is a length set: `NewFormat` refuses a `MaxLength` of 0, as it refuses any below 1. Two
  formats do not compare with `==`, and are compared by their accessors.
- **A refusal holds no text.** `*SyntaxError` is `Rule` and `Index`, which is into the text passed.
  No message, `%v`, `%+v`, `%#v` or `json.Marshal` of one holds a character of the text. A
  `Violation` holds the `CodePoint` it found as a field, and prints none. An index that is none is
  -1.
- **`Of`, `Latest` and `Runtime` give a pointer to a copy**, so that nothing is shared and decoding
  into a field changes no other `Unicode`. The zero `Unicode` is the Unicode of 15.0 and the zero
  `ConfusableScope` is of the host's. `HostVersion()` is the version `Runtime` stands for.
- **A text that is no UTF-8 is refused like a lone surrogate**, at its first byte. An index inside a
  character is read as a byte that is no UTF-8. `JoinerPermitted` panics at the end of the text,
  where no character stands, and `IdentifierEnd` past it.
- **`Script`** is the long name of the script, a string, of a table of 18.0 that the characters the
  Go assigns narrow.
- **`LookAlike`** answers the name kept of a skeleton where it is another text than the one asked
  of, and never the name itself.
- **A named value has a text form.** `String`, `MarshalText` and `UnmarshalText` of a
  `Normalization`, a `Base`, a `Rule`, a `Constraint`, a `RestrictionLevel`, a `JoiningType`, a
  `BidiClass`, a `Version` and a `Unicode`. A `Profile` and a `ConfusableScope` have no field to
  write, so their `MarshalText` and `UnmarshalText` answer `ErrNoText`, and `UnmarshalText` refuses
  a text of more than 256 bytes. A `Format` has no text form and no `MarshalText`: it is made of
  options.
- **Its one dependency is `golang.org/x/text`**, for the forms. A `*ProfileError` holds what is
  wrong with a profile as its field `Violations`, and a `Constraint` has `String()`.
