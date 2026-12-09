# Backlog — ltr8-unicode-identifier

Outstanding work that belongs to no single port, and nothing else: every entry is something someone
could pick up. An item that ships comes out entirely, and a won't-do is not an entry. Work on one
port alone is that port's backlog or its issues.

## Before the TypeScript's first version

- [ ] **The TypeScript's script list is Unicode 17.0's while its tables carry 18.0.** `src/script.ts`
      lists the scripts by name, a JavaScript host naming none; its own test fails on a host with a
      script the list lacks. Unicode 18.0 adds Jurchen, Proto_Cuneiform and Seal. The names are
      `PropertyValueAliases.txt`'s, in `ucd/18.0.0/`.
- [ ] **The TypeScript's release workflow does not state the npm it needs.** `npm stage` needs npm
      11.15.0 or later, and which npm the workflow's Node brings is unverified.

## The ports read what this repository holds

- [ ] **Each port takes the data files from `ucd/` here.** The Java carries its own copy under
      `src/tables/resources`, and the TypeScript fetches the Java at a pinned commit to read that
      copy. Until each pins a commit of this repository, `scripts/check-ucd.sh` holds the copies
      equal. How the Java's build reads files it does not carry is the design to settle first: its
      tests read them, and its build fetches nothing today.
- [ ] **Each port's `CLAUDE.md` names this repository**, for what it shares with the others. The
      TypeScript's says it is written against the Java and that its tests are the Java's, which is
      its history and not its rule: no port is the reference.

## The comparison

- [ ] **Hosts of Unicode 18.0 have not been compared.** Java 28 carries it; Node 24.23.0 and
      26.14.0 carry 17.0, and a Node of 18.0 is still to be found. Which Unicode version a Node
      carries is asked of the Node (`node -p process.versions.unicode`); the Java port's
      `UnicodeVersion` says which Java ships which.
- [ ] **The comparison does not run in CI.** It needs every port checked out and built, and a host
      of one Unicode version for each.
- [ ] **Expected answers that come from no port.** Agreement between ports finds where they differ,
      and a mistake two ports share passes. Unicode publishes test files for some of what is
      answered (`NormalizationTest.txt` for the forms; UTS #39 publishes none for skeletons or
      levels): answers derived from the data files by a small independent program would stand where
      agreement stands now.
- [ ] **The TypeScript's tests have not been read against the Java's, test by test.** The
      comparison covers the answers; it does not show a behaviour one port pins and the other
      leaves unpinned.

## Releases waiting on the owner's word

- [ ] **Java 1.0.1**, which carries the `NFKC_CASEFOLD` fix.
- [ ] **TypeScript 1.0.0**, its first: staged by the owner, signed in, the package having no
      trusted publisher until it exists.
