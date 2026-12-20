"""
Simple Macro Recorder.
Records mouse clicks and key presses, then can export to YAML.
Note: This is a basic recorder. For production use, consider more advanced tools.
"""

import time
import yaml
from pathlib import Path
from typing import List, Dict, Any, Optional
from rich.console import Console
from rich.live import Live
from rich.table import Table

try:
    from pynput import mouse, keyboard
    from pynput.mouse import Button, Listener as MouseListener
    from pynput.keyboard import Key, Listener as KeyboardListener
except ImportError:
    mouse = keyboard = None

console = Console()


class MacroRecorder:
    """Records user input and converts it into a script."""

    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self.recording = False
        self.start_time: float = 0
        self._mouse_listener = None
        self._keyboard_listener = None

    def start(self) -> None:
        if mouse is None:
            console.print("[red]pynput is required for recording. Install with: pip install pynput[/red]")
            return

        self.events = []
        self.recording = True
        self.start_time = time.time()

        console.print("[bold green]● Recording started[/bold green]")
        console.print("[dim]Move mouse and click/type. Press ESC to stop recording.[/dim]\n")

        def on_click(x, y, button, pressed):
            if not self.recording:
                return False
            if pressed:
                btn = "left" if button == Button.left else "right" if button == Button.right else "middle"
                self.events.append({
                    "action": "click" if btn == "left" else "right_click",
                    "x": int(x),
                    "y": int(y),
                    "time": round(time.time() - self.start_time, 3)
                })

        def on_press(key):
            if not self.recording:
                return False
            try:
                if key == Key.esc:
                    self.stop()
                    return False

                # Convert special keys
                if hasattr(key, "char") and key.char is not None:
                    self.events.append({
                        "action": "type",
                        "text": key.char,
                        "time": round(time.time() - self.start_time, 3)
                    })
                else:
                    key_name = str(key).replace("Key.", "")
                    self.events.append({
                        "action": "press",
                        "key": key_name,
                        "time": round(time.time() - self.start_time, 3)
                    })
            except Exception:
                pass

        self._mouse_listener = MouseListener(on_click=on_click)
        self._keyboard_listener = KeyboardListener(on_press=on_press)

        self._mouse_listener.start()
        self._keyboard_listener.start()

        # Wait until stopped
        while self.recording:
            time.sleep(0.1)

    def stop(self) -> None:
        self.recording = False
        if self._mouse_listener:
            self._mouse_listener.stop()
        if self._keyboard_listener:
            self._keyboard_listener.stop()
        console.print(f"\n[bold yellow]■ Recording stopped. Captured {len(self.events)} events.[/bold yellow]")

    def to_script(self, name: str = "Recorded Macro", description: str = "") -> Dict[str, Any]:
        """Convert recorded events into a clean script with waits."""
        steps = []
        last_time = 0.0

        for event in self.events:
            delay = event["time"] - last_time
            if delay > 0.15:  # only add wait if meaningful
                steps.append({"action": "wait", "seconds": round(delay, 2)})
            last_time = event["time"]

            step = {k: v for k, v in event.items() if k != "time"}
            steps.append(step)

        return {
            "name": name,
            "description": description or "Recorded with Automation Bot",
            "loops": 1,
            "steps": steps
        }

    def save_yaml(self, path: str, name: str = "Recorded Macro") -> None:
        script = self.to_script(name)
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(script, f, default_flow_style=False, allow_unicode=True, sort_keys=False)
        console.print(f"[green]Script saved to: {path}[/green]")

    def print_preview(self) -> None:
        if not self.events:
            console.print("[yellow]No events recorded.[/yellow]")
            return

        table = Table(title="Recorded Events")
        table.add_column("#", style="dim")
        table.add_column("Action")
        table.add_column("Details")

        for i, ev in enumerate(self.events[:50], 1):  # limit preview
            details = ", ".join(f"{k}={v}" for k, v in ev.items() if k not in ("action", "time"))
            table.add_row(str(i), ev["action"], details)

        if len(self.events) > 50:
            table.add_row("...", f"+{len(self.events)-50} more", "")

        console.print(table)
