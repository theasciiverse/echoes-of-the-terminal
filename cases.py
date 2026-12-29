"""The cases in English: english/cases-*.txt and phases.txt.

    == 84 e GPS | GPS app | satellite navigation
    [Police report ...]
    The suspect says ...
    => Why it can't be true.

The first line has the case's number, the kind of flaw, the answer the hints
are about and the others that count. Kinds: e, something before its time; p,
something that can't happen; c, two things that don't fit together. Phases of
the last boss fights are numbered 17.1, 17.2 and so on.

upstream.json has a fingerprint of the Korean text each one was written from:
tests/test_asciiverse.py names the cases a merge has changed.
"""

import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

import resources
from lang import english

HEAD = re.compile(r"== ([\d.]+) ([epc]) (.+)")


def parse(text: str) -> dict[str, dict]:
    found = {}
    for block in re.split(r"\n(?=== )", text.strip()):
        head, *lines = block.strip().split("\n")
        match = HEAD.fullmatch(head.strip())
        assert match, head
        flaw = [line for line in lines if line.startswith("=> ")]
        assert len(flaw) == 1 and lines[-1] == flaw[0], head
        answer, *others = [entry.strip() for entry in match[3].split("|")]
        assert match[1] not in found, head
        found[match[1]] = {
            "text_log": "\n".join(lines[:-1]).strip(),
            "target_keyword": answer,
            "accepted_keywords": others,
            "logical_flaw_explanation": flaw[0][3:],
            "flaw_kind": match[2],
        }
    return found


def folder() -> Path:
    return (resources.folder or Path(__file__).resolve().parent) / "english"


@lru_cache
def english_cases() -> dict[str, dict]:
    found: dict[str, dict] = {}
    for file in [*sorted(folder().glob("cases-*.txt")), folder() / "phases.txt"]:
        found.update(parse(file.read_text(encoding="utf-8")))
    return found


def in_language(scenario: dict, number: str | None = None) -> dict:
    """The case as it is told in the language of the game."""
    case = english_cases().get(number or str(scenario["node_id"]))
    if case is None:
        return scenario
    return {**scenario, **case} if english() else {**scenario, "flaw_kind": case["flaw_kind"]}


def fingerprint(scenario: dict) -> str:
    korean = [scenario["text_log"], scenario["target_keyword"], scenario.get("logical_flaw_explanation", "")]
    return hashlib.sha256(json.dumps(korean, ensure_ascii=False).encode()).hexdigest()[:12]
