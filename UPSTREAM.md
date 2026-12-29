# For upstream

What could go back to
[sungjin9288/echoes-of-the-terminal](https://github.com/sungjin9288/echoes-of-the-terminal).
Nothing has been sent; David decides. File names are upstream's.

1. The English (`texts_en.py`, `english/`), if wanted.
2. Ctrl+C and Ctrl+D end in a traceback, and there is no way to leave a run.
3. `cat log` takes the glitches out of the text (`combat_commands.py`).
4. Perks 6 to 13 are lost on every save: `DEFAULT_SAVE_DATA` names only five
   (`progression_system.py`).
5. Keyword Echo can't be bought: its key in the shop is `0`, which goes back.
6. Without any effect: Node Scanner, Fragment Amplifier, Keyword Echo, Signal Buffer,
   Fragment Scanner, Entropy Sink. Neural Override works only in mystery nodes, Echo
   Amplifier only together with Memory Echo, Ghost Signal is lost if a shield is up, and
   Pulse Barrier's extra time lasts for the whole run.
7. Fragments from mystery nodes are never saved, and the daily challenge saves to another
   file than the current slot.
8. A run with an ending is counted twice, and the records never show an ending.
9. ANALYST's hint after a wrong answer is drawn at random.
10. ELITE nodes promise a reward of x1.5 that doesn't exist.
11. Glitches and the boss's false hints can hit the answer itself.
12. The choice of ways refuses small letters.
13. Some cases have wrong facts or an answer that isn't the flaw; `git log -p
    scenarios.json packs` on our branch shows each one.
14. `pyproject.toml` names a build backend that doesn't exist.
