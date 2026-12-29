"""Asciiverse's own tests: the English is complete, every case can be solved in
both languages, and what was cut stays cut."""

import ast
import json
import random
import re
import textwrap
from pathlib import Path

import pytest

import cases
import combat_orchestration
import i18n
import progression_system
from answers import accepted, clues, matches, places
from lang import saved, spoken, tr
from mutator_system import apply_glitch_masking
from texts_en import ENGLISH

ROOT = Path(__file__).resolve().parent.parent
KOREAN = re.compile("[\u3130-\u318f\uac00-\ud7a3]")
DASHES = re.compile("[\u2013\u2014]")
CUT = {96, 115, 206, 228, 252, 279, *range(177, 201)}
FIELDS = re.compile(r"\{[^{}]*\}")


def upstream_cases() -> dict[str, dict]:
    found = json.loads((ROOT / "scenarios.json").read_text(encoding="utf-8"))
    for file in sorted(ROOT.glob("packs/*.json")):
        found += json.loads(file.read_text(encoding="utf-8"))["scenarios"]
    assert len({case["node_id"] for case in found}) == len(found)
    everything = {str(case["node_id"]): case for case in found}
    bosses = json.loads((ROOT / "boss_phase_pack.json").read_text(encoding="utf-8"))
    for number, phases in bosses["ascension_20_boss_overrides"].items():
        for index, phase in enumerate(phases, 1):
            everything[f"{number}.{phase.get('phase', index)}"] = phase
    return everything


UPSTREAM = upstream_cases()
ENGLISH_CASES = cases.english_cases()
BOTH = [("ko", number, case) for number, case in UPSTREAM.items()] + \
       [("en", number, case) for number, case in ENGLISH_CASES.items()]


@pytest.fixture(autouse=True)
def language():
    before = i18n.get_language()
    yield
    i18n.set_language(before)


def test_every_case_is_there_in_english():
    assert set(ENGLISH_CASES) == set(UPSTREAM)
    assert len([n for n in UPSTREAM if "." not in n]) == 283


def test_no_case_has_changed_since_it_was_written_in_english():
    """Fails after a merge: read the Korean again, then update english/upstream.json."""
    known = json.loads((ROOT / "english" / "upstream.json").read_text(encoding="utf-8"))
    assert {n: cases.fingerprint(case) for n, case in UPSTREAM.items()} == known


def test_cut_cases_are_gone():
    assert not CUT & {int(n.split(".")[0]) for n in UPSTREAM}


def _korean_texts() -> list[str]:
    """Every Korean text in the code that can get on the screen."""
    found = []
    for file in ("combat_commands combat_orchestration run_loops ui_renderer lobby progression_system diver_class "
                 "data_loader pack_loader route_map theme_system artifact_system mystery_system ending_system "
                 "achievement_data prompts terminal").split():
        tree = ast.parse((ROOT / f"{file}.py").read_text(encoding="utf-8"))
        alone = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
        found += [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant)
                  and isinstance(node.value, str) and KOREAN.search(node.value) and id(node) not in alone]
    for lines in json.loads((ROOT / "argos_taunts.json").read_text(encoding="utf-8")).values():
        found += lines
    return found


def test_every_text_is_there_in_english():
    # not shown: the beginnings of what a save file keeps (lang.saved()), and a typed yes
    assert sorted({t for t in _korean_texts() if t not in ENGLISH} - {"오답: ", "추적도 -", "예", "네", "ㅛ"}) == []


def test_translations_keep_the_fields_and_the_colors():
    for korean, text in ENGLISH.items():
        assert FIELDS.findall(korean) == FIELDS.findall(text), text
        assert text.count("[/") == korean.count("[/") or "[/" in text, text


def test_english_has_no_korean_and_no_dashes():
    locale = json.loads((ROOT / "locale" / "en.json").read_text(encoding="utf-8"))
    texts = [*ENGLISH.values(), *(text for key, text in locale.items() if not key.startswith("web."))]
    for case in ENGLISH_CASES.values():
        texts += [case["text_log"], case["logical_flaw_explanation"], *accepted(case)]
    for text in texts:
        assert not KOREAN.search(text) and not DASHES.search(text), text


def test_saved_details_are_translated():
    i18n.set_language("en")
    assert saved("추적도 -20%") == "Trace -20%"
    assert saved("오답: elephant") == "Wrong: elephant"
    i18n.set_language("ko")
    assert saved("추적도 -20%") == "추적도 -20%" and tr("일반 노드") == "일반 노드"


@pytest.mark.parametrize("lang", ["ko", "en"])
def test_every_answer_counts_however_it_is_typed(lang):
    for language, number, case in BOTH:
        if language != lang:
            continue
        for answer in accepted(case):
            for typed in (answer, answer.upper(), answer.lower(), f" {answer}. ", answer.replace(" ", "-"),
                          answer.replace("-", " "), answer.replace("-", "")):
                assert matches(typed, case), (number, typed)
        for wrong in ("elephant", "코끼리", "", "the", "a", "."):
            assert not matches(wrong, case), (number, wrong)
        assert not matches(case["text_log"], case), number


def test_the_answer_stands_in_the_text():
    for language, number, case in BOTH:
        assert places(case["text_log"], [case["target_keyword"]]), (language, number, case["target_keyword"])


def test_masks_never_hide_an_answer_or_a_clue():
    random.seed(1)
    for language, number, case in BOTH:
        text = case["text_log"]
        for _ in range(3):
            masked = apply_glitch_masking(text, "NIGHTMARE", case["target_keyword"],
                                          protected=[*accepted(case)[1:], *clues(case)])
            for answer in accepted(case):
                assert len(places(masked, [answer])) >= len(places(text, [answer])), (number, answer)
            assert matches(case["target_keyword"], case)
            if number == "111":
                assert masked != text


def test_the_last_boss_never_names_the_answer():
    random.seed(1)
    for _, number, case in BOTH:
        for word in combat_orchestration._build_boss_fake_keywords(
                text_log=case["text_log"], target_keyword=case["target_keyword"], count=4,
                others=accepted(case)[1:]):
            assert not matches(word, case), (number, word)


def test_every_case_fits_on_a_small_screen():
    """At 80x24: a line of title, a blank one, six lines of status, a prompt."""
    for number, case in ENGLISH_CASES.items():
        rows = sum(len(textwrap.wrap(line, 79)) or 1 for line in case["text_log"].split("\n"))
        assert rows <= 17, (number, rows)


def test_perks_survive_saving(tmp_path):
    data = progression_system.load_save(str(tmp_path / "save.json"))
    data["perks"] = dict.fromkeys(progression_system.PERK_PRICES, True)
    progression_system.save_game(data, str(tmp_path / "save.json"))
    assert all(progression_system.load_save(str(tmp_path / "save.json"))["perks"].values())
    assert len(data["perks"]) == 13


def test_the_code_names_no_cut_case_and_no_old_count():
    for file in ROOT.glob("*.py"):
        text = file.read_text(encoding="utf-8")
        assert not re.search(r"\b31[34]\b", text), file
