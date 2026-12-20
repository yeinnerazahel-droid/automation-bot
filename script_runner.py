"""
Script Runner - Executes YAML or Python automation scripts.
"""

import time
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .actions import ActionEngine

console = Console()


class ScriptRunner:
    """Runs sequences of actions defined in YAML or simple dicts."""

    def __init__(self, engine: Optional[ActionEngine] = None):
        self.engine = engine or ActionEngine()
        self.variables: Dict[str, Any] = {}

    def load_yaml(self, path: str) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def run_script(self, script: Dict[str, Any], loops: int = 1) -> None:
        """
        Execute a script definition.
        Expected format:
        {
            "name": "My Macro",
            "description": "...",
            "loops": 1,
            "steps": [
                {"action": "click", "x": 100, "y": 200},
                {"action": "type", "text": "hello"},
                {"action": "wait", "seconds": 1.5},
                {"action": "click_image", "image": "button.png"},
                ...
            ]
        }
        """
        name = script.get("name", "Unnamed script")
        steps = script.get("steps", [])
        total_loops = script.get("loops", loops)

        console.print(f"\n[bold cyan]▶ Running: {name}[/bold cyan]")
        if script.get("description"):
            console.print(f"[dim]{script['description']}[/dim]")

        for loop_idx in range(total_loops):
            if total_loops > 1:
                console.print(f"[yellow]Loop {loop_idx + 1}/{total_loops}[/yellow]")

            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console,
                transient=True
            ) as progress:
                task = progress.add_task("Executing steps...", total=len(steps))

                for i, step in enumerate(steps):
                    action = step.get("action", "").lower()
                    progress.update(task, description=f"Step {i+1}/{len(steps)}: {action}")
                    self._execute_step(step)
                    progress.advance(task)

        console.print("[bold green]✓ Script finished[/bold green]\n")

    def run_yaml_file(self, path: str, loops: Optional[int] = None) -> None:
        script = self.load_yaml(path)
        if loops is not None:
            script["loops"] = loops
        self.run_script(script)

    def _execute_step(self, step: Dict[str, Any]) -> None:
        action = step.get("action", "").lower().strip()

        try:
            if action == "click":
                self.engine.click(
                    x=step.get("x"),
                    y=step.get("y"),
                    button=step.get("button", "left"),
                    clicks=step.get("clicks", 1)
                )
            elif action == "double_click":
                self.engine.double_click(step.get("x"), step.get("y"))
            elif action == "right_click":
                self.engine.right_click(step.get("x"), step.get("y"))
            elif action == "move":
                self.engine.move_to(step["x"], step["y"], duration=step.get("duration", 0.25))
            elif action == "drag":
                self.engine.drag_to(step["x"], step["y"], duration=step.get("duration", 0.5))
            elif action == "scroll":
                self.engine.scroll(step.get("clicks", -3))
            elif action == "type" or action == "write":
                self.engine.type_text(step.get("text", ""), interval=step.get("interval", 0.03))
            elif action == "press":
                self.engine.press(step["key"])
            elif action == "hotkey":
                keys = step.get("keys", [])
                if isinstance(keys, str):
                    keys = keys.split("+")
                self.engine.hotkey(*keys)
            elif action == "wait" or action == "sleep":
                self.engine.wait(step.get("seconds", step.get("time", 1.0)))
            elif action == "click_image":
                success = self.engine.click_image(
                    step["image"],
                    clicks=step.get("clicks", 1),
                    timeout=step.get("timeout", 10.0)
                )
                if not success and step.get("required", False):
                    raise RuntimeError(f"Required image not found: {step['image']}")
            elif action == "wait_image":
                found = self.engine.wait_for_image(
                    step["image"],
                    timeout=step.get("timeout", 30.0)
                )
                if not found and step.get("required", True):
                    raise RuntimeError(f"Image never appeared: {step['image']}")
            elif action == "open":
                self.engine.open_app(step["path"])
            elif action == "activate":
                self.engine.activate_window(step["title"])
            elif action == "screenshot":
                path = step.get("path", "screenshot.png")
                self.engine.screenshot(path)
                console.print(f"[dim]Screenshot saved: {path}[/dim]")
            elif action == "alert":
                self.engine.alert(step.get("text", "Message from bot"))
            elif action == "kill":
                count = self.engine.kill_process(step["name"])
                console.print(f"[dim]Killed {count} process(es) matching '{step['name']}'[/dim]")
            elif action == "comment" or action == "note":
                console.print(f"[dim]# {step.get('text', '')}[/dim]")
            else:
                console.print(f"[red]Unknown action: {action}[/red]")

        except Exception as e:
            console.print(f"[red]Error in step '{action}': {e}[/red]")
            if step.get("continue_on_error", False):
                return
            raise
