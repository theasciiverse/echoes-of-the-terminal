# Echoes of the Terminal (Asciiverse packaging)

sungjin9288's detective roguelike (Python 3.11+, Rich, MIT), packaged for the Asciiverse
catalog (id and binary `echoes-of-the-terminal`, kind `game`, genre `roguelike`). Not our
code: keep our changes small and separate, and list every one in PATCHES.md.

- `upstream` is github.com/sungjin9288/echoes-of-the-terminal (branch `main`); ours is
  branch `asciiverse`, `origin` github.com/theasciiverse/echoes-of-the-terminal.
- Run: `XDG_STATE_HOME=$(mktemp -d) python3 main.py`, needs `asciiverse/requirements.txt`.
  Test: `python -m pytest -q --ignore=tests/test_web_session.py` (15 seconds).
- The English is ours: `texts_en.py`, keyed by upstream's Korean, and `english/`, by the
  number of the case (format in `cases.py`). No dashes, no Korean, short plain sentences.
- After a merge read every new or changed case for content (David's rule: family friendly;
  what was cut stays cut, see PATCHES.md), wrap new texts in `tr()`, run
  `tests/test_asciiverse.py`: it names what is missing or has changed. When the English
  follows, run `asciiverse/fingerprints.py`.
- Saves and the timeline in them stay Korean where upstream writes Korean; `lang.saved()`
  translates them on the screen.
- `web/` is upstream's browser version: not in our archives, not maintained.
- Build: `asciiverse/build-linux.sh` (docker), `asciiverse/build.sh` elsewhere; both leave
  the archive's contents in `out/`. `asciiverse/measure.py` measures it.
- Play it by script: `python3 asciiverse/play-check.py out/echoes-of-the-terminal` (a
  quarter of a minute). `asciiverse/detective.py` answers from the log's lines.
- Release: tag `v<upstream's version>-av.<n>`, push it, then run `asciiverse-smoke.yml`
  with that tag. Give `gh` our repo with `-R theasciiverse/echoes-of-the-terminal`: on its
  own it may pick upstream's. The number stands in `terminal.py` (`RELEASE`), too.
- Preview: `python3 asciiverse/record-preview.py out/echoes-of-the-terminal`.
- Catalog drafts: `asciiverse/echoes-of-the-terminal.toml` and `.md`, copied to hub.
