"""Which answers count, and where they stand in the text.

A case has one main answer (target_keyword, which the hints are about) and may
have others (accepted_keywords). Capitals, spaces, hyphens, punctuation,
articles and plurals make no difference, and a few words around the answer are
fine if they stand like that in the text: "opened a window" for "window".
"""

import re
import unicodedata

_HANGUL = re.compile("[가-힣]")
_SMALL = {"a", "an", "the", "his", "her", "their", "my", "its"}


def accepted(scenario: dict) -> list[str]:
    return [str(scenario["target_keyword"]), *map(str, scenario.get("accepted_keywords") or [])]


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).casefold().replace("'", "").replace("\u2019", "")
    return re.sub(r"[^\w%]+", " ", text.replace("_", " ")).strip()


def _singular(word: str) -> str:
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 4 and word.endswith(("ches", "shes", "xes", "sses")):
        return word[:-2]
    return word[:-1] if len(word) > 3 and word.endswith("s") and not word.endswith("ss") else word


def _words(text: str) -> list[str]:
    words = _plain(text).split()
    return [_singular(w) for w in words if w not in _SMALL] or words


def matches(answer: str, scenario: dict) -> bool:
    said = _words(answer)
    if not said:
        return False
    whole = "".join(said)
    wanted = [_words(entry) for entry in accepted(scenario)]
    if any(whole == "".join(entry) for entry in wanted):
        return True
    # a short piece of the text with the answer in it
    text = "".join(_words(str(scenario.get("text_log", ""))))
    if len(said) > 6 or whole not in text:
        return False
    for entry in wanted:
        if _HANGUL.search("".join(entry)):
            if len("".join(entry)) > 1 and "".join(entry) in whole:
                return True
        elif any(said[i:i + len(entry)] == entry for i in range(len(said))):
            return True
    return False


def places(text: str, answers: list[str]) -> list[tuple[int, int]]:
    """Where the answers stand in the text, in any spacing or capitals."""
    found = []
    for answer in answers:
        # Korean writes many compounds with a space or without
        parts = re.split(r"[\s\-_]+", answer.strip()) if not _HANGUL.search(answer) else re.sub(r"\s", "", answer)
        words = [re.escape(w) for w in parts if w]
        if words:
            found += [m.span() for m in re.finditer(r"[\s\-_]*".join(words), text, re.IGNORECASE)]
    return found


def clues(scenario: dict) -> list[str]:
    """Words of the explanation, which the masks leave alone: with "three days
    before" hidden, some cases can't be solved by anybody."""
    words = re.findall(r"\w+", str(scenario.get("logical_flaw_explanation", "")))
    return [w for w in words if w[0].isdigit() or len(w) >= (2 if _HANGUL.search(w) else 4)]


def spelled(answer: str) -> str:
    """How many letters it has: "7", or "4 + 5" for two words."""
    return " + ".join(str(len(word)) for word in answer.split())
