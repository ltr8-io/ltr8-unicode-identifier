# Releasing

A minor or major release is of the project version, in every port, and a patch is one port's. Each
port releases to its language's registry, by the steps in that port's `CLAUDE.md`. What is common
is here.

## The project version

- **The ports agree on `MAJOR.MINOR`, and the patch is each port's own.** Every port at `1.0.x`
  has the same surface and gives the answers of the suite at `1.0`, on hosts of one Unicode
  version, but for the differences [`differences.md`](differences.md) lists, and a comparison that
  passed between the commits released. The project version is that `MAJOR.MINOR`.
- **A minor or major version is released in every port together.** It changes what a caller sees:
  a feature, a member of a closed set, or an answer the suite asks for. A port with nothing to
  change still releases the number.
- **A patch is one port's.** It is a fix to a defect against the suite, to the cost or to the
  build, or packaging that its language alone needs and that breaks no dependent, such as a Cargo
  feature that is on by default. It changes nothing of the surface and no answer the suite asks
  for. It is released in that port alone and moves no other port's number.
- **The comparison at project version `MAJOR.MINOR` is this repository at the tag
  `vMAJOR.MINOR.0`**, with the data files and the list of differences as they stand there. The
  hub's patch stays 0, and a patch of a port moves no tag here.
- **A prerelease is a port's own** and claims no alignment with the others. Its spelling is its
  ecosystem's: `-SNAPSHOT` in Maven, `1.0.2-rc.0` on npm.
- **A new port joins at the current `MAJOR.MINOR`**, at a patch of its own, normally `.0` and
  higher where its registry already holds that number, once the comparison passes. The Python, the
  Go and the Rust have released nothing.
- **`README.md`'s table is the record** of what each port has released.

## The rules every port keeps

- **A published version is permanent**, on Maven Central and on npm alike, and on every registry a
  new port joins. A Go module has no registry step at all: a pushed tag is the release, so a minor
  or major version is not tagged until every port of the project is ready, and a patch is tagged
  when that port is ready. No step of a release is taken without the owner's word for that version
  of that port, and the word for one port is not the word for the next.
- **Only the owner publishes.** What an agent does ends at a version held by the registry and
  shown to nobody: a validated deployment on Maven Central, a staged version on npm.
- **No credential is stored in a repository**, and none is printed or exported into a shell.
- **A release is of a tagged commit on `main`**, `v<version>`, whose CI passed.

## Before the release

1. Every issue in the version's milestone has its fix merged in each port it names.
2. The comparison passes between the commits to be released, on hosts of each Unicode version
   that has a pair of hosts, and the report says which versions had none. The run names its
   ports: `conformance/run.sh java typescript`, and `conformance/run.sh java typescript rust` on
   hosts of 18.0, the one version the Rust carries.
3. Every difference is an entry of [`differences.md`](differences.md).
4. [`surface.md`](surface.md) has the names the version fixes. Before a port's first version its
   names are free; after it, a rename is a major version.

## The release

Each port by its own Releasing section, on the owner's word for that version of that port:

| Port       | Registry      | Its steps                                                 |
| ---------- | ------------- | --------------------------------------------------------- |
| Java       | Maven Central | `ltr8-unicode-identifier-java/CLAUDE.md`, Releasing       |
| TypeScript | npm           | `ltr8-unicode-identifier-typescript/CLAUDE.md`, Releasing |
| Python     | PyPI          | `ltr8-unicode-identifier-python/CLAUDE.md`, Releasing     |
| Go         | none: a tag   | `ltr8-unicode-identifier-go/CLAUDE.md`, Releasing         |
| Rust       | crates.io     | `ltr8-unicode-identifier-rust/CLAUDE.md`, Releasing       |

## After

1. `README.md`'s tables name the version each port has released and the commits compared.
2. For a minor or major version, this repository is tagged `vMAJOR.MINOR.0`, on the owner's word.
   A patch moves no tag here.
3. Each issue of the milestone is closed, and the milestone with them.

A port reads the data files from `ucd/` here at a pinned commit and from no other port, so one
port's release moves nothing in another.
