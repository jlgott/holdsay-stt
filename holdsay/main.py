"""Wiring and the loop only."""

import queue
from pathlib import Path

from pynput import keyboard

from holdsay.core import Action, Exit, Started, State, update
from holdsay.edges import Edges, Mic, run_effect, start_hotkey_listener
from holdsay.log import LOG_DIR, append_action
from holdsay.settings import hotkey_label, load_settings
from holdsay.stt import load_model
from holdsay.tray import close_tray, open_tray

ROOT = Path(__file__).resolve().parent.parent


def run(show_icon: bool) -> None:
    settings = load_settings(ROOT / "settings.toml")
    model = load_model(ROOT / "models" / settings.model)
    log_dir = LOG_DIR if settings.log else None
    actions: queue.Queue[Action] = queue.Queue()
    start_hotkey_listener(actions, keyboard.Key[settings.hotkey])
    actions.put(Started(settings.model, settings.dev, settings.commands))
    state = State("idle", "", False, ())
    hint = f"holdsay - hold {hotkey_label(settings.hotkey)} and speak"
    icon = open_tray(actions, hint) if show_icon else None
    edges = Edges(actions, model, Mic(), icon)
    print(f"Ready. Hold {settings.hotkey} and speak. Ctrl+C to quit.")
    try:
        running = True
        while running:
            try:
                action = actions.get(timeout=0.2)  # a plain get() blocks Ctrl+C
            except queue.Empty:
                continue
            append_action(log_dir, action)
            state, effects = update(state, action)
            for effect in effects:
                match effect:
                    case Exit():
                        running = False
                    case _:
                        run_effect(effect, edges)
    finally:
        if icon is not None:
            close_tray(icon)
