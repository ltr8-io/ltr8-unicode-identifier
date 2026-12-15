---
name: conformance
description:
  Compare the ports of ltr8-unicode-identifier on hosts of one Unicode version, and deal with what
  the comparison finds - run it, read it, reduce a difference, settle it by the standard, and get
  it fixed in the port that is wrong or listed as deliberate. Use when asked whether the ports
  agree or are aligned, before a port's release, after a change to an answer the ports share, when
  a port or a Unicode version is added, or when a port's behaviour is in doubt.
---

# Compare the ports

`conformance/README.md` says what is asked and how a driver answers. This is what to do.

## 1. Run it

```bash
node -p process.versions.unicode                       # what the Node on the path carries
ls ~/.sdkman/candidates/java/                          # the JDKs at hand
# the hosts are in conformance/README.md, The hosts
JAVA_HOME=<a JDK of that version> conformance/run.sh java typescript go python
```

On hosts of 18.0, name the Rust as well: `conformance/run.sh java typescript rust`. The Rust
carries 18.0 alone, whatever its compiler, so a run that names no port ends `2` on any other
version.

It builds each port **as it stands in its working tree**, so say which commit each was at and
whether its tree was clean. `0`: the ports differ only as `docs/differences.md` says. `1`: they
differ otherwise. `2`: no comparison was made, which is never reported as agreement.

Report the hosts, the Unicode version, the count of deliberate differences under each rule, and
every other difference. Say which versions' hosts were not to be had: agreement on 16.0 says
nothing of 17.0.

## 2. A difference

1. **Reduce it.** The line names the text by its number, which is its line of `corpus.txt`, and
   the question. Find the shortest text that still differs, and the code points that matter. Ask
   each port directly, outside the driver, to rule the driver out.
2. **Read the standard**, for the Unicode version asked: the section, the rule's number, the
   definition. Quote it. Fetch the text; do not answer from memory, and do not answer from what
   either port's comments say the standard says.
3. **Decide which port is wrong**, or that both are, or that each is right for its host. Not by
   which is older, published, or agreed with by a third.
4. **Record it**: an issue here, with the reduction, both answers and the quotation, labelled
   `conformance` and with each port that is wrong.
5. **Get it fixed** in each port that is wrong: the work given to a worker with `/port-work`, and
   a pull request there that names this issue. The fix's test is the reduction, shown to fail
   without the fix.
6. **Run the comparison again** on the working trees before a pull request merges, and on `main`
   after the merges.

## 3. A difference that is right

Where each port is right for its host, or the difference is a language's idiom, it is deliberate
only once written down, in one change:

- an entry of `docs/differences.md`: what differs, why, whether it changes an answer;
- where it changes an answer, a rule in `conformance/compare.mjs` naming the entry, allowing that
  difference and nothing wider. Show that it is no wider: the run's count under the rule is the
  count the entry gives.

A rule is never added to make a run pass.

## 4. The corpus

A defect the comparison missed, found some other way, becomes a text: added in `corpus.mjs`, at the
end, with `node conformance/corpus.mjs` to regenerate. The comparison then holds every port to it.

A defect of the parser of identifiers becomes a stated case too, which each port's own test then
reads: added in `conformance/tools/write_cases.py`, at the end of its group, where its answer is one
from Unicode 15.0 to 18.0.
[`conformance/cases/README.md`](../../../conformance/cases/README.md) says how its answer is worked
out. It is never copied from a port.

## 5. A new driver

`conformance/README.md`, A driver. It is done when the comparison passes against the other ports,
and a planted difference in its output is reported.
