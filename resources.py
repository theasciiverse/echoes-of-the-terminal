"""Where the program's own files are. terminal.py sets it, so that a file of the
same name in the folder a player happens to be in never takes their place.
None means upstream's order: the current folder first."""

from pathlib import Path

folder: Path | None = None
