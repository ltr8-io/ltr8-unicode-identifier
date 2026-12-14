# Adding a Unicode version

A new version of Unicode is a change here first and then one in each port, each port's through its
own flow.

## Here

1. **The data files**, byte for byte as unicode.org serves them, in `ucd/<version>/`, each with its
   row in `ucd/SOURCES.txt`:
   - for every version: `IdentifierStatus.txt` and `confusables.txt` (UTS #39),
     `ScriptExtensions.txt` and `DerivedGeneralCategory.txt`. These change for characters that
     already existed, or tell one version's host from another's.
   - at the newest version alone: `ArabicShaping.txt`, `DerivedCombiningClass.txt`,
     `IndicSyllabicCategory.txt`, `DerivedNormalizationProps.txt`, `PropList.txt`,
     `DerivedCoreProperties.txt`, `Scripts.txt` and `PropertyValueAliases.txt`. What is read of
     these here has changed at new code points alone, or added names, so one copy answers every host
     for the characters it assigns. The exception is the four characters that joined
     `Other_ID_Continue`, and so `ID_Continue` and `XID_Continue`, at 15.1. They move to the new
     version's directory; the copy of `DerivedCoreProperties.txt` at 15.0.0 stays. `Scripts.txt` is
     for a port whose host answers no script, and `PropertyValueAliases.txt` names the scripts, for
     one whose host names none.
   - at the newest version alone too, `DerivedBidiClass.txt`, for a port whose language has no
     `Bidi_Class`. Its values do change for characters that already existed.
   - each file kept at the newest version alone is compared with the one it replaces, before that
     one is removed. A value that changed for a character assigned in both is added to
     [`answers.md`](answers.md), The two versions or `Bidi_Class`, since a port answers the older
     value on an older host.
2. **Read what the version changed in the rules**, not only in the data: UTS #39's revision for the
   version, and UAX #31's. A rule is its version's, as a table is. So far: a skeleton removes the
   default ignorable code points from 15.1; Bopomofo is a Recommended script to 16.0; Latin with Han
   is one writing system from 18.0; and UTS #39 §3.1.1.1's rule A1 takes no transparent character
   after a ZWNJ from 18.0, which no port has yet and is open as
   [#28](https://github.com/ltr8-io/ltr8-unicode-identifier/issues/28). A property may gain a
   character that already existed, as `XID_Continue` gained U+200C, U+200D, U+30FB and U+FF65 at
   15.1, which changes what a host of each version answers.
3. **The comparison**: the versions the drivers force are the ones every port carries
   (`FORCED` in `conformance/compare.mjs`, and each driver's own list), so the new one is forced
   once every port carries it. Texts holding characters the version adds go at the end of the
   corpus.
4. **The stated cases**: the version joins `VERSIONS` in `conformance/tools/judge.py`, and
   `NEWEST` moves to it. `python3 conformance/tools/check.py` then names each case whose answer the
   version changes. Such a case is taken out, and the README of the cases says what is left out.

## In each port

Its own `CLAUDE.md` says how, and its own flow ships it. What every port does:

- its pin moves to the commit of `main` here that holds the version's files;
- the version joins the versions carried, and the tables are regenerated from the files;
- the host is told from the others by the code points the version assigns;
- each rule that changed with the version is stated for it, in code;
- its tests pass on a host of every version carried, the new one included.

## Then

`README.md`'s table of versions carried, and a comparison on hosts of the new version once two
ports have one.
