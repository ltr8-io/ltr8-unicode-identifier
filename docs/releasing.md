# Releasing

A release is of the project version, in every port: each port's to its language's registry, by the
steps in that port's `CLAUDE.md`. What is common is here.

## The project version

- **There is one project version, `X.Y.Z`.** The same version means the same answers in every
  port on hosts of one Unicode version, but for the differences [`differences.md`](differences.md)
  lists, and a comparison that passed between the commits released.
- **A release is cut across all ports together.** A port with nothing to change still releases
  that number, and a fix that touches one port alone still moves the project's version.
- **The comparison at project version `X.Y.Z` is this repository at the tag `vX.Y.Z`**, with the
  data files and the list of differences as they stand there.
- **A prerelease is a port's own** and claims no alignment with the others. Its spelling is its
  ecosystem's: `-SNAPSHOT` in Maven, `1.0.2-rc.0` on npm.
- **A new port joins at the current project version**, once the comparison passes. Python
  has no port yet, and the Go and the Rust have released nothing.

## The rules every port keeps

- **A published version is permanent**, on Maven Central and on npm alike, and on every registry a
  new port joins. A Go module has no registry step at all: a pushed tag is the release, so its tag
  waits until every port of the project is ready. No step of a release is
  taken without the owner's word for that version of that port, and the word for one port is not
  the word for the next.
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
| Rust       | crates.io     | `ltr8-unicode-identifier-rust/CLAUDE.md`, Releasing, whose steps are not written yet |

## After

1. `README.md`'s tables name the version each port has released and the commits compared.
2. This repository is tagged `vX.Y.Z`, on the owner's word.
3. Each issue of the milestone is closed, and the milestone with them.

A port reads the data files from `ucd/` here at a pinned commit and from no other port, so one
port's release moves nothing in another.
