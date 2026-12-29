"""Every question the game asks goes through here, so that Ctrl+C, Ctrl+D and
"quit" are the same everywhere: in a run the game asks first and goes back to the
lobby, in the lobby it ends. Nowhere does a player see a traceback."""

from contextlib import contextmanager

import rich.prompt
from rich.text import Text

from lang import tr
from session_log import log

QUIT = {"quit", "exit", "q"}


class LeaveRun(Exception):
    """The player leaves the run."""


class LeaveGame(Exception):
    """The player leaves the game."""


class _Quit(Exception):
    pass


_run: str | None = None


@contextmanager
def in_run(kind: str):
    """kind: "run", "daily", or "screen" for one that can be left without a question."""
    global _run
    _run = kind
    try:
        yield
    finally:
        _run = None


def begin(kind: str) -> None:
    """From here on leaving costs something."""
    global _run
    if _run:
        _run = kind


def screen(show, *arguments, **options):
    """Shows a screen of the lobby; None if the player leaves it."""
    try:
        with in_run("screen"):
            return show(*arguments, **options)
    except LeaveRun:
        return None


def _asks(question, choices=None) -> None:
    log.debug("ask %r %s", Text.from_markup(str(question)).plain.strip(), "/".join(choices or []))


def _leave() -> bool:
    if _run == "screen":
        return True
    question = ("오늘의 챌린지를 포기할까요? 오늘은 다시 도전할 수 없습니다. (y/N)" if _run == "daily"
                else "이번 런을 포기하고 로비로 돌아갈까요? (y/N)")
    _asks(tr(question))
    try:
        answer = rich.prompt.Prompt.ask(f"[bold yellow]{tr(question)}[/bold yellow]", default="n", show_default=False)
    except (KeyboardInterrupt, EOFError):
        return True
    return answer.strip().lower() in {"y", "yes", "네", "예", "ㅛ"}


class Prompt(rich.prompt.Prompt):
    illegal_choice_message = "[prompt.invalid.choice]Please type one of the choices."

    def process_response(self, value: str) -> str:
        if value.strip().lower() in QUIT:
            raise _Quit
        return super().process_response(value)

    @classmethod
    def ask(cls, prompt="", **options):
        options.setdefault("case_sensitive", False)
        while True:
            _asks(prompt, options.get("choices"))
            try:
                answer = super().ask(prompt, **options)
                log.debug("input %r", answer)
                return answer
            except (KeyboardInterrupt, EOFError, _Quit) as reason:
                if not isinstance(reason, _Quit):
                    print()
                if _run is None:
                    raise LeaveGame from None
                if _leave():
                    log.info("leave %s", _run)
                    raise LeaveRun from None


def next_page(message: str) -> bool:
    """False if the player has seen enough."""
    _asks(message)
    try:
        return rich.prompt.Prompt.ask(message, default="", show_default=False).strip().lower() not in QUIT
    except (KeyboardInterrupt, EOFError):
        print()
        return False
