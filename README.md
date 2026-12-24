# holdsay

**Windows only. English only.**

Offline push-to-talk dictation for Windows only. Moonshine tiny (fp32 ONNX) runs on your CPU. Nothing leaves the machine.

Run:

    uv sync
    uv run holdsay

holdsay starts hidden and the command returns; you can close the terminal. Look for the microphone icon by the clock (Windows may put it under the ^ arrow). Only one copy runs at a time.

Icon: grey is idle, red is recording, amber is transcribing. To quit, right-click the icon and choose Quit. Failures show as a notification; if holdsay cannot start, a message box says why.

To run it in the terminal instead, with printed output and no icon:

    uv run holdsay --console

The first `uv sync` needs internet to fetch the Python libraries. After that, holdsay runs fully offline.

Hold the hotkey (Left Ctrl by default), speak, release. The text is pasted into the focused window; your clipboard is restored afterwards.
Left Ctrl shortcuts (vim's Ctrl+D, Ctrl+W and so on) work as normal and cancel the recording.
With `--console`, Ctrl+C quits.

Spoken commands at the end of a recording: "enter", "new line", "backspace", "delete line", "mark that" (flags the last dictation and saves its audio to log/flags/).

Hotkey, model, spoken commands, dev mode and logging: edit settings.toml, then restart.

Log: off by default; recent actions stay in memory and nothing is written. With `log = true`, every action goes to log/YYYY-MM-DD.jsonl. Replay needs `log = true`: `uv run python -m holdsay.replay log/<file>.jsonl`.

Model: Moonshine tiny by Useful Sensors (Moonshine AI), MIT license, from onnx-community/moonshine-tiny-ONNX. See models/moonshine-tiny-fp32/LICENSE.

## Code style

- Pure core, IO at the edges: every event goes through one function,
  `update(state, action) -> (new_state, effects)`.
- Fully typed Python, clean under `ruff` and `ty`.
- Written to be ported to Rust: the core maps onto enums and `match`; the edges would be rewritten
  with Rust libraries.

The full rules are in `CLAUDE.md`.

## License

MIT for the holdsay code (see LICENSE). The model has its own MIT notice (see models/moonshine-tiny-fp32/LICENSE).
