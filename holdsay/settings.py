"""Read settings.toml. Fails at startup with a clear message if anything is wrong."""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import get_args

from pynput import keyboard

from holdsay.core import Command, to_command

COMMAND_NAMES: tuple[str, ...] = get_args(Command)


@dataclass(frozen=True, slots=True)
class Settings:
    hotkey: str
    model: str
    dev: bool
    log: bool
    commands: tuple[tuple[str, Command], ...]


def read_command(phrase: str, name: str) -> Command:
    command = to_command(name)
    if command is None:
        raise ValueError(
            f"settings.toml: command '{name}' (for '{phrase}') is not one of "
            f"{', '.join(COMMAND_NAMES)}"
        )
    return command


def hotkey_label(hotkey: str) -> str:
    """The key as people say it: ctrl_l is Left Ctrl."""
    match hotkey.split("_"):
        case [*name, "l"]:
            words = ["left", *name]
        case [*name, "r"]:
            words = ["right", *name]
        case words:
            pass
    return " ".join(words).title()


def load_settings(path: Path) -> Settings:
    with path.open("rb") as file:
        data = tomllib.load(file)
    hotkey = str(data["hotkey"])
    if hotkey not in keyboard.Key.__members__:
        raise ValueError(f"settings.toml: hotkey '{hotkey}' is not a pynput Key name")
    model = str(data["model"])
    if not (path.parent / "models" / model).is_dir():
        raise ValueError(f"settings.toml: models/{model}/ does not exist")
    commands: list[tuple[str, Command]] = []
    for phrase, name in data["commands"].items():
        commands.append((phrase.lower().strip(), read_command(phrase, str(name))))
    log = data.get("log", False) is True
    return Settings(hotkey, model, bool(data["dev"]), log, tuple(commands))
