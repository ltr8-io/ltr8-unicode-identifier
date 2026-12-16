"""
The Python port's driver: what conformance/README.md asks of every port, answered by the library.

    python -I driver.py <port directory> <mode> <output file> <corpus.txt> <declarations.json>
        <lengths.json>

<mode> is version, texts, incoherence, codepoints or parser. Every index the library gives is in
code points, and is written here in UTF-16 units, as the other ports' are.
"""

import json
import sys
import unicodedata
from pathlib import Path

ZWNJ, ZWJ = "\u200c", "\u200d"
PORT, MODE, OUTPUT, CORPUS, DECLARATIONS, LENGTHS = sys.argv[1:7]
sys.path.insert(0, str(Path(PORT) / "src"))

import ltr8.unicode_identifier as L  # noqa: E402

out = open(OUTPUT, "w", encoding="utf-8", newline="\n")


def w(line: str) -> None:
    out.write(line + "\n")


def units(text: str) -> list[int]:
    data = text.encode("utf-16-le", "surrogatepass")
    return [int.from_bytes(data[i : i + 2], "little") for i in range(0, len(data), 2)]


def hexed(text: str) -> str:
    return "-" if not text else " ".join(f"{u:x}" for u in units(text))


def from_units(values: list[int], split: int | None = None) -> str:
    """The text of the units: a pair is one character, but for the pair that starts at `split`."""
    out_text: list[str] = []
    i = 0
    while i < len(values):
        u = values[i]
        if (
            0xD800 <= u < 0xDC00
            and i + 1 < len(values)
            and 0xDC00 <= values[i + 1] < 0xE000
            and i != split
        ):
            out_text.append(chr(0x10000 + ((u - 0xD800) << 10) + (values[i + 1] - 0xDC00)))
            i += 2
        else:
            out_text.append(chr(u))
            i += 1
    return "".join(out_text)


def at(text: str, index: int) -> int:
    """The UTF-16 offset of a code point index."""
    return sum(2 if ord(c) > 0xFFFF else 1 for c in text[:index])


VERSIONS = ["15.0", "15.1", "16.0", "17.0", "18.0"]
U = [L.Unicode.of(v) for v in VERSIONS]
FORMS = ["NONE", "NFC", "NFD", "NFKC", "NFKD", "NFKC_CASEFOLD", "ASCII_CASEFOLD"]
LEVELS = L.RESTRICTION_LEVELS
P = [
    L.IdentifierProfile(),
    L.IdentifierProfile(start_add="_", normalization="NFKC_CASEFOLD"),
    L.IdentifierProfile(start_base="ASCII", continue_base="ASCII", medial="-."),
    L.IdentifierProfile(
        start_base="NONE", continue_base="NONE", start_add="$", continue_add="$0", medial="."
    ),
    L.IdentifierProfile(start_base="ID", continue_base="ID", exclude="_", normalization="NFD"),
    L.IdentifierProfile(medial=" ", normalization="NONE"),
    L.IdentifierProfile(continue_add="\u01c0-", normalization="NFKC"),
]


def corpus() -> list[str]:
    lines = [ln for ln in Path(CORPUS).read_text(encoding="utf-8").split("\n") if ln]
    return ["" if ln == "-" else from_units([int(h, 16) for h in ln.split(" ")]) for ln in lines]


def viol(v: "L.Violation | None", text: str) -> str:
    if v is None:
        return "-"
    index = -1 if v.index is None else at(text, v.index)
    code_point = -1 if v.code_point is None else ord(v.code_point)
    return f"{v.rule}@{index}:{code_point}"


def scr(names: "frozenset[str]") -> str:
    return ",".join(sorted(n.upper() for n in names))


def bits(f: "object") -> str:
    return "".join("1" if f(level) else "0" for level in LEVELS)  # type: ignore[operator]


C1 = [["Latin", "Cyrillic"]]
C2 = [["Latin", "Greek"], ["Han", "Thai"]]
C3: list[list[str]] = [[]]


def ends_of(p: "L.IdentifierProfile", t: str) -> str:
    values = units(t)
    ends = []
    for start in range(len(values) + 1):
        inside = (
            0 < start < len(values)
            and 0xDC00 <= values[start] < 0xE000
            and (0xD800 <= values[start - 1] < 0xDC00)
        )
        if inside:
            split = from_units(values, start - 1)
            index = len(from_units(values[:start], start - 1))
            ends.append(at(split, p.identifier_end(split, index)))
        else:
            index = len(from_units(values[:start]))
            ends.append(at(t, p.identifier_end(t, index)))
    return ",".join(map(str, ends))


if MODE == "version":
    w(unicodedata.unidata_version.rsplit(".", 1)[0])  # the host's own, whatever the port carries
elif MODE == "texts":
    texts = corpus()
    for i, t in enumerate(texts):
        forms = " | ".join(hexed(L.normalize(f, t)) for f in FORMS)
        w(f"{i} forms {forms}")
        w(f"{i} isnorm " + "".join("1" if L.is_normalized(f, t) else "0" for f in FORMS))
        direct = " | ".join(
            hexed(L.normalize(f, t))
            for f in ("NFC", "NFD", "NFKC", "NFKD", "NFKC_CASEFOLD", "ASCII_CASEFOLD")
        )
        w(f"{i} direct {direct} {1 if L.is_normalized('NFC', t) else 0}")
        for k, u in enumerate(U):
            w(f"{i} v{k} skel {hexed(u.skeleton(t))}")
            level = u.restriction_level(t)
            shown = " ".join(
                bits(lambda lv, extra=extra: u.admits(lv, t, also=extra)) for extra in (C1, C2, C3)
            )
            alone = bits(lambda lv: u.admits(lv, t))
            w(f"{i} v{k} level {level} {alone} {shown} [{scr(u.scripts(t))}]")
            for j, p in enumerate(P):
                rc = viol(u.restricted_character(t, p), t)
                pl = bits(lambda lv, p=p: u.admits(lv, t, profile=p))
                w(f"{i} v{k} p{j} {rc} {u.restriction_level(t, p)} {pl}")
        for j, p in enumerate(P):
            w(f"{i} p{j} {viol(p.violation(t), t)} ends {ends_of(p, t)}")
        n = L.normalize("NFC", t)
        jp = ""
        for ch_index, ch in enumerate(n):
            width = 2 if ord(ch) > 0xFFFF else 1
            if ch in (ZWNJ, ZWJ):
                jp += "1" if L.joiner_permitted(n, ch_index) else "0"
            else:
                jp += "0" * width
        w(f"{i} joiner {jp}")
        other = texts[(i + 1) % len(texts)]
        w(f"{i} confusable " + "".join("1" if u.confusable(t, other) else "0" for u in U))
        if i % 7 == 0:
            for size in (5, 24):
                names = [texts[(i + k * 3) % len(texts)] for k in range(size)]
                for k, u in enumerate(U):
                    c = u.first_collision(names)
                    scope = u.confusable_scope()
                    log = []
                    for nm in names:
                        look = scope.look_alike(nm)
                        added = scope.add(nm)
                        pair = (
                            "-" if added is None else f"{hexed(added.first)}>{hexed(added.second)}"
                        )
                        log.append(f"{'-' if look is None else hexed(look)}/{pair}/{len(scope)}")
                    first = "-" if c is None else f"{hexed(c.first)} > {hexed(c.second)}"
                    w(f"{i} v{k} collision{size} {first} ; {' ; '.join(log)}")
elif MODE == "incoherence":
    for i, d in enumerate(json.loads(Path(DECLARATIONS).read_text(encoding="utf-8"))):
        given = dict(
            start_base=d["start"],
            continue_base=d["cont"],
            start_add=d["startAdd"],
            continue_add=d["continueAdd"],
            medial=d["medial"],
            exclude=d["exclude"],
        )
        try:
            L.IdentifierProfile(**given, normalization="NFC")  # type: ignore[arg-type]
            built, found = "ok", ()
        except L.IncoherentProfileError as e:
            built, found = "refused", e.violations
        w(f"{i} {built} " + " ; ".join(viol(v, "") for v in found))
elif MODE == "codepoints":

    def runs(name: str, f: "object") -> None:
        start = 0
        value = f(0)  # type: ignore[operator]
        for cp in range(1, 0x110001):
            v = None if cp == 0x110000 else f(cp)  # type: ignore[operator]
            if v != value:
                w(f"{name} {start:x} {cp - 1:x} {value}")
                start, value = cp, v

    def same(cp: int, t: str) -> str:
        return "=" if t == chr(cp) else hexed(t)

    def b(x: bool) -> str:
        return "1" if x else "0"

    runs("xids", lambda cp: b(L.is_xid_start(chr(cp))))
    runs("xidc", lambda cp: b(L.is_xid_continue(chr(cp))))
    runs("ids", lambda cp: b(L.is_id_start(chr(cp))))
    runs("idc", lambda cp: b(L.is_id_continue(chr(cp))))
    runs("di", lambda cp: b(L.is_default_ignorable(chr(cp))))
    runs("ws", lambda cp: b(L.is_whitespace(chr(cp))))
    runs("pws", lambda cp: b(L.is_pattern_whitespace(chr(cp))))
    runs("jt", lambda cp: L.joining_type(chr(cp)))
    runs("vir", lambda cp: b(L.is_virama(chr(cp))))
    for k, u in enumerate(U):
        runs(f"allowed{k}", lambda cp, u=u: b(u.is_identifier_allowed(chr(cp))))
    runs("script", lambda cp: L.script_of(chr(cp)).upper())
    for k, u in enumerate(U):
        runs(f"scx{k}", lambda cp, u=u: scr(u.script_extensions(chr(cp))))
    for k, u in enumerate(U):
        runs(f"skel{k}", lambda cp, u=u: same(cp, u.skeleton(chr(cp))))
    for k, u in enumerate(U):
        runs(f"level{k}", lambda cp, u=u: u.restriction_level(chr(cp)))
    runs("nfkccf", lambda cp: same(cp, L.normalize("NFKC_CASEFOLD", chr(cp))))
    for name, form in (("nfc", "NFC"), ("nfd", "NFD"), ("nfkc", "NFKC"), ("nfkd", "NFKD")):
        runs(name, lambda cp, form=form: same(cp, L.normalize(form, chr(cp))))
    for j, p in enumerate(P):
        runs(
            f"p{j}",
            lambda cp, p=p: (
                b(p.is_start(chr(cp)))
                + b(p.is_continue(chr(cp)))
                + b(p.is_medial(chr(cp)))
                + b(p.is_identifier_character(chr(cp)))
                + b(p.adds(chr(cp)))
            ),
        )
elif MODE == "parser":

    def refused(rule: str, index: int, value: "str | None") -> str:
        return f"{rule}@{index}" + ("" if value is None else f" of {hexed(value)}")

    def written(
        parser: "L.IdentifierParser", error: "L.IdentifierParserError", t: str, larger: str, start: int
    ) -> str:
        """A refusal as the lines write it: an index into the value or the text, in UTF-16 units."""
        if isinstance(error, L.IdentifierConstraintError):
            return error.constraint
        if isinstance(error, L.IdentifierLimitError):
            return f"{error.limit}@{at(larger, error.index) - at(larger, start)}"
        assert isinstance(error, L.IdentifierSyntaxError)
        if error.in_value:
            value = L.normalize(parser.profile.normalization, t)
            return refused(error.rule, at(value, error.index), value)
        return refused(error.rule, at(larger, error.index) - at(larger, start), None)

    def parse_of(parser: "L.IdentifierParser", t: str) -> tuple[str, str]:
        """What `parse` answers, written, and the value it read, where it read one."""
        try:
            value = parser.parse(t)
        except L.IdentifierParserError as error:
            return written(parser, error, t, t, 0), ""
        return f"= {hexed(value)}", value

    def refusal_of(parser: "L.IdentifierParser", t: str, larger: str, start: int, end: int) -> str:
        """What `refusal` answers of the range, written, `-` where the range reads."""
        error = parser.refusal(larger, start, end)
        return "-" if error is None else written(parser, error, t, larger, start)

    def answers(parser: "L.IdentifierParser", t: str) -> str:
        parsed, value = parse_of(parser, t)
        judged = value
        if " of " in parsed:
            judged = L.normalize(parser.profile.normalization, t)
        elif not parsed.startswith("= "):
            judged = t
        joiners = ""
        for i, ch in enumerate(judged):
            if ch in (ZWNJ, ZWJ):
                joiners += "1" if L.joiner_permitted(judged, i) else "0"
        tried = parser.try_parse(t)
        shown = refusal_of(parser, t, t, 0, len(t))
        before, after = "a\ud83d", "\ude00a"
        larger = before + t + after
        ranged = refusal_of(parser, t, larger, len(before), len(before) + len(t))
        if ranged != shown:
            shown = f"reader of a range {ranged}, of the text {shown}"
        return " | ".join(
            [
                parsed,
                "-" if tried is None else f"= {hexed(tried)}",
                "1" if parser.is_valid(t) else "0",
                shown,
                joiners,
            ]
        )

    for row, entry in enumerate(json.loads(Path(LENGTHS).read_text(encoding="utf-8"))):
        runs_ = [r.split("*") for r in entry["text"].split(" ") if r]
        t = from_units(
            [u for run, count in runs_ for u in [int(x, 16) for x in run.split(".")] * int(count)]
        )
        lengths = {
            name: entry[key]
            for name, key in (("min_length", "minLength"), ("max_length", "maxLength"))
            if key in entry
        }
        try:
            parser = L.IdentifierParser(P[entry["profile"]], **lengths)
        except ValueError:
            w(f"length {row} no parser")
            continue
        w(f"length {row} {answers(parser, t)}")
    parsers = [L.IdentifierParser(p) for p in P]
    for i, t in enumerate(corpus()):
        for j, parser in enumerate(parsers):
            w(f"{i} p{j} {answers(parser, t)}")
else:
    raise SystemExit(f"no such mode: {MODE}")
out.close()
