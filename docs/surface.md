# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port, under the name its row gives. A name a port adds or changes is
added or changed here in the same change.

"A `Unicode`" is the object of one Unicode version, the way in to what a version's tables answer.

A text is a `CharSequence` in the Java and a `string` in the TypeScript. A text that is kept, or
that configures, is a `String` in the Java: a name in a set, a profile's characters, a version's
text. So is the one `form.apply` takes.

## The Unicode version

| Question                                   | Java                           | TypeScript                              |
| ------------------------------------------ | ------------------------------ | --------------------------------------- |
| The host's version's `Unicode`             | `Unicode.runtime()`            | `unicodeRuntime()`                      |
| One version's `Unicode`, whatever the host | `Unicode.ofVersion(version)`   | `unicodeOf(version)`                    |
| The newest carried                         | `Unicode.latest()`             | `unicodeLatest()`                       |
| A version from its text, `"16.0"`          | `UnicodeVersion.of(text)`      | `unicodeVersionOf(text)`                |
| The versions carried                       | `UnicodeVersion.values()`      | `UNICODE_VERSIONS`                      |
| Which version a `Unicode` is of            | `unicode.version()`            | `unicode.version`                       |
| What the host carries, and how it was told | —                              | `hostUnicodeVersion()`, `detectUnicodeVersion(…)`, `describeHostUnicode()`, `hostJudgement(…)` |

## Character properties

Asked of the host, so of the host's version, and of no `Unicode`.

| Question                                 | Java                                 | TypeScript                       |
| ---------------------------------------- | ------------------------------------ | -------------------------------- |
| `XID_Start`, `XID_Continue`              | `Unicode.isXidStart`, `isXidContinue` | `isXidStart`, `isXidContinue`    |
| `ID_Start`, `ID_Continue`                | `Unicode.isIdStart`, `isIdContinue`  | `isIdStart`, `isIdContinue`      |
| `Default_Ignorable_Code_Point`           | `Unicode.isDefaultIgnorable`         | `isDefaultIgnorable`             |
| `White_Space`, `Pattern_White_Space`     | `Unicode.isWhitespace`, `isPatternWhitespace` | `isWhitespace`, `isPatternWhitespace` |
| `Joining_Type`                           | `Unicode.joiningType` → `JoiningType` | `joiningType` → its name         |
| `Canonical_Combining_Class=Virama`       | `Unicode.isVirama`                   | `isVirama`                       |
| The joiners                              | `Unicode.ZWNJ`, `Unicode.ZWJ`        | `ZWNJ`, `ZWJ`                    |
| Whether a joiner stands in a permitted context (UTS #39 §3.1.1.1) | `Unicode.joinerPermitted(text, index)` | `joinerPermitted(text, index)` |
| The same within a range of a text        | `Unicode.joinerPermitted(text, from, to, index)` | —                    |
| The script of a code point               | `Character.UnicodeScript.of`, the JDK's | `scriptOf(codePoint)`          |
| A script from its name                   | `Character.UnicodeScript.forName`, the JDK's | `scriptNamed(name)`       |

## Normalization forms

The forms are `NONE`, `NFC`, `NFD`, `NFKC`, `NFKD`, `NFKC_CASEFOLD` and `ASCII_CASEFOLD` in both.

| Question                        | Java                                    | TypeScript                 |
| ------------------------------- | --------------------------------------- | -------------------------- |
| Text in a form                  | `form.apply(text)`                      | `normalize(form, text)`    |
| Whether text is in a form       | `form.isNormalized(text)`               | `isNormalized(form, text)` |
| The same of a range of a text   | `form.isNormalized(text, from, to)`     | —                          |
| NFC, NFKC, NFKC_Casefold        | `Unicode.nfc`, `nfkc`, `nfkcCasefold`   | `nfc`, `nfkc`, `nfkcCasefold` |
| NFD, NFKD, the ASCII fold       | `Normalization.NFD.apply`, and so on    | `nfd`, `nfkd`, `asciiCasefold` |
| Whether text is NFC             | `Normalization.NFC.isNormalized(text)`  | `isNfc(text)`              |

## Identifier profiles (UAX #31)

The bases are `XID`, `ID`, `ASCII` and `NONE` in both.

| Question                                   | Java                                         | TypeScript                               |
| ------------------------------------------ | -------------------------------------------- | ---------------------------------------- |
| A profile, refused if incoherent           | `Unicode.identifierProfile()…build()`        | `identifierProfile(declaration)`         |
| A profile unchecked                        | —                                            | `identifierProfileOf(declaration)`       |
| What is incoherent about one               | `builder.incoherence()`                      | `profileIncoherence(profile)`            |
| What a profile is made of                  | `startBase()`, `continueBase()`, `startAdd()`, `continueAdd()`, `medial()`, `exclude()`, `normalization()` | the members of the same names |
| What is wrong with a text as an identifier | `profile.violation(text)`                    | `identifierViolation(profile, text)`     |
| The same of a range of a text              | `profile.violation(text, from, to)`          | —                                        |
| Where an identifier starting at an index ends | `profile.identifierEnd(text, from)`       | `identifierEnd(profile, text, from)`     |
| The same in text that ends at an index     | `profile.identifierEnd(text, from, to)`      | —                                        |
| Whether a code point starts, continues, joins | `profile.isStart`, `isContinue`, `isMedial` | `profileStart`, `profileContinue`, `profileMedial` |
| Whether a code point is in any of its sets | `profile.isIdentifierCharacter(codePoint)`   | `profileAdmits(profile, codePoint)`      |
| Whether the profile itself adds a code point | `profile.adds(codePoint)`                  | `profileAdds(profile, codePoint)`        |
| A refusal                                  | `Violation(rule, index, codePoint, message)` | a record of the same four members        |

## Security mechanisms (UTS #39), of a `Unicode`

The levels are `ASCII_ONLY`, `SINGLE_SCRIPT`, `HIGHLY_RESTRICTIVE`, `MODERATELY_RESTRICTIVE`,
`MINIMALLY_RESTRICTIVE` and `UNRESTRICTED` in both.

| Question                                      | Java                                             | TypeScript                             |
| --------------------------------------------- | ------------------------------------------------ | -------------------------------------- |
| `Identifier_Status=Allowed`                   | `isIdentifierAllowed(codePoint)`                 | the same                               |
| A skeleton                                    | `skeleton(text)`                                 | the same                               |
| Whether two texts are confusable              | `confusable(first, second)`                      | the same                               |
| A set of names that reports a look-alike      | `confusableScope()` → `add`, `lookAlike`, `size` | the same                               |
| The first two names of a list that collide    | `firstCollision(names)`                          | the same                               |
| The first character a profile admits and UTS #39 restricts | `restrictedCharacter(text, profile)` | the same                              |
| `Script_Extensions`                           | `scriptExtensions(codePoint)`                    | the same                               |
| The scripts of a text                         | `scripts(text)`                                  | the same                               |
| The restriction level of a text               | `restrictionLevel(text)`, `restrictionLevel(text, profile)` | `restrictionLevel(text, profile?)` |
| Whether a level admits a text                 | `admits(level, text)`, with combinations of scripts also admitted, or with a profile | `admits(level, text, also?)` |
| The same of a range of a text                 | `restrictedCharacter`, `scripts`, `restrictionLevel` and `admits` with `from, to` after the text | — |
| What a level restricts                        | `level.restrictsScripts()`, `restrictsCharacters()` | `restrictsScripts(level)`, `restrictsCharacters(level)` |
| The levels in order                           | `RestrictionLevel.values()`                      | `RESTRICTION_LEVELS`                   |

## A parser of identifiers

[`parser.md`](parser.md) says what it answers. The Java has it by
[ltr8-unicode-identifier-java#29](https://github.com/ltr8-io/ltr8-unicode-identifier-java/pull/29)
and the TypeScript by
[ltr8-unicode-identifier-typescript#17](https://github.com/ltr8-io/ltr8-unicode-identifier-typescript/pull/17),
and no release holds it yet.

| Question                                   | Java                                         | TypeScript                               |
| ------------------------------------------ | -------------------------------------------- | ---------------------------------------- |
| A parser of a profile                      | `IdentifierParser.builder(profile)…build()`  | `identifierParser({ profile, … })`       |
| The least length of a text in UTF-8 bytes, 0 by default | `.minLength(int)`                            | `minLength`                              |
| The greatest, 256 by default and 2,048 at most | `.maxLength(int)`                        | `maxLength`                              |
| The identifier a text is, or the refusal raised | `parser.parse(text)` → `String`         | `parser.parse(text)` → `string`          |
| The identifier, or nothing                 | `parser.tryParse(text)` → `Optional<String>` | `parser.tryParse(text)` → `string` or `undefined` |
| Whether a text reads                       | `parser.isValid(text)`                       | `parser.isValid(text)`                   |
| The same of a range of a text              | each of `parse`, `tryParse`, `isValid` and `read` with `from, to` after the text | —                                        |
| A value of the caller's own                | `parser.parse(text, value, refusal)` → `T`, what `value` makes of the identifier | —              |
| The refusal, answered without an exception | the same call, what `refusal` answers where the text is refused | `parser.refusal(text)` → a record, or `undefined` where the text reads |
| The parser with those two functions bound once | `parser.reader(value, refusal)`, then `reader.read(text)` | —                           |
| The refusal that raises as `parse` does    | `IdentifierRefusal.throwing()`               | —                                        |
| The words of a refusal, for a message of the caller's | `IdentifierRefusal.detail(text, from, to, rule, index, value)`, and `e.detail()` | — |
| What a parser was made with                | `profile()`, `minLength()`, `maxLength()`    | `parser.options`, frozen, every default filled in |
| Why a text is no identifier: the rule      | `e.rule()`, a `Violation.Rule`               | `error.rule`, a `ViolationRule`          |
| Where                                      | `e.index()`                                  | `error.index`                            |
| The value the index is into, where normalizing changed the text | `e.value()` → `Optional<String>` | `error.value`, or `undefined` |
| Which length refused a text                | `e.constraint()`: `MIN_LENGTH`, `MAX_LENGTH` | `error.constraint`: `'MIN_LENGTH'`, `'MAX_LENGTH'` |

A text is a `CharSequence` in the Java, as of every question that judges one.

| Value                              | Java                                                       | TypeScript                                |
| ---------------------------------- | ---------------------------------------------------------- | ----------------------------------------- |
| A parser                           | `IdentifierParser`                                         | `IdentifierParser`                        |
| What it is made with               | `IdentifierParser.Builder`                                 | `IdentifierParserOptions`                 |
| The error of a text that is no identifier | `IdentifierSyntaxException`, an `IllegalArgumentException` | `IdentifierSyntaxError`, a `SyntaxError` |
| The error of a refused length      | `IdentifierConstraintException`, an `IllegalArgumentException` | `IdentifierConstraintError`, a `RangeError` |
| The option that refused it         | `IdentifierConstraintException.Constraint`                 | `IdentifierConstraint`                    |
| What makes a caller's own value    | `IdentifierValue<T>`, a function of the caller's: `of(text, from, to, value)` | —                      |
| A parser with its functions bound  | `IdentifierReader<T>`: `read(text)`, `read(text, from, to)`, `parser()` | —                            |
| A refusal without an exception     | `IdentifierRefusal<T>`, a function of the caller's: `syntax(text, from, to, rule, index, value)`, and `constraint(text, from, to, constraint)`, which throws unless overridden | `IdentifierRefusal`, which is `IdentifierSyntaxRefusal`, `{ rule, index, value? }`, or `IdentifierConstraintRefusal`, `{ constraint }` |

## The types

A value a question takes or gives. Where the Java has an enum the TypeScript has the constant's
name as a string, and where the Java has a class or a record the TypeScript has a plain record.

The rules a refusal names are `EMPTY`, `NOT_NORMALIZED`, `NOT_START_CHARACTER`,
`JOINER_OUT_OF_CONTEXT`, `MEDIAL_AFTER_MEDIAL`, `NOT_IDENTIFIER_CHARACTER`, `MEDIAL_AT_END`,
`RESTRICTED_CHARACTER`, `EMPTY_START_SET`, `MEDIAL_ALSO_START_OR_CONTINUE` and
`INVISIBLE_ADDITION` in both.

| Value                                       | Java                                      | TypeScript                                    |
| ------------------------------------------- | ----------------------------------------- | --------------------------------------------- |
| The object of one Unicode version           | `Unicode`                                 | `Unicode`                                     |
| A version carried                           | `UnicodeVersion`                          | `UnicodeVersion`, its text: `'16.0'`          |
| What detecting the host's version finds     | —                                         | `DetectedUnicodeVersion`: `version`, `carried` |
| A normalization form                        | `Normalization`                           | `Normalization`                               |
| A base                                      | `IdentifierProfile.Base`                  | `IdentifierBase`                              |
| A profile                                   | `IdentifierProfile`                       | `IdentifierProfile`                           |
| What a profile is declared by               | `IdentifierProfile.Builder`               | `IdentifierProfileDeclaration`                |
| A refusal                                   | `Violation`                               | `Violation`                                   |
| The rule a refusal names                    | `Violation.Rule`                          | `ViolationRule`                               |
| A joining type                              | `JoiningType`                             | `JoiningType`                                 |
| A restriction level                         | `RestrictionLevel`                        | `RestrictionLevel`                            |
| A script                                    | `Character.UnicodeScript`, the JDK's      | `ScriptId`, its long name: `'Old_Italic'`     |
| A combination of scripts a caller also admits | `Set<Character.UnicodeScript>`          | `ScriptCombination`, a list of `ScriptId`     |
| A set of names that reports a look-alike    | `ConfusableScope`                         | `ConfusableScope`                             |
| Two names that collide                      | `ConfusableScope.Collision(first, second)` | `ConfusableCollision`, the same two members  |
