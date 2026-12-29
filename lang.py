"""The game's texts in English, beside upstream's Korean.

The Korean stays in the code where upstream has it, and is the key here:
tr("일반 노드") is "Normal node" in English and "일반 노드" in Korean. The texts are
in texts_en.py, the cases in english/. The game starts in English; --lang ko
plays it as its author wrote it. What upstream had in English already is in
locale/en.json and goes through i18n.t().

The English is Asciiverse's, not the author's. After a merge wrap new texts in
tr() and run tests/test_asciiverse.py: it names what is missing.
"""

import re
from dataclasses import fields, replace

from i18n import get_language
from texts_en import ENGLISH


def english() -> bool:
    return get_language() == "en"


def tr(text: str) -> str:
    return ENGLISH.get(text, text) if english() else text


def spoken(thing):
    """A copy of a dataclass (class, artifact, event, ending) with its texts translated."""
    new = {}
    for field in fields(thing):
        value = getattr(thing, field.name)
        if type(value) is str:
            new[field.name] = tr(value)
        elif isinstance(value, list):
            new[field.name] = [tr(entry) for entry in value]
    return replace(thing, **new)


# What a run's timeline keeps in the save file stays Korean there, as upstream
# writes it, and is translated when it is shown.
_SAVED = [
    (re.compile(r"오답: (.*)", re.S), "Wrong: {}"),
    (re.compile(r"추적도 -(\d+)%"), "Trace -{}%"),
    (re.compile(r"(.*) \(좋은 결과\)"), "{} (went well)"),
    (re.compile(r"(.*) \(나쁜 결과\)"), "{} (went badly)"),
]


def saved(detail: str) -> str:
    if not english():
        return detail
    for pattern, wording in _SAVED:
        if match := pattern.fullmatch(detail):
            return wording.format(tr(match[1]))
    return tr(detail)
