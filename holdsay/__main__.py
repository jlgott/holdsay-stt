"""Start holdsay: hidden by default, --console to run in this terminal.

holdsay.main is imported late, so that a broken install still shows the error
box, and so that the plain start returns fast.
"""

import sys

from holdsay.background import (
    is_running,
    show_error,
    start_hidden,
    take_mutex,
)

ALREADY = "holdsay is already running."


def start() -> None:
    if is_running():
        print(ALREADY)
        return
    start_hidden()
    print("holdsay is running. Look for the icon by the clock.")


def run_console() -> None:
    if not take_mutex():
        print(ALREADY)
        return
    try:
        from holdsay.main import run

        run(show_icon=False)
    except KeyboardInterrupt:
        pass


def run_hidden() -> None:
    """The process that start() launches."""
    if not take_mutex():
        return
    try:
        from holdsay.main import run

        run(show_icon=True)
    except Exception as error:  # noqa: BLE001 - without this it dies unseen
        show_error(f"holdsay failed.\n\n{type(error).__name__}: {error}"[:600])


def main() -> None:
    match sys.argv[1:]:
        case []:
            start()
        case ["--console"]:
            run_console()
        case ["--hidden"]:
            run_hidden()
        case _:
            print("usage: holdsay [--console]")
            sys.exit(2)


if __name__ == "__main__":
    main()
