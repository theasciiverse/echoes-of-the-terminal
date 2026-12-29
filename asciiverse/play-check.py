"""Plays Echoes of the Terminal on any system: the tutorial, a run up to the last
node, a look at every screen of the lobby, a run left with quit, a lost one and
Ascension 20 with its bosses in phases, all in English, then one in the Korean
original in the smallest window. Fails when something is not what it should be.
For the smoke workflow, and for a look before a release:

    python play-check.py PATH/TO/echoes-of-the-terminal
    (pip install pyte ptyprocess; on Windows pyte pywinpty)
"""
import glob
import itertools
import json
import os
import re
import sys
import tempfile
import time

from detective import Game, play

sys.stdout.reconfigure(line_buffering=True, encoding="utf-8")
program = os.path.abspath(sys.argv[1])
if program.endswith(".py"):
    program = [sys.executable, program]
KOREAN = re.compile("[\u3130-\u318f\uac00-\ud7a3]")
LOBBY = "Your choice"


def look(game, question):
    text = "\n".join(game.lines())
    assert question == "Which language?" or "LANGUAGE" in text or not KOREAN.search(text), text
    assert "\u2014" not in text and "Traceback" not in text, text


def lobby(game, text, choices):
    return text == LOBBY


def picture(game):
    time.sleep(0.3)
    print("\n".join(line.rstrip() for line in game.lines()).rstrip())


def saves(home):
    return [json.load(open(file, encoding="utf-8"))
            for file in glob.glob(os.path.join(home, "**", "save_slot_*.json"), recursive=True)]


def run(game, **how):
    """From the lobby into a run and back."""
    game.say("1")
    ways = itertools.cycle("AB")
    return play(game, lobby, look, choose={"Which way?": lambda: next(ways), **how.pop("choose", {})}, **how)


print("--- a new player at 100x30")
home = tempfile.mkdtemp(prefix="echoes-check-")
game = Game(program, home, args=["--no-typing"])
play(game, lobby, look)
picture(game)
solved = run(game, wrong=1)
data = saves(home)[0]
won = data["campaign"]["victories"]
game.wait(f"a run is over: {solved} cases solved, won {won}", lambda: True)
assert solved >= 1 and won == 1, data["campaign"]
assert data["data_fragments"] > 0 and data["stats"]["total_runs"] == 1, data
for key in "2 5 6 7 8 9 a b".split():
    game.say(key)
    play(game, lobby, look)
print("         every screen of the lobby seen")
game.say("1")
play(game, lambda g, text, choices: text.startswith("root@"), look)
for command, answer in (("help", "leave the run"), ("ls", ""), ("skill", "starts with"), ("dance", "no such command"),
                        ("cat log", ""), ("analyze", "Type it like this")):
    game.say(command)
    game.question()
    assert game.shows(answer), (command, game.lines())
picture(game)
game.say("quit")
text, _ = game.question()
assert text.startswith("Leave this run"), text
game.say("y")
play(game, lobby, look)
print("         a run left with quit")
run(game, wrong=99)
data = saves(home)[0]
assert data["campaign"]["victories"] == 1 and data["campaign"]["runs"] == 2, data["campaign"]
print("         a run lost")
game.say("4")
solved = play(game, lobby, look)
print(f"         the daily challenge: {solved} cases solved")
game.say("3")
assert game.leaves() == 0
assert game.logged("start") and game.logged("end") == [""], "the log has no start or end"

print("--- Ascension 20 with every perk")
data = saves(home)[0]
data["campaign"]["ascension_unlocked"] = 20
data["perks"] = dict.fromkeys(data["perks"], True)
for file in glob.glob(os.path.join(home, "**", "save_slot_1.json"), recursive=True):
    with open(file, "w", encoding="utf-8") as out:
        json.dump(data, out)
game = Game(program, home, args=["--no-typing"])
play(game, lobby, look)
game.say("1")
phases = set()


def boss(g, text, choices):
    if text.startswith("root@"):
        see = g.case()
        assert see["ascension"] == "20", see
        if see["type"] == "BOSS":
            phases.add(see["phase"])
    return text == LOBBY


solved = play(game, boss, look, choose={"Which ascension level?": "20", "Which class?": "2"})
print(f"         {solved} cases solved, the boss in phases {sorted(phases)}")
assert phases == {"1", "2", "3"}, phases
assert saves(home)[0]["campaign"]["class_victories"]["GHOST"] == 1
game.say("quit")
assert game.leaves() == 0

print("--- the Korean original at 80x24")
game = Game(program, tempfile.mkdtemp(prefix="echoes-check-"), 80, 24, args=["--no-typing", "--lang", "ko"])
asked = []
play(game, lambda g, text, choices: "9" in choices and "a" in choices, korean=True)
picture(game)
game.say("1")
solved = play(game, lambda g, text, choices: "9" in choices and "a" in choices, korean=True)
print(f"         {solved} cases solved")
assert solved >= 1
game.say("3")
assert game.leaves() == 0
print("ok")
