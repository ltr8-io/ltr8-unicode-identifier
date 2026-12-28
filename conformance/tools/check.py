"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the format below, the README's tables against the files, and that the
suite is as ``write_cases.py`` writes it. It also works out every answer again from the standards
and ``ucd/``, as ``judge.py`` does, and holds each case to one answer from Unicode 15.0 to 18.0.
Exits 1 on any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and does not compare it with the
writer: it is how a copy with planted faults is checked. It works every answer of it out again, as
it does the hub's.
"""

from __future__ import annotations

import argparse
import contextlib
import io
import re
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
    if "input" not in case:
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
            value_lengths=frozenset({"min_length", "max_length"}),
            value=a_text,
            options_refused=True,
        )
    },
    marks,
)


def answer_fault(case: dict) -> str | None:
    """What is wrong with a case's answer, worked out from the standards and ``ucd/``."""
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
    worked_out = stated_as(answer, options, text)
    return None if stated == worked_out else f"the answer is {worked_out}, not {stated}"


def stated_as(answer: judge.Answer, options: judge.Options, text: str) -> dict:
    """How a case states an answer, apart from the writer's own: a length's count is the code
    points of the value that the second reading's form makes, counted as UTF-32 units, and not the
    length the answer was found by."""
    if answer.constraint:
        value = judge.form_again(options.normalization, text)
        count = len(value.encode("utf-32-le")) // 4
        return {"refused": {"constraint": answer.constraint, "count": count}}
    if answer.reason is None:
        return {"accepted": answer.value}
    return {"refused": {"reason": answer.reason, "index": answer.index}}


def written_faults(cases: list[dict]) -> list[str]:
    """The write of the identifier read, held both ways from the files alone: each accepted case
    whose identifier is not its text has a case of that identifier under the same options, which
    reads it as itself, or refuses it as ``MARKS_IN_A_ROW`` where its run is past 30; and each case
    of ``identifiers-written`` and of ``choice-marks-in-a-row.identifier-read`` is one of them."""
    cases = [c for c in cases if isinstance(c, dict)]
    by_question = {(repr(c.get("options")), repr(c.get("input"))): c for c in cases if "input" in c}
    wanted: set[str] = set()
    faults = []
    for c in cases:
        if "accepted" not in c or "input" not in c or c["accepted"] == c["input"]:
            continue
        try:
            fault = identifier_fault(c, by_question, wanted)
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            # A case the shared check finds a fault in may hold no text to read again.
            fault = f"its identifier cannot be read again: {type(e).__name__} {e}"
        if fault:
            faults.append(f"case {c.get('id')}: {fault}")
    for c in cases:
        derived = str(c.get("id")).startswith(
            ("identifiers-written.", "choice-marks-in-a-row.identifier-read.")
        )
        if derived and c.get("id") not in wanted:
            faults.append(f"case {c.get('id')}: it reads the identifier of no accepted case")
    return faults


def identifier_fault(c: dict, by_question: dict, wanted: set[str]) -> str | None:
    """What is wrong with the case of the identifier that the accepted case ``c`` reads, or
    None."""
    again = by_question.get((repr(c.get("options")), repr(lc.text(c["accepted"]))))
    if again is None:
        return "no case reads its identifier under its options"
    wanted.add(again.get("id"))
    run = judge.run_by_expression(c["accepted"])
    expected = (
        {"accepted": c["accepted"]}
        if run is None
        else {"refused": {"reason": judge.MARKS_IN_A_ROW, "index": run}}
    )
    stated = {k: again[k] for k in ("refused", "accepted") if k in again}
    if stated != expected:
        return f"the case of its identifier, {again.get('id')}, is {stated}, not {expected}"
    return None


def allowed_faults(readme: str, cases: list[dict]) -> list[str]:
    """The README's Allowed differences, held to the cases: the ones it names are exactly those
    refused for the options by a greatest length of 0 alone, and the parser of the default that a
    port which takes 0 as not set makes of the rest reads 256 of `a` and refuses 257 for
    ``max_length`` with a count of 257, as the section says."""
    at = readme.find("\n## Allowed differences\n")
    if at < 0:
        return ["README.md: no section Allowed differences"]
    section = readme[at + 1 :].split("\n## ", 1)[0]
    named = set(re.findall(r"`(options\.lengths\.[0-9]+)`", section))
    alone = set()
    for c in cases:
        if not isinstance(c, dict) or c.get("refused") != {"options": True}:
            continue
        given = c.get("options", {})
        if given.get("max_length") != 0:
            continue
        try:
            rest = options_of({"options": {k: v for k, v in given.items() if k != "max_length"}})
        except (TypeError, ValueError):
            continue
        if judge.no_lengths(rest) or judge.incoherent(rest):
            continue
        alone.add(c.get("id"))
        most = judge.DEFAULT_LENGTH
        read = judge.judge(rest, "a" * most)
        over = judge.judge(rest, "a" * (most + 1))
        if read != judge.Answer(value="a" * most) or over.constraint != "max_length":
            return [f"README.md: the default parser of {c.get('id')} is not the section's"]
        if over.count != most + 1:
            return [f"README.md: the default parser of {c.get('id')} counts {over.count}"]
    faults = []
    for i in sorted(named - alone):
        faults.append(f"README.md: Allowed differences names {i}, not refused for 0 alone")
    for i in sorted(alone - named):
        faults.append(f"README.md: Allowed differences leaves out {i}, refused for 0 alone")
    return faults


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults: list[str] = []
    every: list[dict] = []
    for path in lc.family_files(cases):
        data = lc.read_file(path, faults) or {"cases": []}
        every += data["cases"]
        for case in data["cases"]:
            try:
                fault = answer_fault(case)
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                # A case the shared check finds a fault in may have no answer to work out.
                fault = f"no answer can be worked out: {type(e).__name__} {e}"
            if fault:
                named = case.get("id") if isinstance(case, dict) else None
                faults.append(f"{path.name}: case {named}: {fault}")
    faults += written_faults(every)
    readme = cases / "README.md"
    faults += allowed_faults(readme.read_text() if readme.exists() else "", every)
    for fault in faults:
        print(fault)
    # What the shared check finds is printed too, whatever was found here.
    printed = io.StringIO()
    status = 0
    with contextlib.redirect_stdout(printed):
        try:
            lc.main_check(SPEC, cases, None if args.cases else write_cases.families)
        except SystemExit as e:
            status = e.code or 0
    print(printed.getvalue(), end="")
    print(f"every answer worked out again, from 15.0 to 18.0: {len(faults)} faults")
    sys.exit(1 if faults else status)


if __name__ == "__main__":
    main()
