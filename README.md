# Echoes of the Terminal

*"I took a cold beer out of the refrigerator, sat down on the porch and put my feet up."*
Tucson, July 1882. One of these words can't be true. Find it before ARGOS finds you.

This is the Asciiverse edition of a detective game by sungjin9288, from
https://github.com/sungjin9288/echoes-of-the-terminal ; **the English is ours, not the
author's**, and `PATCHES.md` lists what else this edition changes. The Korean original is
still in it: start it with `--lang ko`. The author's own README is
[README.ko.md](README.ko.md).

## Play

    av install echoes-of-the-terminal
    av play echoes-of-the-terminal

It runs on Linux, macOS and Windows and needs a UTF-8 terminal of **80x24 or larger**.
The game is written in Python, but you need none: an archive from this repository's
releases has everything in it. Keep its files together and start `echoes-of-the-terminal`.

## How it works

You break into a network, node by node. Every node is guarded by a file: a police report,
a diary, a ship's log. In each of the 283 cases one thing can't be true: something that
hadn't been invented yet, something that can't happen, or two things that don't fit
together. Name the word that gives it away:

| Command | |
|---|---|
| `analyze refrigerator` | your answer |
| `cat log` | show the file again |
| `ls` | theme and difficulty of the node |
| `skill` | the skill of your class, once per run |
| `clear` | tidy up the screen |
| `quit` | leave the run, back to the lobby |
| `help` | all of this |

Capitals and plurals don't matter, and other words for the same thing often count. A wrong
answer raises your trace, and so does running out of time. At 100% the run is over. Seven
nodes and a boss make a run; between them you choose your way, find artifacts, rest or shop.
Fragments from your runs buy perks that stay.

There are three classes, 13 perks, 28 artifacts, 118 achievements, 13 endings, a daily
challenge, and 20 harder levels called Ascension.

## Options

- `--lang en` or `--lang ko`: the language (also `[9]` in the lobby)
- `--no-typing`: show texts at once; the clock still gives you the time they would have
  taken to type

If something goes wrong, `LOG_LEVEL=debug echoes-of-the-terminal 2>echoes.log` keeps a log.

## Saves

Three slots, in `~/.local/state/echoes-of-the-terminal` (or `$XDG_STATE_HOME`), on Windows
in `%LOCALAPPDATA%\echoes-of-the-terminal`.

## Network

The game opens no connections. The author's version for the browser (`web/`) is in this
repository but not in the packaged game, and we don't maintain it.

## Run or build from source

With Python 3.11 or newer:

    pip install -r asciiverse/requirements.txt
    python main.py

    sh asciiverse/build-linux.sh   # Linux, needs docker
    sh asciiverse/build.sh         # macOS, Windows (Git Bash)

## License

MIT, see `LICENSE`. The game is by sungjin9288, the English and the changes by Asciiverse.
