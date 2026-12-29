"""The program for players: options, the folder for saves, the session log and a
clean end. The game itself starts in lobby.py."""

import argparse
import os
import shutil
import sys
from pathlib import Path

import data_loader  # noqa: F401  (loaded before the folders are set)
import i18n
import progression_system
import resources
import ui_renderer
from constants import VERSION
from prompts import LeaveGame
from session_log import log, start_log

NAME = "echoes-of-the-terminal"
RELEASE = f"{VERSION}-av.1"


def state_folder() -> Path:
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local"
    else:
        base = os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state"
    return Path(base) / NAME


def bring_upstream_saves(folder: Path) -> None:
    """Upstream's Windows game keeps its saves in %APPDATA%: copy them once."""
    old = Path(os.environ.get("APPDATA") or "-") / progression_system.APP_DATA_DIRNAME
    if sys.platform != "win32" or folder.exists() or not old.is_dir():
        return
    folder.mkdir(parents=True)
    for file in old.glob("save_*.json"):
        shutil.copy2(file, folder)


def options(arguments: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog=NAME, description="A terminal detective game: find the lie in the file before ARGOS finds you.")
    parser.add_argument("--lang", choices=("en", "ko"), help="language: en, or ko for the Korean original")
    parser.add_argument("--no-typing", action="store_true",
                        help="show texts at once; the clock gives you the time they would have taken to type")
    parser.add_argument("--version", action="version", version=f"Echoes of the Terminal {RELEASE}")
    return parser.parse_args(arguments)


def main(arguments: list[str] | None = None) -> int:
    chosen = options(sys.argv[1:] if arguments is None else arguments)
    for stream in (sys.stdout, sys.stdin):
        if hasattr(stream, "reconfigure") and (stream.encoding or "").lower().replace("-", "") != "utf8":
            stream.reconfigure(encoding="utf-8")
    resources.folder = Path(__file__).resolve().parent
    folder = state_folder()
    try:
        bring_upstream_saves(folder)
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        print(f"{NAME}: can't make the folder for saves: {error}", file=sys.stderr)
    progression_system.SAVE_FOLDER = folder
    ui_renderer.set_typing(not chosen.no_typing)
    i18n.set_language(chosen.lang or progression_system.last_language())
    start_log(RELEASE, i18n.get_language())

    import lobby
    from run_loops import run_daily_challenge, run_game_session
    lobby.fixed_language = chosen.lang
    try:
        lobby.run_lobby_loop(run_game_session, run_daily_challenge)
    except LeaveGame:
        ui_renderer.console.print(f"[bold white]{i18n.t('lobby.exit_msg')}[/bold white]")
    except KeyboardInterrupt:
        print()
    log.info("end")
    return 0
