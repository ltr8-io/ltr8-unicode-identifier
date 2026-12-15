"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the format below, the README's tables against the files, and that the
suite is as ``write_cases.py`` writes it. It also works out every answer again from the standards
and ``ucd/``, as ``judge.py`` does, and holds each case to one answer from Unicode 15.0 to 18.0.
Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and neither compares it with the
writer nor works its answers out: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import judge  # noqa: E402
import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

JOINERS = "joiners"
TEXTS = ("start_add", "continue_add", "medial", "exclude")


def a_text(v):
    return lc.text_fault(v)


def marks(case: dict) -> list[str]:
    """The hub's own capability: a joiner in the input, under a Continue that has it from 15.1 and
    a form that keeps it."""
    if case.get("format") != write_cases.IDENTIFIER or "input" not in case:
        return []
    rests = judge.rests_on_a_joiner(options_of(case), lc.as_text(case["input"]))
    return [JOINERS] if rests else []


def options_of(case: dict) -> judge.Options:
    given = case.get("options", {})
    return judge.Options(**{k: lc.as_text(v) if k in TEXTS else v for k, v in given.items()})


BASE = lc.a_string("|".join(judge.BASES))
LENGTH = lc.an_int(-lc.LARGEST)
SPEC = lc.Spec(
    {
        "identifier": lc.Format(
            "identifier",
            octets=True,
            options={
                "start_base": BASE,
                "continue_base": BASE,
                **dict.fromkeys(TEXTS, a_text),
                "normalization": lc.a_string("|".join(judge.FORMS)),
                "min_length": LENGTH,
                "max_length": LENGTH,
            },
            reasons=dict.fromkeys(judge.REASONS, True),
            constraints=frozenset({"min_length", "max_length"}),
            defaults=frozenset({"min_length", "max_length"}),
            value=a_text,
            options_refused=True,
            refusal_value=True,
        ),
        write_cases.MARKS: lc.Format(
            write_cases.MARKS,
            octets=True,
            reasons={judge.MARKS_IN_A_ROW: True},
            value=lambda v: None if v is True else "no true",
        ),
    },
    marks,
)


def answer_fault(case: dict) -> str | None:
    """What is wrong with a case's answer, worked out from the standards and ``ucd/``."""
    if case["format"] == write_cases.MARKS:
        return marks_fault(case)
    options = options_of(case)
    text = lc.as_text(case.get("input", ""))
    fault = judge.unstable(options, text)
    if fault:
        return fault
    no_parser = judge.no_lengths(options) or judge.incoherent(options)
    if "input" not in case and "octets" not in case:
        return None if no_parser else "the options make a parser"
    if no_parser:
        return "the options make no parser"
    if "octets" in case:
        answer = judge.judge_octets(options, bytes.fromhex(case["octets"]))
    else:
        answer = judge.judge(options, text)
    stated = {k: case[k] for k in ("refused", "accepted") if k in case}
    worked_out = write_cases.answer(answer)
    return None if stated == worked_out else f"the answer is {worked_out}, not {stated}"


def marks_fault(case: dict) -> str | None:
    if "octets" in case:
        characters = judge.characters_in(bytes.fromhex(case["octets"]))
    else:
        characters = judge.characters_at(lc.as_text(case["input"]))
    fault = judge.marks_unstable(characters)
    if fault:
        return fault
    stated = {k: case[k] for k in ("refused", "accepted") if k in case}
    worked_out = write_cases.marks_answer(judge.judge_marks(characters))
    return None if stated == worked_out else f"the answer is {worked_out}, not {stated}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.cases:
        lc.main_check(SPEC, args.cases, None)
    cases = HERE.parent / "cases"
    faults: list[str] = []
    for path in lc.family_files(cases):
        data = lc.read_file(path, faults) or {"cases": []}
        for case in data["cases"]:
            fault = answer_fault(case)
            if fault:
                faults.append(f"{path.name}: case {case['id']}: {fault}")
    for fault in faults:
        print(fault)
    # What the shared check finds is printed too, whatever was found here.
    printed = io.StringIO()
    status = 0
    with contextlib.redirect_stdout(printed):
        try:
            lc.main_check(SPEC, cases, write_cases.families)
        except SystemExit as e:
            status = e.code or 0
    print(printed.getvalue(), end="")
    print(f"every answer worked out again, from 15.0 to 18.0: {len(faults)} faults")
    sys.exit(1 if faults else status)


if __name__ == "__main__":
    main()
