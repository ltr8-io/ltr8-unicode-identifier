"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every answer is ``judge.py``'s, which works each out twice and stops where the two part. A case is
written only where its answer is the same from Unicode 15.0 to 18.0, or, for one that rests on a
joiner, from 15.1. No answer is a port's.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import itertools
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import judge  # noqa: E402
import ltr8cases as lc  # noqa: E402

XID, ID, ASCII, NONE = judge.BASES
CASEFOLD = "NFKC_CASEFOLD"
ASCII_ONLY = {"start_base": ASCII, "continue_base": ASCII}
BARE = {"start_base": NONE, "continue_base": NONE}
BY_ID = {"start_base": ID, "continue_base": ID}
DOTTED = {"medial": "-."}
SPACED = {"medial": " ", "normalization": "NONE"}


# The characters that each octet of the Unicode Standard's Table 3-7 begins, from C2 to F4: of those
# that every version from 15.0 gives one answer, one whose second octet is the least there and one
# whose second octet is the greatest. These are ``XID_Continue``. EE, F1, F2 and F4 begin none.
LEADS = (
    "\u00aa\u00ba\u00c0\u00ff\u0100\u013f\u0140\u017f\u0180\u01bf\u01c0\u01ff\u0200\u023f\u0240\u027f"
    "\u0280\u02bf\u02c0\u02ee\u0300\u033f\u0340\u037f\u0386\u03bf\u03c0\u03ff\u0400\u043f\u0440\u047f"
    "\u0480\u04bf\u04c0\u04ff\u0500\u053f\u0540\u057f\u0580\u05bf\u05c1\u05f2\u0610\u063f\u0640\u067f"
    "\u0680\u06bf\u06c0\u06ff\u0710\u073f\u0740\u077f\u0780\u07b1\u07c0\u07fd\u0800\u0fc6\u1000\u1ffc"
    "\u203f\u2dff\u3005\u3fff\u4000\u4fff\u5000\u5fff\u6000\u6fff\u7000\u7fff\u8000\u8fff\u9000\u9fff"
    "\ua000\uafff\ub000\ubfff\uc000\ucfff\ud000\ud7fb\uf900\uffdc\U00010000\U000323af"
    "\U000e0100\U000e01ef"
)
# Where those two second octets are not the least and the greatest that may follow the first, the
# characters nearest them that a profile may add. F1 and F2 begin noncharacters alone.
LEADS_ADDED = (
    "\u00a1\u00bf\u02c0\u02ff\u0384\u03bf\u05c0\u05f4\u0600\u063f\u0700\u073f\u0780\u07b1\u07c0\u07ff"
    "\u2010\u2ffb\ue000\uefff\uf000\uffff\U00010000\U0003ffff\U0004fffe\U0007ffff\U0008fffe\U000bffff"
    "\U000cfffe\U000fffff\U00100000\U0010ffff"
)


class Writer:
    def __init__(self):
        self.families: list[lc.Family] = []
        self.counters: dict[str, int] = {}
        self.asked: dict[str, str] = {}

    def family(self, name: str, about: str) -> None:
        self.families.append(lc.Family(name, about, []))

    def add(self, group: str, case: dict) -> None:
        family = self.families[-1]
        question = repr([case.get(k) for k in ("options", "input", "octets")])
        if question in self.asked:
            raise ValueError(f"{family.name}.{group}: {self.asked[question]} asks the same")
        key = f"{family.name}.{group}"
        self.counters[key] = self.counters.get(key, 0) + 1
        self.asked[question] = f"{key}.{self.counters[key]}"
        family.cases.append({"id": self.asked[question], "format": "identifier", **case})

    def read(self, group: str, text: str, **options) -> None:
        """A case of a text, whose answer is worked out, and refused if it is no stable one."""
        made = judge.Options(**options)
        fault = judge.unstable(made, text)
        if fault or judge.no_lengths(made) or judge.incoherent(made):
            raise ValueError(f"{group}: {text!a} under {options}: {fault or 'no parser'}")
        case = {**stated(options), "input": lc.text(text)}
        self.add(group, {**case, **answer(judge.judge(made, text))})

    def reads(self, group: str, texts, **options) -> None:
        for text in texts:
            self.read(group, text, **options)

    def octets(self, group: str, octets: bytes, **options) -> None:
        answered = answer(judge.judge_octets(judge.Options(**options), octets))
        self.add(group, {**stated(options), "octets": octets.hex(), **answered})

    def refuse(self, group: str, *, lengths: bool = False, **options) -> None:
        """Options that make no parser: for their lengths alone, or for their profile alone."""
        made = judge.Options(**options)
        fault = judge.unstable(made, "")
        if fault or judge.no_lengths(made) is not lengths or judge.incoherent(made) is lengths:
            raise ValueError(f"{group}: {options}: {fault or 'a parser, or refused for another'}")
        self.add(group, {**stated(options), "refused": {"options": True}})


def stated(options: dict) -> dict:
    texts = ("start_add", "continue_add", "medial", "exclude")
    held = {k: lc.text(v) if k in texts else v for k, v in options.items()}
    return {"options": held} if held else {}


def pairs(characters: str) -> list[str]:
    return [characters[at : at + 2] for at in range(0, len(characters), 2)]


def answer(a: judge.Answer) -> dict:
    if a.constraint:
        # A length refused holds its count, the code points of the value, the unit the two count.
        return {"refused": {"constraint": a.constraint, "count": a.count}}
    if a.reason is None:
        return {"accepted": a.value}
    # A refusal holds nothing of the text: its index is into the text, and no value is stated.
    return {"refused": {"reason": a.reason, "index": a.index}}


# The families


def shapes(w: Writer) -> None:
    w.family(
        "shapes",
        "Every text to three characters over one that starts, one that only continues, a medial"
        " one and one of none.",
    )
    for size in range(4):
        for text in itertools.product("a1-!", repeat=size):
            w.read(f"of-{size}", "".join(text), medial="-")


def properties(w: Writer) -> None:
    w.family(
        "properties",
        "Characters that start an identifier, only continue one or do neither, by XID and by ID,"
        " in scripts and categories of many kinds.",
    )
    starts = (
        "aZ\u00aa\u00b5\u00ba\u00e9\u01c0\u02bc\u0391\u03c9\u0414\u0531\u05d0\u0627\u0915\u0e01\u0e40\u10d0\u1100"
        "\u13a0\u1401\u16ee\u1780\u2118\u212e\u2160\u3005\u3007\u3042\u30a2\u3105\u4e00\u9fff\ua000\uac00\ud7a3"
        "\U00010000\U00010400\U0001d400\U00020000\U0002f800\U00011f12"
    )
    w.reads("start", starts, normalization="NONE")
    only_continue = (
        "09_\u00b7\u0300\u0387\u0660\u0903\u0966\u0e31\u0e50\u1369\u19da\u203f\u2040\u20d0\u3099\ufe00\uff10"
        "\U00011f41\U0001d7ce\U0001e8d0\U000e0100"
    )
    for c in only_continue:
        w.read("continue-first", c, normalization="NONE")
    for c in only_continue:
        w.read("continue", "a" + c, normalization="NONE")
    neither = (
        "\u0000\u0009\u000a\u0020!$-.\u007f\u0085\u00a0\u00a7\u00ad\u00d7\u037e\u0488\u055a\u061c\u06dd"
        "\u2028\u2044\u2060\u20ac\u2190\u2460\u2e2f\u3000\u303f\ue000\ufe73\ufeff\ufffd\uffff\U0001f600"
        "\U0001ffff\U000e0001\U0010ffff"
    )
    for c in neither:
        w.read("neither-first", c, normalization="NONE")
    for c in neither:
        w.read("neither", "a" + c, normalization="NONE")
    # ID has the characters whose compatibility forms are no identifier, and XID leaves them out.
    for c in "\u037a\u0e33\u0eb3\u309b\u309c\ufc5e\ufdfa\ufe70\ufe7e\uff9e\uff9f":
        for name, options in (("id", BY_ID), ("xid", {})):
            w.read(f"{name}-first", c, normalization="NONE", **options)
            w.read(name, "a" + c, normalization="NONE", **options)
    # The same characters by ID, which a host may not answer and a port then derives.
    asked = [(f"a{c}" if at else c, at) for c in only_continue + neither for at in (0, 1)]
    w.reads("id-start", starts, normalization="NONE", **BY_ID)
    for text, at in asked:
        w.read("id-other" if at else "id-other-first", text, normalization="NONE", **BY_ID)
    # Default ignorable and assigned in no version, and one that is a letter and Pattern_Syntax.
    for c in "\u2065\U000e0fff":
        w.read("unassigned-first", c, normalization="NONE")
        w.read("unassigned", "a" + c, normalization="NONE")
    # Each octet that begins a character, in an identifier and in a text refused after it.
    for pair in pairs(LEADS):
        w.reads("lead", (f"a{pair}", f"a{pair}!"), normalization="NONE")


def profiles(w: Writer) -> None:
    w.family(
        "profiles",
        "The bases, the additions, the medial characters and the exclusions of a profile, alone"
        " and together.",
    )
    probes = ("a", "Z", "_", "a_", "a1", "1a", "\u00e9", "a\u00e9", "a\u0301", "")
    w.reads("ascii", probes, normalization="NONE", **ASCII_ONLY)
    w.reads("ascii-start", ("a\u00e9", "\u00e9a", "a1", "_a"), start_base=ASCII)
    w.reads(
        "ascii-continue", ("a\u00e9", "\u00e9a", "\u00e91", "\u00e9\u00e9"), continue_base=ASCII
    )
    w.reads("id-start", ("\u309ba", "a\u309b"), start_base=ID)
    w.reads("id-continue", ("\u309ba", "a\u309b"), continue_base=ID)
    w.reads("bare", ("$", "$$", "$0", "0", "a", "$a", ""), start_add="$", continue_add="$0", **BARE)
    # A character added to one place is not added to the other.
    w.reads("start-only", ("$", "$a", "$$", "a$"), start_add="$")
    w.reads("start-only-bare", ("$", "$$"), start_add="$", **BARE)
    w.reads("continue-only", ("$", "a$", "a$b", "a$$", "$a"), continue_add="$")
    w.reads("start-underscore", ("_", "__", "_1", "a_"), start_add="_")
    w.reads("start-digit", ("1", "1a", "\u0661"), start_add="1")
    w.reads("start-space", (" ", " a", "a ", "  "), start_add=" ")
    w.reads("continue-space", (" ", "a ", "a  b", " a"), continue_add=" ")
    emoji = "\U0001f600"
    w.reads("astral-start", (emoji, emoji + "a", "a" + emoji, "\U0001f601"), start_add=emoji)
    w.reads("astral-continue", ("a" + emoji, emoji, "a\U0001f601"), continue_add=emoji)
    w.reads(
        "astral-medial",
        (f"a{emoji}b", f"a{emoji}", f"a{emoji}{emoji}b", f"\U00020000{emoji}\U00020000!"),
        medial=emoji,
    )
    # A list is the set of its characters: neither its order nor a repetition counts.
    w.reads("set", ("a.b", "a-b", "a-.b"), medial="-.-")
    w.reads("set-again", ("a.b", "a-b", "a-.b"), medial=".-")
    # An exclusion is taken from a base and from an addition, and not from the medial characters.
    w.reads("exclude", ("a", "ba", "b", "bc"), exclude="a")
    w.reads("exclude-continue", ("a_b", "a", "_"), exclude="_")
    w.reads("exclude-added", ("$", "a$", "a"), start_add="$", continue_add="$", exclude="$")
    w.reads(
        "exclude-to-medial", ("a\u00b7b", "a\u00b7", "\u00b7a"), medial="\u00b7", exclude="\u00b7"
    )
    w.reads("exclude-astral", ("\U00020000", "a\U00020000", "\U00020001"), exclude="\U00020000")
    # Added already, so that the addition changes nothing.
    w.reads("added-twice", ("a", "ba", "1"), start_add="a", continue_add="1a")
    w.reads("medials", ("a.b-c", "a.-b", "a.b.c-", ".a", "a..b", "a-1", "a-_"), **DOTTED)
    w.reads("medial-space", ("a b", "a  b", " a", "a ", "a b c"), **SPACED)
    w.reads("medial-letter", ("a\u2019b", "a\u2019", "a'b"), medial="\u2019")
    # What is seen by nobody may be excluded, and a character with no meaning of its own added.
    for c in "\u00ad\u0000\u200b\u0080\u2003":
        w.read("exclude-invisible", "a", exclude=c)
        w.read("exclude-invisible", "a" + c, exclude=c)
    for c in "\ue000\U0010fffd\uffff\ufffd":
        w.read("added-private", c, start_add=c)
        w.read("added-private", "a" + c, continue_add=c)
        w.read("added-private", f"a{c}b", medial=c)
    for pair in pairs(LEADS_ADDED):
        w.reads("lead", (f"a{pair}", f"a{pair}!"), continue_add=pair, normalization="NONE")


def forms(w: Writer) -> None:
    w.family(
        "forms",
        "The value each of the seven forms makes of a text: composed and decomposed characters,"
        " marks to put in order, Hangul, compatibility forms and case folding.",
    )
    texts = {
        "composed": "\u00e9\u00e8",
        "decomposed": "e\u0301",
        "order": "q\u0307\u0323",
        "order-blocked": "a\u0323\u0302\u0301",
        "singleton": "\u212b\u2126\u212a",
        "excluded": "\u0958",
        "four-part": "\u1fa7",
        "hangul": "\ud55c\uae00",
        "jamo": "\u1112\u1161\u11ab\u1100\u1173\u11af",
        "lv-and-t": "\uac00\u11a8",
        "astral-marks": "\U000110a5\U000110ba",
        "astral-compatible": "\U0001d400\U0001d7d9",
        "astral-ideograph": "\U0002f800a",
        "ligature": "\ufb01\ufb05",
        "full-width": "\uff21\uff42\uff11",
        "half-width": "\uff76\uff9e",
        "square": "\u3316",
        "superscript": "x\u00b2",
        "roman": "\u2163",
        "capitals": "ABC",
        "mixed-case": "a\u00c9Z_",
        "sharp-s": "stra\u00dfe\u1e9e",
        "long-s": "\u017f\u1e9b",
        "sigma": "\u03a3\u03c3\u03c2",
        "dotted-i": "\u0130",
        "dotless-i": "\u0131I",
        "apostrophe-n": "\u0149",
        "iota-subscript": "\u03b1\u0345\u0301",
        "iota-subscript-spelled-otherwise": "\u03b1\u0301\u0345",
        "cherokee-small": "\uab70\u13f8",
        "cherokee-capital": "\u13a0\u13f0",
        "georgian-capital": "\u1c90",
        "deseret": "\U00010400\U00010428",
        "ignorable": "a\u034fb\ufe0f",
    }
    for form in judge.FORMS:
        for name, text in texts.items():
            w.read(f"{form.lower().replace('_', '-')}.{name}", text, normalization=form)


def long_runs(w: Writer) -> None:
    w.family(
        "long-runs",
        "Runs of 30 marks and fewer as written that a form makes longer, to the 63 non-starters in a"
        " row that a parser puts in order, which are put in order and composed as a short run is.",
    )
    below, above, graphemes, two = "\u0316", "\u0301", "\u034f", "\u0344"
    # U+0344 is one mark, and two non-starters of one class, in each form but NONE.
    texts = {
        "one-class": "q" + below * 30,
        "host-name": "q" + two * 30,
        "order": "q" + below * 15 + two * 15,
        "order-otherwise": "q" + two * 15 + below * 15,
        "by-turns": "q" + (two + below) * 15,
        # Each is a letter and a mark, or marks alone, so the run is longer than it is written.
        "of-a-letter": "\u00e9" + below * 30,
        "of-two": "q" + "\u0344" * 16,
        "of-two-after": below * 29 + "\u0344",
        # The mark that composes is the run's last, and moves to its front or past what is there.
        "composes": "e" + below * 14 + two * 15 + above,
        "composes-twice": "u" + below * 12 + "\u0308" + two * 12 + above,
        "kana": "\u304b" + below * 10 + two * 10 + "\u3099",
        "kana-half-width": "\uff76" + "\uff9e" * 30,
        "hangul": "\u1100\u1161" + below * 5 + two * 15 + "\u11a8",
        "hangul-vowel": "\u1100" + below * 10 + two * 10 + "\u1161",
        "hangul-syllable": "\uac01" + two * 15 + below * 15,
    }
    for form in ("NFC", "NFD", "NFKC", "NFKD", CASEFOLD):
        for name, text in texts.items():
            w.read(f"{form.lower().replace('_', '-')}.{name}", text, normalization=form)
    otherwise = texts["order-otherwise"]
    w.read("none", otherwise, normalization="NONE")
    # U+034F is of class 0, so it stands between two runs. A text may hold one of its own.
    w.reads(
        "grapheme-joiner",
        (
            f"q{above * 7}{below * 7}{graphemes}{above * 7}{below * 7}",
            "q" + graphemes * 30,
            f"q{two * 7}{graphemes}{below * 7}{two * 7}{graphemes}{below * 7}",
        ),
    )
    # The form of it takes out what stood between two runs, and they are one.
    w.read("folded", "q" + two * 14 + "\u00ad" + below * 14, normalization=CASEFOLD)
    w.read("folded", "q" + two * 14 + graphemes + below * 14, normalization=CASEFOLD)
    # The index is into the text, at the start of a run the form put in order.
    w.reads("refused", (otherwise + "!", "q" + below * 30 + "!", "e" + below * 29 + above + "!"))
    w.reads("mark-first", (below * 30, otherwise[1:]))
    # A run as long as a text may be, in a value as long as a parser admits.
    w.read("greatest", ("q" + two * 30) * 33, max_length=2048)
    w.read("greatest", two * 30, max_length=2048, start_add="\u0308")
    # The most non-starters in a row that a parser puts in order: a character before the run adds
    # three, and each of 30 marks adds two. U+1F82 reaches 63 in four forms, and U+01D5 62 in the
    # fifth.
    for form in ("NFC", "NFD", "NFKC", "NFKD", CASEFOLD):
        for before in ("\u1f82", "\u01d5"):
            w.read(f"{form.lower().replace('_', '-')}.most", before + two * 30, normalization=form)


def values(w: Writer) -> None:
    w.family(
        "values",
        "Texts that a form changes and the profile refuses: the index is into the text, at the"
        " character written whose form holds the one refused.",
    )
    w.reads(
        "nfc",
        ("e\u0301!", "!e\u0301", "e\u0301e\u0301!", "\u0958!", "\u00e9!", "\U000110a5\U000110ba!"),
    )
    w.reads("nfc-mark-first", ("\u0323\u0307a", "\u0307\u0323a", "\u0344"))
    w.reads("nfd", ("\u00e9!", "!\u00e9", "e\u0301!", "\uac01!"), normalization="NFD")
    w.reads(
        "nfkc",
        (
            "a\ufdfa",  # a letter's eighteen characters, a space among them
            "\ufdfa!",
            "\ufb01!",
            "\ufb01-",
            "a\u3000b",
            "a b",
            "\u00a8",
            "\u037a",
            "\u00bd",
            "a\u00bd",
            "\u2460a",
            "\U0001d7d9a",
            "\U0001d400\u2047",
        ),
        normalization="NFKC",
    )
    w.reads("nfkd", ("\ufb01\u00e9!", "\u309b", "a\u2025"), normalization="NFKD")
    w.reads(
        "medial-made",
        (
            "a\uff0eb",
            "a\uff0e",
            "a\uff0e.b",
            "\uff0ea",
            "a\u2025b",
            "a\u2024b",
            "a\ufe52\ufe63b",
            "a..b",
        ),
        normalization="NFKC",
        medial=".-",
    )
    w.reads(
        "empty-made", ("\u00ad", "\u200b\u2060\ufeff", "\u034f\ufe0f", ""), normalization=CASEFOLD
    )
    w.reads(
        "shorter",
        ("\u00ad1", "a\u00ad!", "\u00ad\u00ada\u00ad-", "a\u200d!", "\u200ca\u200c"),
        normalization=CASEFOLD,
    )
    # The fold removes what is default ignorable, assigned or not.
    w.reads(
        "unassigned-removed",
        ("a\u2065", "\u2065", "a\u2065!", "a\U000e0fff", "a\U000e0000b"),
        normalization=CASEFOLD,
    )
    w.reads(
        "folded", ("A!", "\u00c9\u00df!", "\u0130!", "1A", "a!", "\u1e9e-a"), normalization=CASEFOLD
    )
    w.reads(
        "ascii-folded", ("A!", "\u00c9!", "\u00c9A!", "a!", "1A"), normalization="ASCII_CASEFOLD"
    )
    # The profile is asked of the value, so a set that holds what the form never leaves admits nothing.
    w.reads("set-of-capitals", ("a", "A", "Aa"), exclude="a", normalization="ASCII_CASEFOLD")
    w.reads(
        "set-of-composed", ("e\u0301", "\u00e9", "\u00e9a"), exclude="\u00e9", normalization="NFD"
    )
    w.reads("set-of-mark", ("e\u0301", "\u00e9", "q\u0301"), exclude="\u0301")
    w.reads("medial-before-end", ("e\u0301-", "e\u0301--e", "e\u0301-e\u0301"), medial="-")


def joiners(w: Writer) -> None:
    w.family(
        "joiners",
        "U+200C and U+200D in each context of UTS #39 section 3.1.1.1 and out of it, as every"
        " version from 15.1 has the contexts.",
    )
    # A1, a ZWNJ between two letters that would join. The figures' words, then each joining type.
    w.read("a1", "\u0646\u0627\u0645\u0647\u200c\u0627\u06cc")
    for before, after in itertools.product("\u0628\u0627\u0621", repeat=2):
        w.read("a1-types", f"{before}\u200c{after}")
    # U+A872, of Phags-pa, joins to the left alone, and U+A840 on both sides.
    for pair in ("\ua872\u200c\ua840", "\ua840\u200c\ua872", "\ua872\u200c\ua873"):
        w.read("a1-types", pair)
    w.reads(
        "a1-marks-before",
        ("\u0628\u064e\u200c\u0628", "\u0628\u064e\u0651\u200c\u0627", "\u0627\u064e\u200c\u0628"),
    )
    w.reads("a1-no-neighbour", ("\u0628\u200c", "\u0628\u200c!", "\u0628\u200c1", "a\u200c\u0628"))
    w.reads(
        "a1-scripts",
        ("\u0628\u200c\u0712", "\u0712\u200c\u0628", "\u0712\u200c\u0712", "\u0640\u200c\u0712"),
    )
    w.reads("a1-not-zwj", ("\u0628\u200d\u0628", "\u0628\u064e\u200d\u0628"))
    # A2, a ZWNJ after a virama and before a letter.
    w.read("a2", "\u0d26\u0d43\u0d15\u0d4d\u200c\u0d38\u0d3e\u0d15\u0d4d\u0d37\u0d3f")
    w.reads(
        "a2-marks",
        (
            "\u0915\u094d\u200c\u0937",
            "\u0915\u093c\u094d\u200c\u0937",
            "\u0915\u094d\u0951\u200c\u0937",
            "\u0915\u094d\u200c\u0951\u0937",
            "\u0915\u0941\u094d\u200c\u0937",
            "\u0915\u094d\u0941\u200c\u0937",
            "\u0915\u094d\u200c\u0941\u0937",
        ),
    )
    w.reads(
        "a2-no-neighbour",
        (
            "\u0915\u094d\u200c",
            "\u0915\u094d\u200c1",
            "\u0915\u094d\u200c\u0966",
            "\u0915\u200c\u0937",
            "\u093e\u094d\u200c\u0937",
        ),
    )
    w.reads(
        "a2-scripts",
        ("\u0915\u094d\u200c\u0995", "\u0915\u094d\u200ca", "\u0995\u09cd\u200c\u0995"),
    )
    # B, a ZWJ after a virama and not before a vowel sign.
    w.read("b", "\u0dc1\u0dca\u200d\u0dbb\u0dd3\u0dbd\u0d82\u0d9a\u0dcf")
    w.reads(
        "b-marks",
        (
            "\u0915\u094d\u200d",
            "\u0915\u094d\u200d\u0937",
            "\u0915\u093c\u094d\u200d\u0937",
            "\u0915\u094d\u0951\u200d\u0937",
            "\u0915\u0941\u094d\u200d",
            "\u0915\u094d\u0941\u200d",
        ),
    )
    w.reads(
        "b-vowel",
        ("\u0915\u094d\u200d\u093f", "\u0915\u094d\u200d\u0941", "\u0915\u094d\u200d\u0951"),
    )
    w.reads(
        "b-no-neighbour", ("\u0915\u200d", "\u0915\u200d\u0937", "a\u200db", "\u093e\u094d\u200d")
    )
    w.reads("b-scripts", ("\u0915\u09cd\u200d", "\u0915\u094d\u200d\u0995", "\u0915\u094d\u200da"))
    # A virama that is a spacing mark, as Kawi's is, is one all the same, and no mark of the run.
    w.reads(
        "spacing-virama",
        (
            "\U00011f12\U00011f41\u200d\U00011f13",
            "\U00011f12\U00011f41\u200c\U00011f13",
            "\U00011f12\U00011f41\U00011f41\u200d",
            # The joiner's context begins at the first virama, and not at the nearest.
            "\U00011f12\U00011f41\U00011f42\u200d",
            "\U00011f12\U00011f41\U00011f42\u200c\U00011f13",
        ),
    )
    w.reads(
        "two",
        (
            "\u0915\u094d\u200d\u200c",
            "\u0915\u094d\u200c\u200d",
            "\u0915\u094d\u200d\u0937\u200d",
            "\u0628\u200c\u200c\u0628",
        ),
    )
    # The context is asked of the value, and the index is into the text.
    w.reads("in-value", ("\u0958\u094d\u200d\u0937", "\u0958\u200d\u0937", "e\u0301\u200d"))
    w.reads("in-value-nfkc", ("\ufe91\u200c\ufe91", "\ufb01\u200c"), normalization="NFKC")
    w.reads(
        "no-form", ("\u0915\u094d\u200d\u0937", "\u0915\u200d\u0937"), normalization="NONE", **BY_ID
    )
    w.reads(
        "medial-around",
        ("\u0915\u094d\u200d-\u0937", "\u0915-\u200d\u0937", "a-\u200db"),
        medial="-",
    )
    # A letter is one of any category L, and Common and Inherited are no second script.
    w.reads(
        "letters",
        (
            "\u0915\u094d\u200c\u02bc",
            "\u02bc\u094d\u200c\u0915",
            "\u02bc\u094d\u200d",
            "\u0e46\u0e3a\u200d",
            "\u0915\u094d\u200c\u02bc\u200c",
            "\u0915\u094d\u200c\u2160",
        ),
    )
    # U+0640 is Join_Causing, which is neither of the sides of A1.
    w.reads("a1-join-causing", ("\u0628\u200c\u0640", "\u0640\u200c\u0628", "\u0640\u200c\u0640"))
    # What is Transparent for its category alone: a nonspacing mark, an enclosing one and a format.
    w.read("a1-transparent", "\u0628\u0670\u200c\u0628")
    for c in "\u20dd\ufff9":
        w.read("a1-transparent", f"\u0628{c}\u200c\u0628", continue_add=c)
    # U+11301 is of the Script Grantha, and Tamil is in its Script_Extensions alone.
    w.reads(
        "scripts-not-extensions",
        ("\u0b95\U00011301\u0bcd\u200c\u0b95", "\u0b95\U00011301\u0bcd\u200d"),
    )
    # An exclusion reaches a joiner, whose context is then not asked.
    for joiner, other in (("\u200c", "\u200d"), ("\u200d", "\u200c")):
        in_context = f"\u0915\u094d{joiner}\u0937"
        w.read("excluded", in_context, exclude=joiner)
        w.read("excluded", f"a{joiner}b", exclude=joiner)
        w.read("excluded", in_context, exclude=other)
    # A context is asked of the value as it is, and not of its NFC: U+0B94 is a letter, and its NFD
    # a letter and a spacing mark.
    for form in ("NFC", "NFD", "NONE"):
        w.reads(
            f"of-{form.lower()}",
            ("\u0b94\u0bcd\u200c\u0b95", "\u0b94\u0bcd\u200d", "\u0b92\u0bd7\u0bcd\u200c\u0b95"),
            normalization=form,
        )


def not_joiners(w: Writer) -> None:
    w.family(
        "no-joiners",
        "U+200C and U+200D where no context is asked: before an identifier, under a base that has"
        " neither, and in a form that removes them.",
    )
    w.reads("ascii", ("a\u200db", "a\u200c", "\u200da", "ab\u200c\u200d"), **ASCII_ONLY)
    w.reads("bare", ("$\u200c", "\u200d"), start_add="$", **BARE)
    w.reads(
        "folded",
        ("a\u200db", "\u0628\u200c\u0628", "\u0915\u094d\u200d\u0937", "\u200c\u200d", "\u200c1"),
        normalization=CASEFOLD,
    )


def lengths(w: Writer) -> None:
    w.family(
        "choice-lengths",
        "A text's length in code points at each edge of the default, of the greatest and of"
        " lengths between, in characters of one octet of UTF-8 to four.",
    )
    # A letter of each size in UTF-8: one octet, two, three and four. Each counts one code point.
    letters = {1: "a", 2: "\u0436", 3: "\u4e00", 4: "\U00020000"}
    w.reads("default", ("a" * n for n in (255, 256, 257, 2048, 2049)))
    for size, letter in letters.items():
        if size == 1:
            continue
        most = 256 // size
        w.read(f"default-{size}", letter * most + "a" * (256 - most))
        w.read(f"default-{size}", letter * most + "a" * (257 - most))
        w.read(f"default-{size}", letter * 257)
    for greatest in (1, 2, 3, 4, 5, 255, 257, 1024, 2047, 2048):
        w.read(f"greatest-{greatest}", "a" * greatest, max_length=greatest)
        w.read(f"greatest-{greatest}", "a" * (greatest + 1), max_length=greatest)
    for size, letter in letters.items():
        if size == 1:
            continue
        w.read(f"one-of-{size}", letter * size, max_length=size)
        w.read(f"one-of-{size}", letter * size, max_length=size - 1)
        w.read(f"one-of-{size}", letter * size, min_length=size)
        w.read(f"one-of-{size}", letter * size, min_length=size + 1)
        most = 2048 // size
        w.read(f"upper-{size}", letter * most + "a" * (2048 - most), max_length=2048)
        w.read(f"upper-{size}", letter * most + "a" * (2049 - most), max_length=2048)
    w.reads("least", ("", "a", "ab", "abc"), min_length=2)
    w.read("least-of-none", "", min_length=0)
    w.read("least-of-one", "", min_length=1)
    w.read("least-of-one", "a", min_length=1)
    w.reads("least-of-default", ("a" * 255, "a" * 256, "a" * 257), min_length=256)
    w.reads("exact", ("abc", "abcd", "abcde"), min_length=4, max_length=4)
    w.reads("exact-upper", ("a" * 2047, "a" * 2048, "a" * 2049), min_length=2048, max_length=2048)
    # The length is judged before the profile, whatever the value holds.
    w.reads("before-the-text", ("1", "12", "1234", "!!!!"), min_length=2, max_length=3)
    w.reads("before-the-text-default", ("1" * 256, "1" * 257, "a" * 255 + "!", "a" * 256 + "!"))
    # It is of the value that the form makes, and not of the text.
    w.reads("the-value", ("e\u0301" * 256, "e\u0301" * 257))
    w.reads(
        "the-value-longer", ("\u3316" * 42 + "a" * 4, "\u3316" * 42 + "a" * 5), normalization="NFKC"
    )
    w.reads("the-value-longer", ("\u3316" * 43, "\u3316" * 256), normalization="NFKC")
    w.reads(
        "the-value-shorter",
        ("a" * 256 + "\u00ad" * 1792, "a" * 257 + "\u00ad" * 5, "a" + "\u00ad" * 5000),
        normalization=CASEFOLD,
    )
    w.read("the-value-small", "e\u0301", max_length=1)
    w.read("the-value-small", "e\u0301", min_length=2)
    w.read("the-value-small", "e\u0301", min_length=1, max_length=1)
    w.read("the-value-small", "e\u0301", max_length=1, normalization="NONE")
    w.read("the-value-grown", "\u00e9", max_length=1, normalization="NFD")
    w.read("the-value-grown", "\u00e9", max_length=2, normalization="NFD")
    w.read("the-value-grown", "\ufdfa", max_length=1, normalization="NFKC")
    w.read("the-value-grown", "\ufdfa", max_length=17, normalization="NFKC")
    w.read("the-value-grown", "\ufdfa", max_length=18, normalization="NFKC")
    w.read("the-value-grown", "\ufdfa", min_length=19, normalization="NFKC")
    w.read("the-value-emptied", "\u00ad", min_length=1, normalization=CASEFOLD)
    w.read("the-value-emptied", "\u00ad", min_length=0, normalization=CASEFOLD)
    w.read("the-value-emptied", "a\u00ad", min_length=2, normalization=CASEFOLD)
    w.reads("marks", ("q" + "\u0316" * 30,))
    # A character that each octet begins is counted one, whatever octets follow it.
    every = "a" + LEADS + LEADS_ADDED
    for n in (len(every), len(every) - 1):
        w.read("lead", every, continue_add=LEADS_ADDED, normalization="NONE", max_length=n)


def ceiling(w: Writer) -> None:
    w.family(
        "choice-ceiling",
        "A text of more than 8,192 code points, refused as a limit at the 8,193rd before its form is"
        " asked for, whatever the options and whatever its value would be.",
    )
    top = judge.CEILING
    # At the ceiling the text is judged by its value; one code point past it, it is a limit.
    w.read("edge", "a" * top)
    w.read("edge", "a" * (top + 1))
    w.read("edge", "a" * top, max_length=2048)
    w.read("edge", "a" * (top + 1), max_length=2048)
    # What the form makes of the text is no part of it: a text whose value is one letter is read at
    # the ceiling, and a limit above it.
    w.read("emptied", "a" + "\u00ad" * (top - 1), normalization=CASEFOLD)
    w.read("emptied", "a" + "\u00ad" * top, normalization=CASEFOLD)
    w.read("emptied", "a" + "\u00ad" * 20000, normalization=CASEFOLD)
    w.read("emptied", "\u00ad" * top, normalization=CASEFOLD)
    # A text of the ceiling whose value is longer than any length is refused for that, and one more
    # code point is a limit.
    for form in ("NFD", "NFKC"):
        w.read("grown", "\u00e9" * top, normalization=form)
        w.read("grown", "\u00e9" * (top + 1), normalization=form)
    w.read("grown", "\ufdfa" * top, normalization="NFKC")
    w.read("grown", "\ufdfa" * (top + 1), normalization="NFKC")
    # Far over, and a text that is a limit of the same kind under every option.
    w.read("far", "a" * 20000)
    w.read("far", "a" * 20000, min_length=2048, max_length=2048)
    w.read("far", "\U00020000" * 16385, normalization="NONE")
    # A character of more than one UTF-16 unit or UTF-8 octet is one code point, and the index counts
    # code points in the text (and octets, in octets).
    w.read("supplementary", "\U00020000" * top)
    w.read("supplementary", "\U00020000" * (top + 1))
    w.read("supplementary", "a" + "\U0001f600" * top)
    w.read("supplementary", "\u4e2d" * (top + 1))
    # Before the length of a value, a lone surrogate and the profile, at either side of it.
    w.read("first", "a" * top + chr(0xD835))
    w.read("first", "a" * (top - 1) + chr(0xD835))
    w.read("first", chr(0xDC00) + "a" * top)
    w.read("first", "1" * (top + 1))
    w.read("first", "!" * (top + 1), start_base=ASCII)
    w.read("first", "a" * (top + 1), min_length=2048, max_length=2048)
    w.read("first", "a" * (top + 1), max_length=1)
    w.read("first", "a" * top, min_length=2048, max_length=2048)
    # Octets: the 8,193rd character, or the maximal subpart of one, and its octet.
    e = b"\xc3\xa9"
    w.octets("octets", b"a" * (top - 1) + b"\xff")
    w.octets("octets", b"a" * top + b"\xff")
    w.octets("octets", b"\xbf" * top)
    w.octets("octets", b"\xbf" * (top + 1))
    w.octets("octets", e * top + b"\xff")
    w.octets("octets", e * (top - 1) + b"\xff")
    w.octets("octets", b"a" + b"\xe4\xb8" * top)
    w.octets("octets", b"\xe4\xb8" * (top + 1) + b"a")
    w.octets("octets", b"\xbf" * 32769, max_length=2048)


def surrogates(w: Writer) -> None:
    w.family(
        "choice-surrogates",
        "Texts that hold a lone surrogate, refused at the first of them whatever the profile and"
        " its form would make of the text.",
    )
    high, low = chr(0xD835), chr(0xDC00)
    w.reads("first", (high, low, high + "a", low + "a", chr(0xD800), chr(0xDBFF), chr(0xDFFF)))
    w.reads(
        "later", ("a" + high, "a" + low, "ab" + low + "c", "\U00020000" + high, "\U0001f600" + low)
    )
    w.reads("reversed", (low + high, "a" + low + high))
    # Before anything that the profile refuses, which stands earlier or later.
    w.reads("before-the-profile", ("1" + high, "!" + low, "a!" + high, "--" + low, high + "!"))
    w.read("before-the-form", "e\u0301" + high)
    w.read("before-the-form", "e\u0301!" + low)
    # What a form removes may have kept two halves apart.
    w.reads(
        "halves",
        (f"{high}\u200c{low}", f"a{high}\u00ad{low}", f"{high}\u200d{low}!", f"\u00ad{high}"),
        normalization=CASEFOLD,
    )
    for form in judge.FORMS:
        if form not in ("NFC", CASEFOLD):
            w.read("each-form", "A" + high, normalization=form)
    # A profile that adds one is made, and its parser refuses it all the same.
    w.read("added", high, start_add=high)
    w.read("added", "a" + high, continue_add=high)
    w.read("added", f"a{high}b", medial=high)
    w.read("excluded", "a" + high, exclude=high)
    # One counts one code point where the text is under the ceiling, and none is judged by a length
    # of the value, which a text that is not well formed has none of.
    w.read("length", high, max_length=1)
    w.read("length", high * 2, max_length=1)
    w.read("length", high, min_length=2)
    w.read("length", "a" + low * 255)
    w.read("length", "ab" + low * 255)


def octets(w: Writer) -> None:
    w.family(
        "choice-octets",
        "Octets that are no UTF-8, refused at the first that is part of no character.",
    )
    e = b"\xc3\xa9"
    bad = {
        "continuation": b"\x80",
        "overlong": b"\xc0\xaf",
        "overlong-three": b"\xe0\x80\xaf",
        "surrogate": b"\xed\xa0\x80",
        "surrogate-pair": b"\xed\xa0\xb5\xed\xb0\x80",
        "past-the-last": b"\xf4\x90\x80\x80",
        "never": b"\xff",
        "cut-two": b"\xc3",
        "cut-three": b"\xe4\xb8",
        "cut-four": b"\xf0\xa0\x80",
    }
    for name, run in bad.items():
        w.octets(name, run)
        w.octets(name, b"a" + run)
        w.octets(name, e + run + b"a")
    w.octets("before-the-profile", b"1!\xff")
    w.octets("before-the-form", b"e\xcc\x81!\xff")
    w.octets("replacement-added", b"a\xff", continue_add="\ufffd")
    w.octets("folded", b"\xc2\xad\xff", normalization=CASEFOLD)
    w.octets("length", b"\xff", max_length=1)
    w.octets("length", b"\xff\xff", max_length=1)
    w.octets("length", b"\xff", min_length=2)
    w.octets("length", b"a" * 255 + b"\xff")
    w.octets("length", b"a" * 256 + b"\xff")
    # At the very end, after a whole character and in front of one, and after one of four octets.
    grass, lily = "\U00020000".encode(), "\u4e2d".encode()
    for name, run in bad.items():
        w.octets(name, e + run)
        w.octets(name, run + e)
        w.octets(name, grass + lily + run)
    # An octet that continues nothing before each octet of a text. Within a character it stands in
    # the place of the octet that would continue it.
    text = b"a" + e + lily + grass + b"1"
    for at in range(len(text) + 1):
        w.octets("added", text[:at] + b"\xbf" + text[at:])
    for run in (b"\x80" * 2, b"\xbf" * 8, b"\xff" * 2, b"\xc3" * 2, b"\xf0\x9f\x98"):
        w.octets("alone", run)
    # Before anything that the profile refuses, whichever is first, under each form and no form.
    for text in (b"1\xbf", b"!" + e + b"\xbf", b"a--\xbf", e + b"!\xbf", b"\xbf1!"):
        w.octets("before-the-profile", text)
    for form in judge.FORMS:
        if form != "NFC":
            w.octets("each-form", b"A" + e + b"\xbf", normalization=form)
    # Octets that are no UTF-8 have no value, so no length of one refuses them; they are counted for
    # the ceiling alone, one for each whole character and one for each maximal subpart of a sequence
    # that is no UTF-8, the one U+FFFD a decoder puts in its place; an index counts octets.
    for least, most in ((4, 4), (5, 5), (3, 3), (3, 4)):
        w.octets("length", b"a" + e + b"\xbf" * 2, min_length=least, max_length=most)
        w.octets("length", b"\xbf" * 4, min_length=least, max_length=most)
    for n in (256, 257):
        w.octets("length", b"a" * (n - 1) + b"\xbf")
        w.octets("length", b"\xbf" * n)
        w.octets("length", b"a" * (n % 2) + e * 254 + b"a\xbf")
        w.octets("length", b"a" * (n - 2) + b"\xf0\x9f\x98\xff")
    # An octet that begins a character, and one just below or just above those that may come second,
    # by Table 3-7: the two alone, and with the octets that would finish the character.
    for lead in range(0xC2, 0xF5):
        least = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        greatest = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        for second in (least - 1, greatest + 1):
            w.octets("lead", bytes([0x62, lead, second]))
            if lead >= 0xE0:
                w.octets("lead", bytes([0x62, lead, second, *[0x80] * (1 + (lead >= 0xF0))]))


def order(w: Writer) -> None:
    w.family(
        "first-fault",
        "Texts with more than one thing wrong, refused for the first from the left.",
    )
    w.reads("plain", ("1!", "!1", "a!b?", "a b!", "ab!\U0001f600", "\U00020000!!", "\u0301!"))
    w.reads(
        "medials",
        (
            "-",
            "--",
            "-!",
            "a-!",
            "a--!",
            "a!-",
            "a!--",
            "a-b--c!",
            "a.-",
            "a-b!-",
            "-a--",
            "\U00020000--",
        ),
        **DOTTED,
    )
    w.reads("nothing-else", (" ", "\t", "\n", "a\n", " a", "a ", "a\u0000", "\ufeffa"))


def options(w: Writer) -> None:
    w.family(
        "options",
        "Options that make no parser: a profile that admits nothing or is ambiguous, a character"
        " that cannot be seen added to one, and lengths that admit nothing.",
    )
    w.refuse("empty-start", **BARE)
    w.refuse("empty-start", start_base=NONE)
    w.refuse("empty-start", start_base=NONE, continue_add="a")
    w.refuse("empty-start", start_base=NONE, start_add="ab", exclude="ba")
    letters = "".join(map(chr, (*range(0x41, 0x5B), *range(0x61, 0x7B))))
    w.refuse("empty-start", start_base=ASCII, exclude=letters)
    for text in ("a", "1", "_", "\u00b7", "\u4e00", "\U00020000", "-a", "\u0301"):
        w.refuse("medial-in-base", medial=text)
    w.refuse("medial-in-base", medial="_", **ASCII_ONLY)
    w.refuse("medial-in-base", medial="\u309b", continue_base=ID)
    w.refuse("medial-added", medial="-", start_add="-")
    w.refuse("medial-added", medial="-", continue_add="-")
    w.refuse("medial-added", medial=".-", continue_add="$.")
    for c in "\u00ad\u200b\u2060\u034f\ufe0f\u3164\U000e0001\u0000\u0009\u000a\u007f\u0085\u00a0\u2003\u2028\u3000":
        w.refuse("invisible-start", start_add=c)
        w.refuse("invisible-continue", continue_add="$" + c)
        # Those that XID_Continue has already would be refused as medial characters for that too.
        w.refuse("invisible-medial", medial=c, **ASCII_ONLY)
    for c in "\u200c\u200d":
        w.refuse("invisible-start", start_add=c)
        w.refuse("invisible-continue", continue_add=c)
        w.refuse("invisible-medial", medial=c, **ASCII_ONLY)
    w.refuse("invisible-excluded", start_add="\u00ad", exclude="\u00ad")
    # Controls that are no white space, and default ignorable code points that are not assigned.
    for c in "\u0001\u001f\u0080\u009f\u2065\U000e0fff":
        w.refuse("control-or-unassigned-start", start_add=c)
        w.refuse("control-or-unassigned-continue", continue_add="$" + c)
        w.refuse("control-or-unassigned-medial", medial=c)
    for least, greatest in (
        (None, 0), (None, -1), (None, 2049), (None, 2**31 - 1), (None, -(2**31)),
        (-1, None), (257, None), (2048, None), (-(2**31), None),
        (2, 1), (1, 0), (-1, 0), (2049, 2048), (2049, 2049), (0, 0), (-1, 2048), (2**31 - 1, 2048),
    ):  # fmt: skip
        given = {"min_length": least, "max_length": greatest}
        w.refuse("lengths", lengths=True, **{k: v for k, v in given.items() if v is not None})


def sampled(w: Writer) -> None:
    w.family(
        "sampled",
        "Texts joined at random from pieces of the other families, under profiles of every form.",
    )
    draw = random.Random(3987)
    pieces = [
        "a", "Z", "1", "_", "-", ".", " ", "!", "$", "\u00e9", "e\u0301", "\u0323\u0307", "\ufb01",
        "\u212b", "\u00df", "\u03a3", "\u0345", "\u0661", "\u0628", "\u064e", "\u0915\u094d", "\u0958", "\uac01",
        "\u1112\u1161\u11ab", "\u3042\u3099", "\uff76\uff9e", "\uff0e", "\u2025", "\u00ad", "\u4e00", "\uff21",
        "\U00020000", "\U0001D400", "\U00010400", "\U0001F600", "\U0001D7D9",
    ]  # fmt: skip
    kinds = [
        {}, DOTTED, ASCII_ONLY, BY_ID, SPACED, {"start_add": "_$", "continue_add": "$"},
        {"medial": ".", "exclude": "_1"}, {"max_length": 5}, {"min_length": 2},
    ]  # fmt: skip
    made = 0
    while made < 60:
        chosen = {"normalization": draw.choice(judge.FORMS), **draw.choice(kinds)}
        # Half begin with a letter, so that more than the first character is asked.
        text = draw.choice(("", "a")) + "".join(draw.choices(pieces, k=draw.randint(1, 5)))
        try:
            w.read("text", text, **chosen)
        except ValueError as e:
            if "asks the same" not in str(e):
                raise
            continue
        made += 1


def marks_in_a_row(w: Writer) -> None:
    w.family(
        "choice-marks-in-a-row",
        "Texts with more than 30 marks in a row, UAX #15's Stream-Safe limit counted in the text as"
        " written and refused as a limit after the input ceiling and a lone surrogate, and before"
        " the form, the value's length and the profile.",
    )
    above, below = "\u0301", "\u0316"

    def read(group: str, text: str, **options) -> None:
        # A text that an earlier family asks the same of is that family's, and is not asked again.
        try:
            w.read(group, text, **options)
        except ValueError as e:
            if "asks the same" not in str(e):
                raise

    def reads(group: str, texts, **options) -> None:
        for text in texts:
            read(group, text, **options)

    def octets(group: str, data: bytes, **options) -> None:
        w.octets(group, data, **options)

    folded = {"normalization": CASEFOLD}

    def turns(n: int) -> str:
        return ((above + below) * (n // 2 + 1))[:n]

    for n in (29, 30, 31, 32):
        read("boundary", "q" + above * n)
    reads("boundary", ("q" + turns(30), "q" + turns(31)))
    for n in (30, 31):
        reads("at-start", (above * n, turns(n)))
    reads("at-start", (above * 30 + "q" + above * 30, above * 30 + "q" + above * 31))
    reads("at-start", ("\u200c" + above * 31, "\u200c\u200c" + above * 30), **folded)
    # A mark of each category, whatever its combining class: U+0E31 and U+0903 are of class 0.
    for start, mark in (
        ("q", "\u0328"), ("\u0e01", "\u0e31"), ("\u0915", "\u0903"), ("q", "\U0001d165"),
        ("q", "\u20dd"), ("q", "\u0488"), ("q", "\ua670"), ("\U0001d400", "\U0001d167"),
    ):  # fmt: skip
        reads("kinds", (start + mark * 30, start + mark * 31))
    mixed = ("\u0301\u0903\u20dd" * 11)[:31]
    reads("kinds", ("q" + mixed[:30], "q" + mixed, "q" + above * 15 + "\U0001d167" + above * 15))
    # A default ignorable that is no mark joins the two sides of it, assigned or not. The form
    # takes it out of 30, so the text is read, and the run of 31 is refused before the form.
    ignorables = (
        "\u00ad\u061c\u115f\u1160\u180e\u200b\u200c\u200d\u200e\u2060\u2065\u3164\ufeff\uffa0"
        "\ufff0\U0001d173\U000e0001\U000e0020\U000e0fff"
    )
    for c in ignorables:
        read("ignorable", "q" + above * 15 + c + above * 16, **folded)
        read("ignorable", "q" + above * 15 + c + above * 15, **folded)
    read("ignorable", "q" + above * 15 + "\u00ad" + above * 16)
    read("ignorable", "q" + above * 15 + "\u00ad" + above * 15)
    read("ignorable-many", "q" + above * 15 + "\u200c" * 100 + above * 16, **folded)
    read("ignorable-many", "q" + (turns(10) + "\u00ad") * 3 + above, **folded)
    for text in ("q\u200c" + above * 31, "q\u200c" + above * 30, "q" + above * 31 + "\u200c"):
        read("ignorable-beside", text, **folded)
    read("ignorable-beside", "q" + above * 30 + "\u200c", **folded)
    read("ignorable-beside", "q" + above * 20 + "\u200cq\u200c" + above * 20, **folded)
    # One that is a mark counts as a mark.
    for c in "\u034f\u17b4\u180b\ufe0f\U000e0100":
        reads("ignorable-mark", ("q" + above * 30 + c, "q" + c * 30, "q" + c * 31))
    # U+FF9E and U+FF9F count, and other letters and symbols of the voiced sound marks do not.
    for c in "\uff9e\uff9f":
        reads(
            "sound-marks",
            ("\uff76" + c * 30, "\uff76" + c * 31, "q" + above * 15 + c + above * 15),
        )
    reads("sound-marks", ("\uff76" + ("\uff9e\uff9f" * 16)[:31], "\uff9e" * 31))
    read("sound-marks", "\uff76" + "\u3099" * 31)
    for c in "\u309b\u309c\uff70\u02bc":
        read("not-sound-marks", "q" + above * 15 + c + above * 16)
        read("not-sound-marks", "q" + above * 15 + c + above * 15, normalization="NFKC")
    # Anything else ends a run: a letter, a digit, a control, a Hangul vowel that NFC composes with
    # the syllable before it, a character that only a profile admits. A medial one is admitted
    # between two runs of 30.
    for c in "q1\u0000\u00b7\u0640\u1161\u4e00\uac00":
        read("starter", "q" + above * 30 + c + above * 30)
    for c in " !\ufffd\U0001f600":
        read("starter", "q" + above * 30 + c + above * 30, medial=c)
        read("starter", "q" + above * 30 + c + above * 31, medial=c)
    read("starter", "q" + above * 31 + "q")
    read("starter", "q" + above * 30 + "q" + above * 31)
    # The first run past 30 is named, by its first mark, as an index in code points.
    reads(
        "position",
        (
            "q" + above * 31 + "q" + above * 31,
            "q" + above * 10 + "!" + above * 31,
            "\U00020000" * 3 + above * 31,
            "\U0001f600" + above * 30 + "\U0001f600" + above * 31,
        ),
    )
    # The marks are counted in the text as written, whatever the form makes of them. A form that
    # takes the marks out, or puts more in, is asked after.
    read("as-written", "q" + "\u034f" * 31, **folded)
    read("as-written", "q" + "\u034f" * 30, **folded)
    reads("as-written", ("q" + "\u0344" * 16, "q" + "\u0344" * 31, "q" + "\u0344" * 15 + "\u0301"))
    # Under each form, as it is and with a run of 30.
    for form in judge.FORMS:
        read("form", "q" + above * 31, normalization=form)
        read("form", "q" + turns(30), normalization=form)
        read("form", "\uff76" + "\uff9e" * 31, normalization=form)
    # A text may be long, and its run long.
    reads("long", ("q" + above * 1024, "q" + turns(4096), above * 4096), max_length=2048)
    read("long", ("q" + turns(30)) * 64, max_length=2048)
    read("long", ("q" + turns(30)) * 63 + "q" + turns(31), max_length=2048)
    read("long", ("q" + turns(15) + "\u200c" + turns(15)) * 64, max_length=2048, **folded)
    read("long", ("q" + turns(16) + "\u200c" + turns(15)) * 64, max_length=2048, **folded)
    # The two texts of 65,536 characters that issue #34 timed are over the input ceiling, and are
    # refused for it. These are their pattern at the input ceiling, which is refused as marks.
    read("timed", ("\uff76" + "\uff9e\uff9f" * 4096)[:8192], normalization="NFKC")
    read("timed", ("q" + (turns(30) + "\u200c") * 270)[:8192], **folded)

    # The order: the input ceiling, then a lone surrogate or octets of no UTF-8, then the run, then
    # the form, the value's length and the profile.
    read("order-ceiling", "q" + above * 31 + "a" * 8160)
    read("order-ceiling", "q" + above * 31 + "a" * 8161)
    read("order-ceiling", "q" * 8192 + above * 31)
    read("order-ceiling", "q" * 8191 + above * 31)
    read("order-ceiling", "q" + above * 31 + "q" * 8200)
    read("order-ceiling", "q" + above * 31 + "a" * 8161, normalization="NONE")
    read("order-ceiling", "q" + above * 31 + "a" * 8161, normalization="ASCII_CASEFOLD")
    high, low = chr(0xD835), chr(0xDC00)
    for c in (high, low):
        read("order-ill-formed", "q" + above * 20 + c + above * 20)
        read("order-ill-formed", c + above * 31)
        read("order-ill-formed", "q" + above * 31 + c)
    reads(
        "order-ill-formed",
        (
            "q" + above * 20 + high + above * 31,
            above * 31 + high,
            above * 15 + low + high + above * 16,
            "q" + above * 15 + high + "\u200c" + low + above * 16,
        ),
    )
    reads("order-ill-formed", ("q" + above * 31 + high, above * 31 + low), normalization="NONE")
    read("order-ill-formed", "q" + above * 31 + low, normalization="ASCII_CASEFOLD")
    a, zwnj = above.encode(), "\u200c".encode()
    bad = {
        "continuation": b"\x80",
        "overlong": b"\xc0\xaf",
        "surrogate": b"\xed\xa0\x80",
        "past-the-last": b"\xf4\x90\x80\x80",
        "never": b"\xff",
        "cut-mark": b"\xcc",
        "cut-four": b"\xf0\x9d\x85",
    }
    for name, run in bad.items():
        octets(f"order-octets.{name}", b"q" + a * 15 + run + a * 16)
        octets(f"order-octets.{name}", b"q" + run + a * 31)
        octets(f"order-octets.{name}", b"q" + a * 31 + run)
    octets("order-octets.first", b"\xff" + a * 31)
    octets("order-octets.first", a * 31 + b"\xff")
    octets("order-octets.index", b"q" + a * 20 + b"\xff" + a * 31)
    octets("order-octets.index", "\U00020000".encode() * 2 + b"\xff" + a * 31)
    octets("order-octets.cut", b"q" + a * 30 + b"\xcc")
    octets("order-octets.cut", b"q" + a * 30 + b"\xcc" + a)
    octets("order-octets.joined", b"q" + a * 15 + zwnj + a * 16 + b"\xff", **folded)
    octets("order-octets.joined", b"\xff" + a * 15 + zwnj + a * 15, **folded)
    octets("order-octets.ceiling", b"q" + a * 8192 + b"\xff")
    # The run comes before the value's length and the profile.
    read("order-length", "q" + above * 40, max_length=5)
    read("order-length", "q" + above * 31, max_length=1)
    read("order-length", "q" + above * 31, min_length=100)
    read("order-length", "q" + above * 30, min_length=100)
    read("order-length", "q" + above * 30, max_length=5)
    read("order-length", "q" + "\u034f" * 31, min_length=2, **folded)
    read("order-profile", "1" + above * 31)
    read("order-profile", "!" + above * 31)
    read("order-profile", "q" + above * 31 + "!")
    read("order-profile", "q!" + above * 31)
    read("order-profile", "q" + above * 31, start_base=ASCII, continue_base=ASCII)
    read("order-profile", "q" + above * 31, continue_base=NONE, start_base=XID)
    read("order-profile", "q" + above * 30, continue_base=NONE, start_base=XID)
    read("order-profile", "q" + above * 15 + "\u200c" + above * 16)
    read("order-profile", "q\u200c" + above * 31, medial="-")
    read("order-profile", "q--" + above * 31, **DOTTED)
    # Two runs split by ASCII letters, so that a port which skips ASCII a word at a time still
    # resets its count at the letters: each is read. The same runs with no letter between them are
    # one run, refused at its first mark.
    for first, second in ((15, 16), (16, 16), (20, 20), (30, 30)):
        for letters in (1, 7, 8, 9, 15, 16, 17, 24):
            read("split", "q" + above * first + "a" * letters + below * second)
        read("joined", "q" + above * first + below * second)
    # The same from other offsets, for a port that skips only aligned words of ASCII: two letters
    # before the first run, whose letters then start on a word in UTF-8 where the first run is 15,
    # or a letter of one UTF-16 unit and three octets of UTF-8 in place of the first.
    for first, second in ((15, 16), (16, 16), (20, 20), (30, 30)):
        for start in ("qq", "\u4e00"):
            for letters in (1, 7, 8, 9, 15, 16, 17, 24):
                read("split-even", start + above * first + "a" * letters + below * second)
            read("joined-even", start + above * first + below * second)

    # A counted mark that a form makes three marks: U+0CCB and U+0DDD in NFD, and U+0F77 and U+0F79
    # in NFKC, each after a letter it may follow. Ten are 30 marks in the identifier and eleven 33,
    # and ten and a U+0301 31; each text is 11 marks or fewer as written, and is read.
    for start, mark, form in (
        ("\u0c95", "\u0ccb", "NFD"), ("\u0d9a", "\u0ddd", "NFD"),
        ("\u0f40", "\u0f77", "NFKC"), ("\u0f40", "\u0f79", "NFKC"),
    ):  # fmt: skip
        reads("three-marks", (start + mark * 10, start + mark * 10 + above, start + mark * 11),
              normalization=form)  # fmt: skip
    # The same under each other form that makes three marks of them: NFKD for the first two, and
    # NFKD and NFKC_CASEFOLD for the last two (docs/answers.md, Marks in a row).
    for start, mark, forms in (
        ("\u0c95", "\u0ccb", ("NFKD",)), ("\u0d9a", "\u0ddd", ("NFKD",)),
        ("\u0f40", "\u0f77", ("NFKD", CASEFOLD)), ("\u0f40", "\u0f79", ("NFKD", CASEFOLD)),
    ):  # fmt: skip
        for form in forms:
            reads("three-marks", (start + mark * 10, start + mark * 10 + above, start + mark * 11),
                  normalization=form)  # fmt: skip
    # A letter after a run whose form begins with a mark: U+0E33 and U+0EB3, whose NFKC, NFKD and
    # NFKC_CASEFOLD begin with U+0E4D and U+0ECD, a mark of class 0, so the form adds one mark to the
    # run before them. After 29 marks the identifier holds 30 marks in a row, and after 30 it holds
    # 31; each text is read, as it holds 30 marks or fewer as written.
    for start, mark, letter in (("\u0e01", "\u0e48", "\u0e33"), ("\u0e81", "\u0ec8", "\u0eb3")):
        for form in ("NFKC", "NFKD", CASEFOLD):
            reads("letter-after", (start + mark * 29 + letter, start + mark * 30 + letter),
                  normalization=form)  # fmt: skip
    # The identifier a text reads to is a text a write is given. Where a form lengthened a run past
    # 30 marks, the identifier is refused as a text, at that run's first mark in it, under the same
    # options: so a write of the identifier read is refused (docs/answers.md, Marks in a row).
    for family, case in accepted_identifiers(w):
        if judge.run_of_marks(case["accepted"]) is not None:
            read(f"identifier-read.{family}", case["accepted"], **options_of(case))


def accepted_identifiers(w: Writer):
    """Each accepted case of the families written so far whose identifier is not its text, by its
    family: the identifier is a text that a write of the identifier read is given."""
    for family in w.families:
        for case in family.cases:
            if "accepted" in case and case["accepted"] != case["input"]:
                yield family.name, case


def options_of(case: dict) -> dict:
    texts = ("start_add", "continue_add", "medial", "exclude")
    given = case.get("options", {})
    return {k: lc.as_text(v) if k in texts else v for k, v in given.items()}


def identifiers_written(w: Writer) -> None:
    w.family(
        "identifiers-written",
        "The identifier that each accepted case of the other families reads, where its form changed"
        " the text, read under the same options: it is in its form, so it reads as itself, and a"
        " write of the identifier read appends it as it is.",
    )
    for family, case in list(accepted_identifiers(w)):
        options = options_of(case)
        identifier = case["accepted"]
        if judge.run_of_marks(identifier) is not None:
            continue  # choice-marks-in-a-row asks it, refused
        if judge.judge(judge.Options(**options), identifier) != judge.Answer(value=identifier):
            raise ValueError(f"{case['id']}: its identifier does not read as itself")
        try:
            w.read(family, identifier, **options)
        except ValueError as e:
            # An identifier that another case reads already is asked there.
            if "asks the same" not in str(e):
                raise


def hold_written_again(families: list[lc.Family]) -> int:
    """The contract's rule of a value refused for a constraint on the value read: that value,
    written again under all the case's options, is refused for the same constraint with the same
    count. Here the value is the identifier, a text, and its write is judged as its read is, so the
    write again is the read of the identifier, which every length counts as it counts the value. A
    reader has the value by a read with the case's options but the two lengths, and the greatest
    ``max_length``: where that read refuses the text, no read gives a value, and nothing is written
    again. Each case it reads is held to the rule, and none holds a value whose run of marks a form
    lengthened past 30, whose write would be refused for the run, which no case can state. It
    answers how many cases are written again."""
    held = 0
    for family in families:
        for case in family.cases:
            refused = case.get("refused", {})
            if "constraint" not in refused or "input" not in case:
                continue
            given = options_of(case)
            lenient = {**given, "min_length": 0, "max_length": judge.GREATEST_LENGTH}
            read = judge.judge(judge.Options(**lenient), lc.as_text(case["input"]))
            if read.reason or read.constraint:
                continue  # no read gives a value, and nothing is written again
            value = read.value
            if judge.run_of_marks(value) is not None:
                raise ValueError(f"{case['id']}: its value has a run of marks past 30")
            again = answer(judge.judge(judge.Options(**given), value))
            if again != {"refused": refused}:
                raise ValueError(f"{case['id']}: its value written again is {again}, not {refused}")
            held += 1
    return held


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    for write in (
        shapes, properties, profiles, forms, long_runs, values, joiners, not_joiners, lengths, ceiling,
        surrogates, octets, order, options, sampled, marks_in_a_row, identifiers_written,
    ):  # fmt: skip
        write(w)
    hold_written_again(w.families)
    return w.families, []


if __name__ == "__main__":
    lc.main_write(HERE, families)
