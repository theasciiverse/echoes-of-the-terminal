# Changes from upstream

This is the Asciiverse packaging of
[Echoes of the Terminal](https://github.com/sungjin9288/echoes-of-the-terminal) by
sungjin9288, a detective roguelike in Python with Rich (MIT, `LICENSE`). Upstream is the
`upstream` remote; this build is `main` at 2803588 (May 16, 2026), version 2.1.5. The
`asciiverse` branch carries the changes below.

## English

**The English is ours, not the author's**, and no Korean speaker has read it yet.
Upstream has English menus, but all cases and most other texts in Korean only.

- `english/` (new) tells every case in English, `texts_en.py` (new) has the other texts by
  their Korean, which stays where upstream has it. `locale/en.json`, upstream's English
  menus, is reworded. English is the default, `--lang ko` or `[9]` plays the original.
- The cases are told anew rather than word by word. Each has the same flaw, but some have
  other witnesses and jokes, and Korean apps and websites became ones known everywhere.
- English texts appear twice as fast, and lines break between words.

## Cases

283 of upstream's 313 are left, in both languages.

- Cut, because the subjects are too dark for a family catalog: 96, 115, 177 to 200, 206,
  228, 252 and 279.
- About 70 others are milder: victims are robbed rather than killed, drugs and weapons
  became other smuggled goods, details of deaths are gone.
- Wrong facts are corrected, and so are answers that weren't the flaw.
- Common spellings, plurals and other words for the same thing count as well
  (`answers.py`, new; `accepted_keywords` in the cases).

## The game

- The explanation is shown after a solved case. Upstream has one for every case but
  shows it nowhere.
- `quit`, Ctrl+C and Ctrl+D leave a run after a question, and the game from the lobby
  (`prompts.py`, new). A run that is left pays like a lost one and isn't counted; a daily
  challenge that is left counts as played.
- `cat log` keeps the glitches. They never hide an answer, or a word of the explanation.
- These items now do what they say: Node Scanner, Fragment Amplifier, Keyword Echo (which
  couldn't be bought either), Signal Buffer, Fragment Scanner, Entropy Sink, Neural
  Override, Echo Amplifier (only offered together with Memory Echo), Ghost Signal, Pulse
  Barrier.
- All 13 perks are kept in the save, not only five. Fragments from mystery nodes, and the
  daily challenge, go into the current slot. A run with an ending counts once, and the
  records name the ending.
- ANALYST's hint after a wrong answer names the real kind of flaw.
- ELITE nodes promise an artifact, which they give, not a reward of x1.5, which they don't.
- Small letters are fine in every choice.
- It fits into 80x24: below 102 columns or 45 rows the title is one line and the lobby is
  compact, and long screens come in pages.

## Files and options

- `terminal.py` (new): `--lang`, `--no-typing`, `--version`. Saves go to
  `~/.local/state/echoes-of-the-terminal` (`$XDG_STATE_HOME`), on Windows to
  `%LOCALAPPDATA%\echoes-of-the-terminal`; upstream's Windows saves are copied there once.
- A save is written in one go, and a broken one is kept as `.broken`.
- `session_log.py` (new): `LOG_LEVEL=info echoes-of-the-terminal 2>echoes.log` has the
  cases and answers, `debug` adds every question and input.
- `cases.py`, `lang.py`, `resources.py` (new): the cases in the language of the game, the
  translation, and where the packaged program finds its files.

The game makes no sound, opens no connections and looks for no updates.

## Packaging

- `asciiverse/build.sh`, `asciiverse/build-linux.sh`, `asciiverse/requirements.txt` (new):
  compile the game with Nuitka into a folder that needs no Python. `asciiverse/measure.py`
  (new) measures its size and start.
- Upstream's version for the browser (`web/`) is left as it is and not in the archives.
- `.github/workflows/asciiverse-release.yml` (new): av archives for Linux, macOS and
  Windows, on x86-64 and ARM64, plus SHA256SUMS, on a `*-av.*` tag. Upstream's workflows
  and editor settings are removed.
- `.github/workflows/asciiverse-smoke.yml`, `asciiverse/smoke-local.py`,
  `asciiverse/play-check.py`, `asciiverse/detective.py` (new): hub's smoke test against
  this repo's own release, then several runs by script.
- `asciiverse/record-preview.py` (new): the catalog preview.
- `tests/test_asciiverse.py` (new): the English is complete, every case can be solved in
  both languages, what was cut stays cut. Six of upstream's tests follow our changes, and
  `tests/conftest.py` (new) keeps all of them away from a player's saves.
- `asciiverse/echoes-of-the-terminal.toml`, `.md`, `.cast` (new): the catalog manifest,
  store page and preview.
- `README.md` and `CLAUDE.md` are ours, upstream's README is `README.ko.md`; `PATCHES.md`
  and `UPSTREAM.md` are new.
