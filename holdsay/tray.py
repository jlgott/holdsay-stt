"""The icon by the clock: draw it, show it, post QuitAsked. No logic here."""

import queue
import time
from functools import partial

import pystray
from PIL import Image, ImageDraw

from holdsay.core import Action, Mode, QuitAsked

NOTICE_LENGTH = 255  # Windows takes no longer notification text
READY_SECONDS = 2.0


def draw_icon(mode: Mode) -> Image.Image:
    """A microphone: grey idle, red recording, amber transcribing."""
    match mode:
        case "idle":
            colour = (160, 160, 160)
        case "recording":
            colour = (230, 40, 40)
        case "transcribing":
            colour = (255, 176, 0)
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((20, 0, 43, 40), radius=12, fill=colour)  # head
    draw.arc((9, 8, 54, 50), start=0, end=180, fill=colour, width=7)  # holder
    draw.rectangle((28, 46, 35, 57), fill=colour)  # stem
    draw.rectangle((16, 56, 47, 63), fill=colour)  # base
    return image


def post_quit(actions: queue.Queue[Action], icon: object, item: object) -> None:
    actions.put(QuitAsked())


def open_tray(actions: queue.Queue[Action], hint: str) -> pystray.Icon:
    """Show the icon. It runs on its own thread until close_tray."""
    menu = pystray.Menu(
        pystray.MenuItem(hint, None, enabled=False),
        pystray.MenuItem("Quit", partial(post_quit, actions)),
    )
    icon = pystray.Icon("holdsay", draw_icon("idle"), hint, menu)
    icon.run_detached()
    return icon


def show_mode(icon: pystray.Icon, mode: Mode) -> None:
    icon.icon = draw_icon(mode)


def notify(icon: pystray.Icon, message: str) -> None:
    icon.notify(message[:NOTICE_LENGTH], "holdsay")


def close_tray(icon: pystray.Icon) -> None:
    """Wait until it shows: a stop before that is lost and the process hangs."""
    deadline = time.monotonic() + READY_SECONDS
    while not icon.visible and time.monotonic() < deadline:
        time.sleep(0.01)
    icon.stop()
