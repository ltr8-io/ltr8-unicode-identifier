"""What a parser of identifiers answers, worked out twice from the standards and from ``ucd/``.

``scan`` goes through a text from the left, with Python's ``unicodedata`` for the forms and the sets
that ``DerivedCoreProperties.txt`` lists. ``grammar`` is written apart from it. Its forms are
UAX #15's algorithm, its ``NFKC_Casefold`` the definition UAX #44 gives the property, its sets the
derivations UAX #31 gives them, its shape a regular expression written from UAX31-D1, and its joiner
contexts the regular expressions of UTS #39 section 3.1.1.1. It reads ``ucd/`` by a reader of its
own.

The two share the files of ``ucd/``, and the decomposition and the full case fold that Python gives
a character. What comes before the form, a text's length and whether it is well formed, has one
implementation, and so has whether options make a parser.

Where a text has more than 30 marks in a row is worked out twice too, before its form is asked for:
``run_by_scan`` counts from the left with the files' own sets, and ``run_by_expression`` matches a
regular expression over the categories and the derivation of ``Default_Ignorable_Code_Point`` that
the second reading reads.

``judge`` answers where the two agree and stops where they do not. ``unstable`` says what in a case
turns on the version of Unicode.
"""

from __future__ import annotations

import bisect
import functools
import itertools
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

UCD = Path(__file__).resolve().parent.parent.parent / "ucd"
NEWEST = "18.0"
OLDEST = "15.0"
VERSIONS = (OLDEST, "15.1", "16.0", "17.0", NEWEST)
ZWNJ, ZWJ = 0x200C, 0x200D
MARKS_IN_A_ROW = "MARKS_IN_A_ROW"
SIZE = 0x110000
FORMS = ("NONE", "NFC", "NFD", "NFKC", "NFKD", "NFKC_CASEFOLD", "ASCII_CASEFOLD")
BASES = ("XID", "ID", "ASCII", "NONE")
REASONS = (
    "EMPTY",
    "NOT_START_CHARACTER",
    "JOINER_OUT_OF_CONTEXT",
    "MEDIAL_AFTER_MEDIAL",
    "NOT_IDENTIFIER_CHARACTER",
    "MEDIAL_AT_END",
    "INPUT_LENGTH",
    "MARKS_IN_A_ROW",
)
DEFAULT_LENGTH, GREATEST_LENGTH = 256, 2048
# The limit no option moves: the most code points a text may hold, judged before its form.
CEILING = 8192
HANGUL_S, HANGUL_L, HANGUL_V, HANGUL_T = 0xAC00, 0x1100, 0x1161, 0x11A7
HANGUL_LS, HANGUL_VS, HANGUL_TS = 19, 21, 28


# The data files


def newest(name: str) -> str:
    """A file that ``ucd/`` holds at the newest version alone."""
    return f"{NEWEST}.0/{name}"


def rows(name: str):
    with (UCD / name).open(encoding="utf-8-sig") as lines:
        for line in lines:
            data = line.split("#")[0].strip()
            if data:
                yield [cell.strip() for cell in data.split(";")]


def span(cell: str) -> range:
    first, _, last = cell.partition("..")
    return range(int(first, 16), int(last or first, 16) + 1)


@functools.cache
def members(file: str, value: str) -> frozenset[int]:
    """The code points a file gives a value in its second cell."""
    return frozenset(itertools.chain(*(span(r[0]) for r in rows(file) if r[1] == value)))


@functools.cache
def values(file: str, default: str) -> dict[int, str]:
    table = {c: r[1] for r in rows(file) for c in span(r[0]) if r[1] != default}
    return _Defaulting(default, table)


class _Defaulting(dict):
    def __init__(self, default, table):
        super().__init__(table)
        self.default = default

    def __missing__(self, key):
        return self.default


def category(c: int, version: str = NEWEST) -> str:
    return values(f"{version}.0/DerivedGeneralCategory.txt", "Cn")[c]


def has(name: str, version: str = NEWEST) -> frozenset[int]:
    return members(f"{version}.0/DerivedCoreProperties.txt", name)


def combining(c: int) -> int:
    return int(values(newest("DerivedCombiningClass.txt"), "0")[c])


def script(c: int) -> str:
    return values(newest("Scripts.txt"), "Unknown")[c]


@functools.cache
def shaping() -> dict[int, str]:
    return {int(r[0], 16): r[2] for r in rows(newest("ArabicShaping.txt"))}


def joining(c: int) -> str:
    return shaping().get(c) or ("T" if category(c) in ("Mn", "Me", "Cf") else "U")


def vowel_dependent(c: int) -> bool:
    return c in members(newest("IndicSyllabicCategory.txt"), "Vowel_Dependent")


@functools.cache
def folds() -> dict[int, str]:
    out = {}
    for r in rows(newest("DerivedNormalizationProps.txt")):
        if r[1] == "NFKC_CF":
            out.update(dict.fromkeys(span(r[0]), "".join(chr(int(h, 16)) for h in r[2].split())))
    return out


# A parser's options


@dataclass(frozen=True)
class Options:
    """A parser's options, each with the default that ``../cases/README.md`` gives it."""

    start_base: str = "XID"
    continue_base: str = "XID"
    start_add: str = ""
    continue_add: str = ""
    medial: str = ""
    exclude: str = ""
    normalization: str = "NFC"
    min_length: int = 0
    max_length: int = DEFAULT_LENGTH

    def starts(self, c: int, version: str) -> bool:
        return not holds(self.exclude, c) and (
            holds(self.start_add, c) or in_base(self.start_base, "Start", c, version)
        )

    def continues(self, c: int, version: str) -> bool:
        return not holds(self.exclude, c) and (
            holds(self.continue_add, c) or in_base(self.continue_base, "Continue", c, version)
        )

    def joins(self, c: int) -> bool:
        return holds(self.medial, c)


def holds(text: str, c: int) -> bool:
    return chr(c) in text


def in_base(base: str, place: str, c: int, version: str) -> bool:
    if base == "NONE" or (base == "ASCII" and c > 0x7F):
        return False
    return c in has(f"{'ID' if base == 'ID' else 'XID'}_{place}", version)


def base_start(options: Options, version: str):
    if options.start_base == "NONE":
        return ()
    if options.start_base == "ASCII":
        return range(0x80)
    return has(f"{options.start_base}_Start", version)


def incoherent(options: Options, version: str = NEWEST) -> bool:
    """Whether the profile is refused: ``../../docs/answers.md``, An incoherent profile."""
    white = members(newest("PropList.txt"), "White_Space")
    ignorable = has("Default_Ignorable_Code_Point")

    def invisible(c: int) -> bool:
        return c in ignorable or category(c) == "Cc" or (c in white and c != ord(" "))

    medial = [ord(m) for m in options.medial]
    added = map(ord, options.start_add + options.continue_add + options.medial)
    candidates = itertools.chain(map(ord, options.start_add), base_start(options, version))
    return (
        not any(options.starts(c, version) for c in candidates)
        or any(options.starts(m, version) or options.continues(m, version) for m in medial)
        or any(map(invisible, added))
    )


def no_lengths(options: Options) -> bool:
    return not (
        0 <= options.min_length <= options.max_length and 1 <= options.max_length <= GREATEST_LENGTH
    )


# The first reading: from the left, with Python's forms


def fold(text: str) -> str:
    """D147's ``toNFKC_Casefold(NFD(text))``, by ``NFKC_CF``'s table."""
    mapped = "".join(folds().get(ord(c), c) for c in unicodedata.normalize("NFD", text))
    return unicodedata.normalize("NFC", mapped)


def form_by_python(form: str, text: str) -> str:
    if form == "NONE":
        return text
    if form == "ASCII_CASEFOLD":
        return text.translate({c: c + 32 for c in range(ord("A"), ord("Z") + 1)})
    return fold(text) if form == "NFKC_CASEFOLD" else unicodedata.normalize(form, text)


def one_script(text: str) -> bool:
    return len({script(ord(c)) for c in text} - {"Common", "Inherited"}) <= 1


def permitted_by_scan(text: str, at: int, newer: bool) -> bool:
    """Whether a joiner is in a context of UTS #39 3.1.1.1, ``newer`` taking A1 as 18.0 has it."""
    types = [joining(ord(c)) for c in text]
    cats = [category(ord(c)) for c in text]
    classes = [combining(ord(c)) for c in text]
    size = len(text)
    ends = []
    after = at + 1
    if ord(text[at]) == ZWNJ:
        left, right = at - 1, at + 1
        while left >= 0 and types[left] == "T":
            left -= 1
        while not newer and right < size and types[right] == "T":
            right += 1
        if (
            left >= 0
            and right < size
            and types[left] in "LD"
            and types[right] in "RD"
            and one_script(text[left : right + 1])
        ):
            return True
        while after < size and cats[after] == "Mn" and classes[after]:
            after += 1
        if after < size and cats[after].startswith("L"):
            ends.append(after + 1)
    elif after == size or not vowel_dependent(ord(text[after])):
        ends.append(after)
    virama = at - 1
    while ends and virama >= 0:
        if classes[virama] == 9:
            letter = virama - 1
            while letter >= 0 and cats[letter] == "Mn":
                letter -= 1
            if letter >= 0 and cats[letter].startswith("L") and one_script(text[letter : ends[0]]):
                return True
        if cats[virama] != "Mn" or not classes[virama]:
            return False
        virama -= 1
    return False


def scan(options: Options, text: str, version: str, newer: bool) -> tuple:
    """The answer of a well-formed text of an admitted length: its form, then from the left."""
    value = form_by_python(options.normalization, text)
    if not value:
        return value, "EMPTY", 0
    after_medial = False
    for at, character in enumerate(value):
        c = ord(character)
        if at == 0:
            if not options.starts(c, version):
                return value, "NOT_START_CHARACTER", 0
        elif options.continues(c, version):
            if c in (ZWNJ, ZWJ) and not permitted_by_scan(value, at, newer):
                return value, "JOINER_OUT_OF_CONTEXT", at
            after_medial = False
        elif options.joins(c):
            if after_medial:
                return value, "MEDIAL_AFTER_MEDIAL", at
            after_medial = True
        else:
            return value, "NOT_IDENTIFIER_CHARACTER", at
    if after_medial:
        return value, "MEDIAL_AT_END", len(value) - 1
    return value, None, None


# The second reading: the algorithms, derivations and expressions as the standards write them

ROW = re.compile(r"^([0-9A-F]+)(?:\.\.([0-9A-F]+))?\s*;([^;#\n]*)(?:;([^;#\n]*))?", re.MULTILINE)
# What ``Other_ID_Continue`` gained at 15.1, of characters that were there already.
JOINED_AT_15_1 = (ZWNJ, ZWJ, 0x30FB, 0xFF65)


@functools.cache
def spans(name: str, value: str | None = None) -> list[tuple[int, int, str, str]]:
    """A file's rows in order: the first and last code point and two cells. With ``value``, those
    whose first cell it is, for a file that lists a code point under more than one."""
    found = ROW.findall((UCD / name).read_text(encoding="utf-8-sig"))
    read = [(int(a, 16), int(b or a, 16), x.strip(), y.strip()) for a, b, x, y in found]
    return sorted(row for row in read if value is None or row[2] == value)


def row_of(name: str, c: int, value: str | None = None) -> tuple[int, int, str, str] | None:
    rows_of = spans(name, value)
    at = bisect.bisect_right(rows_of, c, key=lambda row: row[0]) - 1
    return rows_of[at] if at >= 0 and c <= rows_of[at][1] else None


def cell(name: str, c: int, default: str) -> str:
    row = row_of(name, c)
    return row[2] if row else default


def listed(value: str, c: int) -> bool:
    return row_of(newest("PropList.txt"), c, value) is not None


@functools.cache
def general_category(c: int, version: str = NEWEST) -> str:
    return cell(f"{version}.0/DerivedGeneralCategory.txt", c, "Cn")


@functools.cache
def combining_class(c: int) -> int:
    return int(cell(newest("DerivedCombiningClass.txt"), c, "0"))


def joining_type(c: int) -> str:
    """The file's, or the one its header gives the characters it leaves out."""
    row = row_of(newest("ArabicShaping.txt"), c)
    if row:
        return row[3]
    return "T" if general_category(c) in {"Mn", "Me", "Cf"} else "U"


@functools.cache
def default_ignorable(c: int) -> bool:
    """``Default_Ignorable_Code_Point`` as the header of its part of the file derives it."""
    if listed("White_Space", c) or listed("Prepended_Concatenation_Mark", c):
        return False
    if 0xFFF9 <= c <= 0xFFFB or 0x13430 <= c <= 0x13440:
        return False
    return (
        general_category(c) == "Cf"
        or listed("Other_Default_Ignorable_Code_Point", c)
        or listed("Variation_Selector", c)
    )


def id_start(c: int, version: str) -> bool:
    """``ID_Start`` as UAX #31's Table 2 derives it."""
    if listed("Pattern_Syntax", c) or listed("Pattern_White_Space", c):
        return False
    letter = general_category(c, version) in {"Lu", "Ll", "Lt", "Lm", "Lo", "Nl"}
    return letter or listed("Other_ID_Start", c)


def id_continue(c: int, version: str) -> bool:
    """``ID_Continue`` as the same table derives it."""
    if listed("Pattern_Syntax", c) or listed("Pattern_White_Space", c):
        return False
    if id_start(c, version) or general_category(c, version) in {"Mn", "Mc", "Nd", "Pc"}:
        return True
    return listed("Other_ID_Continue", c) and not (version == OLDEST and c in JOINED_AT_15_1)


def xid_start(c: int, version: str) -> bool:
    """``XID_Start``: of ``ID_Start``, what NFKC leaves the start of an identifier."""
    if not id_start(c, version):
        return False
    first, *rest = map(ord, form_by_algorithm("NFKC", chr(c)))
    return id_start(first, version) and all(id_continue(x, version) for x in rest)


def xid_continue(c: int, version: str) -> bool:
    """``XID_Continue``: of ``ID_Continue``, what NFKC leaves the rest of one."""
    made = form_by_algorithm("NFKC", chr(c))
    return id_continue(c, version) and all(id_continue(ord(x), version) for x in made)


# What each base admits, first as Start and then as Continue.
BASES_AGAIN = {
    "XID": (xid_start, xid_continue),
    "ID": (id_start, id_continue),
    "ASCII": (
        lambda c, version: re.fullmatch("[A-Za-z]", chr(c)) is not None,
        lambda c, version: re.fullmatch("[A-Za-z0-9_]", chr(c)) is not None,
    ),
    "NONE": (lambda c, version: False, lambda c, version: False),
}


@functools.cache
def admits(base: str, added: str, taken: str, place: int, c: int, version: str) -> bool:
    """Whether a set of a profile holds a character: its base and its additions, less what is
    excluded."""
    if c in map(ord, taken):
        return False
    return c in map(ord, added) or BASES_AGAIN[base][place](c, version)


def of_one_script(text: str) -> bool:
    """Whether every character that has a script of its own has the same one."""
    found = [cell(newest("Scripts.txt"), ord(c), "Unknown") for c in text]
    particular = [s for s in found if s not in ("Common", "Inherited")]
    return all(s == particular[0] for s in particular)


@functools.cache
def decomposition(c: int, compatible: bool) -> tuple[int, ...]:
    """A character's full decomposition: UAX #15, and the Unicode Standard's 3.12 for Hangul."""
    s = c - HANGUL_S
    if 0 <= s < HANGUL_LS * HANGUL_VS * HANGUL_TS:
        final = (HANGUL_T + s % HANGUL_TS,) if s % HANGUL_TS else ()
        rest = s // HANGUL_TS
        return HANGUL_L + rest // HANGUL_VS, HANGUL_V + rest % HANGUL_VS, *final
    parts = unicodedata.decomposition(chr(c)).split()
    if parts and parts[0].startswith("<"):
        parts = parts[1:] if compatible else []
    if not parts:
        return (c,)
    return tuple(itertools.chain(*(decomposition(int(p, 16), compatible) for p in parts)))


@functools.cache
def primary_composites() -> dict[tuple[int, int], int]:
    excluded = members(newest("DerivedNormalizationProps.txt"), "Full_Composition_Exclusion")
    pairs = {}
    for c in range(SIZE):
        parts = unicodedata.decomposition(chr(c)).split()
        if len(parts) == 2 and not parts[0].startswith("<") and c not in excluded:
            pairs[int(parts[0], 16), int(parts[1], 16)] = c
    return pairs


def pair(a: int, b: int) -> int | None:
    lead, vowel = a - HANGUL_L, b - HANGUL_V
    if 0 <= lead < HANGUL_LS and 0 <= vowel < HANGUL_VS:
        return HANGUL_S + (lead * HANGUL_VS + vowel) * HANGUL_TS
    syllable, final = a - HANGUL_S, b - HANGUL_T
    if (
        0 <= syllable < HANGUL_LS * HANGUL_VS * HANGUL_TS
        and syllable % HANGUL_TS == 0
        and 0 < final < HANGUL_TS
    ):
        return a + final
    return primary_composites().get((a, b))


def form_by_algorithm(form: str, text: str) -> str:
    """UAX #15's four forms: decompose, put the marks in order, compose."""
    compatible = form in ("NFKC", "NFKD")
    cps = [d for c in text for d in decomposition(ord(c), compatible)]
    ordered: list[int] = []
    for starter, group in itertools.groupby(cps, lambda c: combining_class(c) == 0):
        run = list(group)
        ordered.extend(run if starter else sorted(run, key=combining_class))
    if form in ("NFD", "NFKD"):
        return "".join(map(chr, ordered))
    out: list[int] = []
    starter_at = None
    last = 0
    for c in ordered:
        ccc = combining_class(c)
        blocked = starter_at is None or (last >= ccc and starter_at != len(out) - 1)
        joined = None if blocked else pair(out[starter_at], c)
        if joined is not None:
            out[starter_at] = joined
            continue
        if ccc == 0:
            starter_at = len(out)
        out.append(c)
        last = ccc
    return "".join(map(chr, out))


@functools.cache
def fold_of(c: str) -> str:
    """``NFKC_CF`` of a character as UAX #44 derives it: fold, normalize and remove what is default
    ignorable, until nothing changes."""
    text = c
    while True:
        folded = form_by_algorithm("NFKC", form_by_algorithm("NFKD", text).casefold())
        folded = "".join(x for x in folded if not default_ignorable(ord(x)))
        if folded == text:
            return text
        text = folded


def form_again(form: str, text: str) -> str:
    if form == "NONE":
        return text
    if form == "ASCII_CASEFOLD":
        return "".join(c.lower() if c.isascii() else c for c in text)
    if form == "NFKC_CASEFOLD":
        mapped = "".join(map(fold_of, form_by_algorithm("NFD", text)))
        return form_by_algorithm("NFC", mapped)
    return form_by_algorithm(form, text)


# UTS #39 3.1.1.1's classes, each a character of a rendering, and its expressions over them. In the
# conjunct's, V is a virama that is no nonspacing mark and v one that is; m is a nonspacing mark of
# another class than 0, n one of class 0, L a letter, j the joiner, and D, which is rendered after
# a joiner alone, a dependent vowel.
A1 = re.compile("[LD]T*jT*[RD]")
A1_OF_18 = re.compile("[LD]T*j[RD]")
A2 = re.compile("L[mnv]*[Vv][mv]*j[mv]*L")
B = re.compile("L[mnv]*[Vv][mv]*j(?!D)")


def conjunct(c: int) -> str:
    if general_category(c).startswith("L"):
        return "L"
    mark = general_category(c) == "Mn"
    if combining_class(c) == 9:
        return "v" if mark else "V"
    if mark:
        return "m" if combining_class(c) else "n"
    return "x"


def dependent(c: int) -> str:
    vowel = cell(newest("IndicSyllabicCategory.txt"), c, "Other") == "Vowel_Dependent"
    return "D" if vowel else "x"


def permitted_by_expression(text: str, at: int, newer: bool) -> bool:
    cps = list(map(ord, text))
    before, after = cps[:at], cps[at + 1 :]

    def rendered(kind, kind_after) -> str:
        return "".join(map(kind, before)) + "j" + "".join(map(kind_after, after))

    if cps[at] == ZWNJ:
        tried = [
            (A1_OF_18 if newer else A1, rendered(joining_type, joining_type)),
            (A2, rendered(conjunct, conjunct)),
        ]
    else:
        tried = [(B, rendered(conjunct, dependent))]
    for expression, rendering in tried:
        for first in range(at):
            # From one first character an expression has one end at most.
            found = expression.match(rendering, first)
            if found and of_one_script(text[first : found.end()]):
                return True
    return False


# UAX31-D1: Start Continue* (Medial Continue+)*, and the longest text that could still become one.
D1 = re.compile("s[cj]*(?:m[cj]+)*")
OPENING = re.compile("(?:s[cj]*(?:m[cj]+)*m?)?")
AT_FAULT = {
    "k": "JOINER_OUT_OF_CONTEXT",
    "m": "MEDIAL_AFTER_MEDIAL",
    "x": "NOT_IDENTIFIER_CHARACTER",
}


def grammar(options: Options, text: str, version: str, newer: bool) -> tuple:
    value = form_again(options.normalization, text)

    start = functools.partial(admits, options.start_base, options.start_add, options.exclude, 0)
    follow = functools.partial(
        admits, options.continue_base, options.continue_add, options.exclude, 1
    )

    def place(at: int) -> str:
        c = ord(value[at])
        if at == 0:
            return "s" if start(c, version) else "x"
        if follow(c, version):
            if c in (ZWNJ, ZWJ):
                return "j" if permitted_by_expression(value, at, newer) else "k"
            return "c"
        return "m" if re.search(re.escape(chr(c)), options.medial) else "x"

    places = "".join(map(place, range(len(value))))
    if D1.fullmatch(places):
        return value, None, None
    reached = OPENING.match(places).end()
    if reached < len(places):
        return value, AT_FAULT[places[reached]] if reached else "NOT_START_CHARACTER", reached
    return (value, "MEDIAL_AT_END", reached - 1) if places else (value, "EMPTY", 0)


# The answer


@dataclass(frozen=True)
class Answer:
    """What a parser answers: the identifier; a reason and its index, which is into the text; or a
    constraint and its count, the code points of the value its length was held to. A refusal's
    ``value`` is the form the index was found through, where the form changed the text, which no
    case states: it keeps an answer that turns on the version of Unicode from passing for one that
    does not."""

    value: str | None = None
    reason: str | None = None
    index: int | None = None
    constraint: str | None = None
    count: int | None = None


def code_points_of(text: str) -> int:
    return len(text)


def length_refused(options: Options, length: int) -> Answer | None:
    """The length of the value, in code points, against ``min_length`` and then ``max_length``: a
    refusal holds the length as its count."""
    if length < options.min_length:
        return Answer(constraint="min_length", count=length)
    if length > options.max_length:
        return Answer(constraint="max_length", count=length)
    return None


def over_the_ceiling(length: int) -> Answer | None:
    """A text over the ceiling is refused at the code point that passes it, before its form is
    asked for."""
    return Answer(reason="INPUT_LENGTH", index=CEILING) if length > CEILING else None


def ill_formed(index: int) -> Answer:
    return Answer(
        reason="NOT_IDENTIFIER_CHARACTER" if index else "NOT_START_CHARACTER", index=index
    )


def judge(options: Options, text: str, version: str = NEWEST, newer: bool = True) -> Answer:
    """What a parser of ``options`` answers of ``text``, with the sets of ``version`` and, where
    ``newer``, A1 as UTS #39 has it from 18.0. It stops where the two readings part."""
    refused = over_the_ceiling(code_points_of(text))
    if refused:
        return refused
    lone = next((i for i, c in enumerate(text) if 0xD800 <= ord(c) <= 0xDFFF), None)
    if lone is not None:
        return ill_formed(lone)
    run = run_of_marks(text, version)
    if run is not None:
        return Answer(reason=MARKS_IN_A_ROW, index=run)
    # The length that min_length and max_length judge is the value's, so both readings make it.
    first = scan(options, text, version, newer)
    second = grammar(options, text, version, newer)
    if first != second:
        raise ValueError(f"the readings part on {text!a} under {options}: {first} and {second}")
    value, reason, index = first
    refused = length_refused(options, code_points_of(value))
    if refused:
        return refused
    if reason is None:
        return Answer(value=value)
    if value == text:
        return Answer(reason=reason, index=index)
    if reason == "EMPTY":
        return Answer(reason=reason, index=0, value=value)
    # The index is into the text as written, found twice, through each reading's forms.
    form = options.normalization
    by_python = written(lambda part: form_by_python(form, part), text, value, index)
    by_algorithm = written(lambda part: form_again(form, part), text, value, index)
    if by_python != by_algorithm:
        raise ValueError(f"the written index parts on {text!a} under {options}")
    return Answer(reason=reason, index=by_python, value=value)


def written(form, text: str, value: str, at: int) -> int:
    """Where in ``text`` the character written starts whose form holds the one at ``at`` of
    ``value``, the form of the whole text: the last boundary whose prefix's form is a prefix of the
    value no longer than ``at``, found by the form of every prefix from the left. A run the form
    composes or reorders as one is answered by its start, and a character it deletes is passed
    over. An index is in code points, and a well-formed text's every index is a boundary."""
    start = 0
    for end in range(1, len(text) + 1):
        prefix = form(text[:end])
        if value.startswith(prefix):
            if len(prefix) > at:
                return start
            start = end
    return start


def octet_at(octets: bytes, code_point: int) -> int:
    """The octet at which the code point of that index starts, a maximal subpart of a sequence that
    is no UTF-8 being one code point (Unicode section 3.9)."""
    at = 0
    for _ in range(code_point):
        try:
            octets[at : at + 4].decode("utf-8")
            at += len(octets[at : at + 4].decode("utf-8")[0].encode())
        except UnicodeDecodeError as e:
            if e.start:
                at += len(octets[at : at + e.start].decode("utf-8")[0].encode())
            else:
                at += e.end - e.start
    return at


def judge_octets(options: Options, octets: bytes) -> Answer:
    """What it answers of octets that are no UTF-8: a refusal, of the ceiling or of the first octet
    that is part of no character. The length is of the value, which none of them has."""
    if over_the_ceiling(len(octets.decode("utf-8", "replace"))):
        return Answer(reason="INPUT_LENGTH", index=octet_at(octets, CEILING))
    try:
        octets.decode("utf-8")
    except UnicodeDecodeError as e:
        return ill_formed(e.start)
    raise ValueError(f"{octets.hex()} is UTF-8")


# Marks in a row: the 30 of UAX #15's Stream-Safe Text Format, counted in the text as written

MOST_MARKS = 30
# Letters by category that NFKC makes U+3099 and U+309A, marks, so they count here too.
SOUND_MARKS = (0xFF9E, 0xFF9F)


def run_by_scan(text: str, version: str = NEWEST) -> int | None:
    """From the left: a mark counts one, so does U+FF9E or U+FF9F, a default ignorable that is no
    mark neither counts nor ends a run, and anything else ends it. The index in code points of the
    first mark of the first run of more than 30, or None."""
    ignorable = has("Default_Ignorable_Code_Point", version)
    run, begun = 0, 0
    for at, character in enumerate(text):
        c = ord(character)
        if category(c, version).startswith("M") or c in SOUND_MARKS:
            begun = at if run == 0 else begun
            run += 1
            if run > MOST_MARKS:
                return begun
        elif c not in ignorable:
            run = 0
    return None


# A mark, m; a default ignorable that is no mark, i; anything else, x. A run of 31 is 31 of m with
# no x between them, and the leftmost match begins at the first mark of the first such run.
RUN_OF_31 = re.compile(f"m(?:i*m){{{MOST_MARKS}}}")


def run_by_expression(text: str) -> int | None:
    def place(c: int) -> str:
        if general_category(c).startswith("M") or c in SOUND_MARKS:
            return "m"
        return "i" if default_ignorable(c) else "x"

    found = RUN_OF_31.search("".join(place(ord(c)) for c in text))
    return found.start() if found else None


def run_of_marks(text: str, version: str = NEWEST) -> int | None:
    """Where the first run of more than 30 marks begins, or None. The expression reads the newest
    version alone, so it is asked there, and the other versions are read by the scan."""
    first = run_by_scan(text, version)
    if version == NEWEST:
        second = run_by_expression(text)
        if first != second:
            raise ValueError(f"the readings of marks in a row part on {text!a}: {first}, {second}")
    return first


# What turns on the version


def noncharacter(c: int) -> bool:
    return c & 0xFFFE == 0xFFFE or 0xFDD0 <= c <= 0xFDEF


@functools.cache
def character_unstable(c: int) -> str | None:
    """What a character is in one version of Unicode carried here and not in another, or None. The
    two joiners are the one exception, which the capability ``joiners`` marks."""
    found = {category(c, v) for v in VERSIONS}
    if len(found) > 1:
        return f"U+{c:04X} has the categories {sorted(found)}"
    if found == {"Cn"} and not noncharacter(c) and c not in has("Default_Ignorable_Code_Point"):
        return f"U+{c:04X} is assigned in no version, and may be"
    if c in (ZWNJ, ZWJ):
        return None
    for name in ("ID_Start", "ID_Continue", "XID_Start", "XID_Continue",
                 "Default_Ignorable_Code_Point"):  # fmt: skip
        # ``ucd/`` has the two ends. UAX #31's stability policy takes no character out of the first
        # four again, so the ends suffice for them; the last is held at the ends alone.
        if (c in has(name, OLDEST)) != (c in has(name)):
            return f"U+{c:04X} is of {name} in one version and not in another"
    return None


def characters(options: Options, text: str) -> set[int]:
    """Every character a case rests on: the options', the text's, its form's and those between."""
    out = set(options.start_add + options.continue_add + options.medial + options.exclude + text)
    if not any(0xD800 <= ord(c) <= 0xDFFF for c in text):
        for form in ("NFD", "NFKD", options.normalization):
            out |= set(form_by_python(form, text))
    return {ord(c) for c in out if not 0xD800 <= ord(c) <= 0xDFFF}


def rests_on_a_joiner(options: Options, text: str) -> bool:
    """What marks the capability ``joiners``, from a case's content alone."""
    return (
        (holds(text, ZWNJ) or holds(text, ZWJ))
        and options.continue_base in ("XID", "ID")
        and options.normalization != "NFKC_CASEFOLD"
    )


def unstable(options: Options, text: str) -> str | None:
    """What in a case turns on the version of Unicode, or on what a port is let answer otherwise."""
    for c in sorted(characters(options, text)):
        fault = character_unstable(c)
        if fault:
            return fault
    if run_by_scan(text, OLDEST) != run_by_scan(text):
        return "its run of marks is another at 15.0"
    if no_lengths(options) or incoherent(options):
        return None
    answer = judge(options, text)
    if judge(options, text, newer=False) != answer:
        return "it rests on A1 of UTS #39 3.1.1.1 as one version has it and another has not"
    if not rests_on_a_joiner(options, text) and judge(options, text, OLDEST) != answer:
        return "it rests on a joiner that is XID_Continue from 15.1, and is not marked so"
    return None
