#!/usr/bin/env python3
"""
Automation Bot - Multi-purpose bot for macros, app control and game automation.
Cross-platform (Windows / Linux / macOS)

Usage examples:
  python main.py run examples/simple_click.yaml
  python main.py record
  python main.py position
  python main.py screenshot
"""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from core.actions import ActionEngine
from core.script_runner import ScriptRunner
from core.recorder import MacroRecorder

app = typer.Typer(
    name="automation-bot",
    help="Bot multipropósito para macros, automatización de apps y scripts de juegos.",
    add_completion=False
)
console = Console()


def banner():
    console.print(Panel.fit(
        "[bold cyan]Automation Bot[/bold cyan]\n"
        "[dim]Macros • Control de aplicaciones • Scripts de juegos[/dim]\n"
        "[yellow]FAILSAFE: mueve el ratón a la esquina superior izquierda para abortar[/yellow]",
        border_style="cyan"
    ))


@app.command()
def run(
    script: str = typer.Argument(..., help="Ruta al archivo YAML del script"),
    loops: Optional[int] = typer.Option(None, "--loops", "-l", help="Número de veces que se ejecuta"),
    confidence: float = typer.Option(0.8, help="Confianza para reconocimiento de imágenes (0-1)")
):
    """Ejecuta un script YAML de automatización."""
    banner()
    path = Path(script)
    if not path.exists():
        console.print(f"[red]No se encuentra el archivo: {script}[/red]")
        raise typer.Exit(1)

    engine = ActionEngine(confidence=confidence)
    runner = ScriptRunner(engine)
    try:
        runner.run_yaml_file(str(path), loops=loops)
    except KeyboardInterrupt:
        console.print("\n[yellow]Interrumpido por el usuario[/yellow]")
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def record(
    output: str = typer.Option("recorded_macro.yaml", "--output", "-o", help="Archivo de salida"),
    name: str = typer.Option("Recorded Macro", "--name", "-n")
):
    """Graba una macro (clics y teclas). Pulsa ESC para detener."""
    banner()
    recorder = MacroRecorder()
    try:
        recorder.start()
        recorder.print_preview()
        if recorder.events:
            recorder.save_yaml(output, name=name)
            console.print(f"\n[green]Puedes ejecutarlo con:[/green] python main.py run {output}")
    except KeyboardInterrupt:
        recorder.stop()
        console.print("[yellow]Grabación cancelada[/yellow]")


@app.command()
def position():
    """Muestra la posición actual del ratón en tiempo real (Ctrl+C para salir)."""
    banner()
    engine = ActionEngine()
    console.print("[dim]Mueve el ratón. Ctrl+C para salir.[/dim]\n")
    try:
        while True:
            x, y = engine.get_mouse_position()
            console.print(f"  X: [cyan]{x:4d}[/cyan]   Y: [cyan]{y:4d}[/cyan]", end="\r")
            import time
            time.sleep(0.05)
    except KeyboardInterrupt:
        console.print("\n")


@app.command()
def screenshot(
    path: str = typer.Option("screenshot.png", "--path", "-p"),
    region: Optional[str] = typer.Option(None, help="Región: x,y,width,height")
):
    """Toma una captura de pantalla."""
    banner()
    engine = ActionEngine()
    reg = None
    if region:
        parts = [int(p) for p in region.split(",")]
        if len(parts) == 4:
            reg = tuple(parts)
    saved = engine.screenshot(path, region=reg)
    console.print(f"[green]Captura guardada en:[/green] {saved}")


@app.command()
def info():
    """Muestra información del sistema y del bot."""
    banner()
    engine = ActionEngine()
    w, h = engine.get_screen_size()
    console.print(f"Resolución de pantalla: [cyan]{w} x {h}[/cyan]")
    console.print(f"Sistema operativo: [cyan]{engine.os}[/cyan]")
    console.print(f"Posición actual del ratón: [cyan]{engine.get_mouse_position()}[/cyan]")
    windows = engine.list_windows()
    if windows:
        console.print("\n[bold]Ventanas abiertas (primeras 15):[/bold]")
        for t in windows[:15]:
            console.print(f"  • {t}")


@app.command()
def examples():
    """Muestra ejemplos de uso y estructura de scripts."""
    banner()
    md = """
## Cómo crear un script YAML

```yaml
name: Mi primer macro
description: Ejemplo simple
loops: 1
steps:
  - action: open
    path: notepad.exe          # o "gedit", "TextEdit", etc.

  - action: wait
    seconds: 1.5

  - action: type
    text: Hola desde el bot!

  - action: press
    key: enter

  - action: hotkey
    keys: ["ctrl", "s"]        # Guardar

  - action: wait
    seconds: 0.5

  - action: type
    text: mi_archivo.txt

  - action: press
    key: enter
```

## Acciones disponibles

| Acción          | Parámetros principales                  | Descripción                    |
|-----------------|-----------------------------------------|--------------------------------|
| click           | x, y, button, clicks                    | Clic del ratón                 |
| double_click    | x, y                                    | Doble clic                     |
| right_click     | x, y                                    | Clic derecho                   |
| move            | x, y, duration                          | Mover ratón                    |
| drag            | x, y, duration                          | Arrastrar                      |
| scroll          | clicks                                  | Scroll (negativo = abajo)      |
| type / write    | text, interval                          | Escribir texto                 |
| press           | key                                     | Pulsar una tecla               |
| hotkey          | keys (lista)                            | Combinación (ctrl+c, etc.)     |
| wait / sleep    | seconds                                 | Esperar                        |
| click_image     | image, timeout, clicks                  | Buscar imagen y hacer clic     |
| wait_image      | image, timeout                          | Esperar a que aparezca imagen  |
| open            | path                                    | Abrir aplicación               |
| activate        | title                                   | Traer ventana al frente        |
| screenshot      | path                                    | Guardar captura                |
| kill            | name                                    | Matar proceso                  |
| alert           | text                                    | Mostrar alerta                 |

## Consejos para juegos

1. Usa `click_image` + capturas de botones/recursos del juego.
2. Añade `wait` generosos para evitar detección.
3. Pon `loops` alto para auto-farm.
4. **Importante**: muchos juegos prohíben bots. Úsalo bajo tu responsabilidad.
"""
    console.print(Markdown(md))


@app.callback()
def main():
    """Bot de automatización multipropósito."""
    pass


if __name__ == "__main__":
    app()
