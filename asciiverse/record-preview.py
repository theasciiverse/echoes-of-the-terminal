#!/usr/bin/env python3
"""Records the catalog preview, asciiverse/echoes-of-the-terminal.cast
(hub/RECORDING.md): a new run at 100x30, two cases and the way between them,
played by asciiverse/detective.py at a human pace.

    python3 asciiverse/record-preview.py out/echoes-of-the-terminal [out.cast]

Plays until a take is right. Needs pyte and ptyprocess.
"""
import json
import os
import sys
import tempfile
import time

from detective import Game

program = os.path.abspath(sys.argv[1])
if program.endswith(".py"):
    program = [sys.executable, program]
here = os.path.dirname(os.path.abspath(__file__))
target = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "echoes-of-the-terminal.cast")
FIRST = {"145", "155", "156", "157", "159", "161", "162", "163", "166", "169", "174", "254", "256", "265", "270", "271", "272"}
SECOND = FIRST | {"1", "3", "9", "21", "34", "53", "59", "61", "99", "132", "153", "154", "201", "211", "217", "223", "234", "238",
                  "240", "250", "257", "269", "273", "277", "278", "1025", "1026", "1028", "1031", "1032"}


def ready(home):
    """A player who knows the tutorial."""
    game = Game(program, home, args=["--no-typing"])
    while game.question()[0] != "Your choice":
        game.say("")
    game.say("quit")
    game.leaves()


def show(game):
    def until(start):
        text, _ = game.question()
        assert text.startswith(start), text

    until("Which slot?")
    game.start = time.time() - game.started
    game.say("1")
    until("Your choice")
    game.pause = 0.09
    time.sleep(1)
    game.say("1")
    until("Which class?")
    time.sleep(1.5)
    game.say("1")
    game.question()
    game.pause = 0
    game.say("")
    until("Which ascension")
    game.say("")
    game.question()
    game.say("")
    until("root@")
    if game.case()["case"] not in FIRST:
        return False
    game.pause = 0.09
    time.sleep(3)
    game.say("analyze " + game.solution())
    until("Press Enter")
    time.sleep(3.5)
    game.say("")
    text, _ = game.question()
    lines = "\n".join(game.lines())
    if "NORMAL" not in lines and "ELITE" not in lines:
        return False
    row = next(line for line in game.lines() if "◈" in line)
    time.sleep(1)
    game.say("A" if any(kind in row.split("│ │")[0] for kind in ("NORMAL", "ELITE")) else "B")
    until("root@")
    if game.case()["case"] not in SECOND:
        return False
    time.sleep(3)
    game.say("analyze " + game.solution())
    until("Press Enter")
    time.sleep(3.5)
    return True


home = tempfile.mkdtemp()
ready(home)
for take in range(1, 400):
    game = Game(program, home)
    good = show(game)
    end = time.time() - game.started
    cases = [line.split()[0] for line in game.logged("case")]
    game.stop()
    if good:
        print(f"take {take}: {end - game.start:.0f} s, cases {cases}", flush=True)
        if 25 < end - game.start < 58:
            break
else:
    sys.exit("none of the takes was right")

header = {"version": 3, "term": {"cols": 100, "rows": 30, "type": "xterm-256color"},
          "timestamp": int(time.time()), "idle_time_limit": 2.0,
          "command": "echoes-of-the-terminal", "title": "Echoes of the Terminal",
          "env": {"TERM": "xterm-256color", "COLORTERM": "truecolor", "LANG": "C.UTF-8"}}
with open(target, "w", encoding="utf-8") as file:
    file.write(json.dumps(header) + "\n")
    before = game.start
    for at, text in list(game.output):
        if game.start < at <= end:
            file.write(json.dumps([round(at - before, 3), "o", text], ensure_ascii=False) + "\n")
            before = at
print(f"{target}: {end - game.start:.0f} s, {os.path.getsize(target) / 1e6:.2f} MB")
