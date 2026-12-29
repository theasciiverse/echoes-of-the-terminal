"""Echoes of the Terminal in a pseudo-terminal on any system, and a detective that
plays it, for play-check.py, record-preview.py and measure.py. Needs pyte and
ptyprocess (on Windows pywinpty).

Every start has a home and a temporary folder of its own. The detective waits for
the game: before each question it writes a line to its log. The answers come from
the repo's own files, through answers.py and cases.py.
"""
import ctypes
import glob
import json
import os
import re
import sys
import threading
import time

import pyte

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import cases

WINDOWS = sys.platform == "win32"
# what pyte would print or misread: window titles, and private sequences other than ?
STRAY = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|\x1b\[[<>=][0-9;:]*[a-zA-Z]|\x1b\[\?[0-9;]*\$p")
WHOLE = re.compile(r"\x1b\[[0-9;:<>=?$]*[a-zA-Z]|\x1b\][^\x07]*\x07|\x1b[^\[\]]")


class Game:
    def __init__(self, program, home, cols=100, rows=30, args=(), log="debug", env=()):
        self.log = os.path.join(home, "echoes.log")
        open(self.log, "w").close()
        self.temp = os.path.join(home, "temp")
        os.makedirs(self.temp, exist_ok=True)
        self.pause = 0.0  # after every key; the preview is typed by a human being
        self.screen = pyte.Screen(cols, rows)
        self.stream = pyte.Stream(self.screen)
        self.lock = threading.Lock()
        self.asking = threading.Lock()
        self.output = []  # (seconds since the start, text)
        environment = {k: v for k, v in os.environ.items()
                       if not k.startswith(("VTE_", "TERM_PROGRAM", "KITTY_", "WT_", "TMUX", "TEXTUAL"))}
        environment.update(
            HOME=home, USERPROFILE=home, XDG_STATE_HOME=os.path.join(home, "state"),
            APPDATA=os.path.join(home, "roaming"), LOCALAPPDATA=os.path.join(home, "local"),
            TMPDIR=self.temp, TEMP=self.temp, TMP=self.temp, LOG_LEVEL=log,
            TERM="xterm-256color", COLORTERM="truecolor", LANG="C.UTF-8", USER="player", LOGNAME="player")
        environment.update(env)
        command = [*([program] if isinstance(program, str) else program), *args]
        self.answered = 0  # questions
        self.started = time.time()
        if WINDOWS:
            from winpty import PtyProcess
            ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
            self.pty = PtyProcess.spawn(["cmd.exe", "/c", *command, "2>" + self.log], dimensions=(rows, cols), env=environment)
        else:
            from ptyprocess import PtyProcessUnicode
            self.pty = PtyProcessUnicode.spawn(
                ["/bin/sh", "-c", 'log=$1; shift; exec "$@" 2>"$log"', "sh", self.log, *command],
                dimensions=(rows, cols), env=environment)
        threading.Thread(target=self.read, daemon=True).start()
        threading.Thread(target=self.draw, daemon=True).start()

    def read(self):
        while True:
            try:
                text = self.pty.read(65536)
            except Exception:
                return
            for query, answer in (("\x1b[6n", "\x1b[1;1R"), ("\x1b[c", "\x1b[?62;22c")):
                if query in text:
                    self.pty.write(answer)
            self.output.append((time.time() - self.started, text))

    def draw(self):
        done, rest = 0, ""
        while True:
            new = len(self.output)
            if new == done:
                if not self.alive():
                    return
                time.sleep(0.005)
                continue
            text = rest + "".join(text for _, text in self.output[done:new])
            done = new
            cut = text.rfind("\x1b")
            rest = text[cut:] if cut >= 0 and len(text) - cut < 60 and not WHOLE.match(text[cut:]) else ""
            text = text[:len(text) - len(rest)] if rest else text
            with self.lock:
                self.stream.feed(STRAY.sub("", text))

    def alive(self):
        with self.asking:  # two threads ask, and ptyprocess can't take that
            return self.pty.isalive()

    def lines(self):
        with self.lock:
            return list(self.screen.display)

    def shows(self, text):
        return any(text in line for line in self.lines())

    def logged(self, what):
        """The log's lines that start with these words, without them."""
        with open(self.log, encoding="utf-8", errors="replace") as file:
            return re.findall(rf"^\d+ [A-Z]+ {what}\b(.*)$", file.read(), re.M)

    def wait(self, what, ready, seconds=30, say=True):
        end = time.time() + seconds
        while not ready():
            if time.time() > end or not self.alive():
                print("\n".join(self.lines()))
                with open(self.log, encoding="utf-8", errors="replace") as file:
                    print(file.read()[-3000:])
                self.stop()
                sys.exit(f"MISSING: {what}")
            time.sleep(0.01)
        if say:
            print(f"{time.time() - self.started:5.1f} s  {what}", flush=True)

    def resize(self, cols, rows):
        with self.lock:
            self.screen.resize(rows, cols)
            self.screen.reset()
        self.pty.setwinsize(rows, cols)

    def leaves(self, seconds=15):
        end = time.time() + seconds
        while self.alive() and time.time() < end:
            time.sleep(0.05)
        if self.alive():
            self.stop()
            sys.exit("MISSING: it ends")
        print(f"{time.time() - self.started:5.1f} s  ended, code {self.pty.exitstatus}", flush=True)
        return self.pty.exitstatus

    def stop(self):
        if self.alive():
            self.pty.terminate(force=True)

    # questions and answers

    def question(self, seconds=60):
        """The next question the game asks, as (text, choices)."""
        self.wait("a question", lambda: len(self.logged("ask")) > self.answered, seconds, say=False)
        self.answered = len(self.logged("ask"))
        time.sleep(0.05)
        text, choices = re.fullmatch(r" (['\"].*['\"]) (.*)", self.logged("ask")[-1]).groups()
        return text.strip("'\""), choices.split("/")

    def say(self, words):
        if self.pause:
            time.sleep(8 * self.pause)
            for char in words:
                self.pty.write(char)
                time.sleep(self.pause)
            time.sleep(3 * self.pause)
        self.pty.write(words + "\r" if not self.pause else "\r")

    # the detective

    def case(self):
        """What the log says about the case on the screen."""
        return dict(re.findall(r"(\w+)=(\S*)", " case" + self.logged("case")[-1]))

    def solution(self, korean=False):
        see = self.case()
        number = see["case"]
        if korean:
            return KOREAN[number]
        phase = f"{number}.{see['phase']}"
        found = cases.english_cases()
        return found[phase if see["ascension"] == "20" and phase in found else number]["target_keyword"]


def _korean():
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    with open(os.path.join(here, "scenarios.json"), encoding="utf-8") as file:
        found = json.load(file)
    for pack in glob.glob(os.path.join(here, "packs", "*.json")):
        with open(pack, encoding="utf-8") as file:
            found += json.load(file)["scenarios"]
    return {str(case["node_id"]): case["target_keyword"] for case in found}


KOREAN = _korean()


def play(game, stop, look=lambda game, question: None, wrong=0, way=None, korean=False, choose=None):
    """Answers every question until stop(game, question, choices) is true or a run ends.

    wrong: how many wrong answers to give in the first case; way: "A" or "B";
    choose: {start of a question: answer} for the lobby."""
    solved = 0
    while True:
        text, choices = game.question()
        if stop(game, text, choices):
            return solved
        look(game, text)
        chosen = [answer for start, answer in (choose or {}).items() if text.startswith(start)][:1]
        if chosen:
            game.say(chosen[0]() if callable(chosen[0]) else chosen[0])
        elif text.startswith("root@argos"):
            if wrong:
                wrong -= 1
                game.say("analyze elephant")
            else:
                solved += 1
                game.say("analyze " + game.solution(korean))
        elif [c.upper() for c in choices[:2]] == ["A", "B"]:
            game.say(way or "A")
        else:
            game.say("")  # Enter, or the default
