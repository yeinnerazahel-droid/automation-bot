"""
Action Engine - Core of the automation bot.
Supports mouse, keyboard, image recognition, process control and more.
Cross-platform (Windows, Linux, macOS).
"""

import time
import subprocess
import platform
from typing import Optional, Tuple, List, Dict, Any
from pathlib import Path

import pyautogui
import psutil
from rich.console import Console

# Safety settings
pyautogui.FAILSAFE = True          # Move mouse to top-left corner to abort
pyautogui.PAUSE = 0.05             # Small pause between actions

console = Console()


class ActionEngine:
    """Engine that executes individual automation actions."""

    def __init__(self, confidence: float = 0.8, grayscale: bool = True):
        self.confidence = confidence
        self.grayscale = grayscale
        self.os = platform.system().lower()

    # ──────────────────────────────────────────────
    # Mouse
    # ──────────────────────────────────────────────
    def move_to(self, x: int, y: int, duration: float = 0.25) -> None:
        """Move mouse to absolute coordinates."""
        pyautogui.moveTo(x, y, duration=duration)

    def click(self, x: Optional[int] = None, y: Optional[int] = None,
              button: str = "left", clicks: int = 1, interval: float = 0.1) -> None:
        """Click at position (or current position)."""
        if x is not None and y is not None:
            pyautogui.click(x, y, clicks=clicks, interval=interval, button=button)
        else:
            pyautogui.click(clicks=clicks, interval=interval, button=button)

    def double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        self.click(x, y, clicks=2)

    def right_click(self, x: Optional[int] = None, y: Optional[int] = None) -> None:
        self.click(x, y, button="right")

    def drag_to(self, x: int, y: int, duration: float = 0.5, button: str = "left") -> None:
        pyautogui.dragTo(x, y, duration=duration, button=button)

    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None) -> None:
        """Positive = up, negative = down."""
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x=x, y=y)
        else:
            pyautogui.scroll(clicks)

    # ──────────────────────────────────────────────
    # Keyboard
    # ──────────────────────────────────────────────
    def type_text(self, text: str, interval: float = 0.03) -> None:
        """Type a string (supports most characters)."""
        pyautogui.write(text, interval=interval)

    def press(self, key: str) -> None:
        """Press a single key (e.g. 'enter', 'esc', 'f1', 'ctrl')."""
        pyautogui.press(key)

    def hotkey(self, *keys: str) -> None:
        """Press a combination of keys (e.g. 'ctrl', 'c')."""
        pyautogui.hotkey(*keys)

    def key_down(self, key: str) -> None:
        pyautogui.keyDown(key)

    def key_up(self, key: str) -> None:
        pyautogui.keyUp(key)

    # ──────────────────────────────────────────────
    # Image recognition (very useful for games & UIs)
    # ──────────────────────────────────────────────
    def locate(self, image_path: str, region: Optional[Tuple[int, int, int, int]] = None) -> Optional[Tuple[int, int]]:
        """
        Find an image on screen and return center coordinates.
        Returns None if not found.
        """
        try:
            location = pyautogui.locateCenterOnScreen(
                image_path,
                confidence=self.confidence,
                grayscale=self.grayscale,
                region=region
            )
            return location
        except pyautogui.ImageNotFoundException:
            return None
        except Exception as e:
            console.print(f"[red]Error locating image {image_path}: {e}[/red]")
            return None

    def click_image(self, image_path: str, clicks: int = 1,
                    region: Optional[Tuple[int, int, int, int]] = None,
                    timeout: float = 10.0, interval: float = 0.5) -> bool:
        """
        Wait until an image appears and click it.
        Returns True if successful.
        """
        start = time.time()
        while time.time() - start < timeout:
            pos = self.locate(image_path, region=region)
            if pos:
                self.click(pos[0], pos[1], clicks=clicks)
                return True
            time.sleep(interval)
        console.print(f"[yellow]Image not found within timeout: {image_path}[/yellow]")
        return False

    def wait_for_image(self, image_path: str, timeout: float = 30.0,
                       region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """Wait until an image appears on screen."""
        start = time.time()
        while time.time() - start < timeout:
            if self.locate(image_path, region=region):
                return True
            time.sleep(0.4)
        return False

    # ──────────────────────────────────────────────
    # Window / Process control
    # ──────────────────────────────────────────────
    def open_app(self, path_or_command: str) -> None:
        """Open an application (path or command)."""
        try:
            if self.os == "windows":
                subprocess.Popen(path_or_command, shell=True)
            else:
                subprocess.Popen(path_or_command.split())
            time.sleep(1.5)  # Give time to open
        except Exception as e:
            console.print(f"[red]Could not open {path_or_command}: {e}[/red]")

    def is_process_running(self, name: str) -> bool:
        """Check if a process is running (by name, partial match)."""
        name = name.lower()
        for proc in psutil.process_iter(['name']):
            try:
                if name in proc.info['name'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False

    def kill_process(self, name: str) -> int:
        """Kill processes matching name. Returns number killed."""
        killed = 0
        name = name.lower()
        for proc in psutil.process_iter(['name', 'pid']):
            try:
                if name in proc.info['name'].lower():
                    proc.kill()
                    killed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return killed

    def list_windows(self) -> List[str]:
        """Return titles of currently open windows (best effort)."""
        try:
            return [t for t in pyautogui.getAllTitles() if t.strip()]
        except Exception:
            return []

    def activate_window(self, title_substring: str) -> bool:
        """Bring a window to the front by partial title match."""
        try:
            windows = pyautogui.getWindowsWithTitle(title_substring)
            if windows:
                win = windows[0]
                if win.isMinimized:
                    win.restore()
                win.activate()
                time.sleep(0.3)
                return True
        except Exception as e:
            console.print(f"[yellow]Could not activate window '{title_substring}': {e}[/yellow]")
        return False

    # ──────────────────────────────────────────────
    # Utility
    # ──────────────────────────────────────────────
    def wait(self, seconds: float) -> None:
        time.sleep(seconds)

    def screenshot(self, path: str = "screenshot.png", region: Optional[Tuple] = None) -> str:
        """Take a screenshot and save it."""
        img = pyautogui.screenshot(region=region)
        img.save(path)
        return path

    def get_mouse_position(self) -> Tuple[int, int]:
        return pyautogui.position()

    def get_screen_size(self) -> Tuple[int, int]:
        return pyautogui.size()

    def alert(self, text: str, title: str = "Bot") -> None:
        """Show a simple alert dialog."""
        pyautogui.alert(text=text, title=title)

    def confirm(self, text: str, title: str = "Bot") -> bool:
        """Show yes/no dialog. Returns True if Yes."""
        return pyautogui.confirm(text=text, title=title, buttons=["Yes", "No"]) == "Yes"
