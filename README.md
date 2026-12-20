# Automation Bot 🤖

Bot multipropósito de automatización **multiplataforma** (Windows, Linux, macOS).

Puede:
- Ejecutar **macros** (clics, teclado, hotkeys)
- **Automatizar aplicaciones** (abrir programas, rellenar formularios, etc.)
- Crear **scripts de juegos** (auto-farm, repetición de acciones, reconocimiento de imágenes)
- Grabar macros automáticamente
- Control básico de procesos y ventanas

---

## ⚠️ Avisos importantes

1. **FAILSAFE**: Mueve el ratón a la **esquina superior izquierda** de la pantalla para detener cualquier automatización de emergencia.
2. **Juegos**: Muchos juegos online prohíben bots y automatización. Usar este software puede resultar en baneos. **Úsalo bajo tu propia responsabilidad**.
3. Este bot es una plantilla educativa. No se responsabiliza de usos indebidos.

---

## Instalación

```bash
# Clona o copia la carpeta automation_bot
cd automation_bot

# Crea un entorno virtual (recomendado)
python -m venv venv

# Activa el entorno
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

# Instala dependencias
pip install -r requirements.txt
```

> **Nota en Linux**: Puede que necesites instalar `scrot` o `gnome-screenshot` y dar permisos de accesibilidad.
> **Nota en macOS**: Debes dar permisos de Accesibilidad y Grabación de pantalla a la Terminal/Python en Preferencias del Sistema.

---

## Uso rápido

```bash
# Ver ayuda
python main.py --help

# Ver ejemplos y lista de acciones
python main.py examples

# Ver posición del ratón en tiempo real (útil para sacar coordenadas)
python main.py position

# Tomar captura de pantalla
python main.py screenshot -p mi_captura.png

# Ejecutar un script
python main.py run examples/simple_click.yaml

# Ejecutar un script varias veces
python main.py run examples/game_autofarm_example.yaml --loops 50

# Grabar una macro (pulsa ESC para detener)
python main.py record -o mi_macro.yaml -n "Mi primera macro"
```

---

## Estructura de un script YAML

```yaml
name: Nombre del script
description: Descripción opcional
loops: 5                    # cuántas veces repetir todo el script

steps:
  - action: open
    path: notepad.exe

  - action: wait
    seconds: 1.5

  - action: type
    text: "Hola mundo"

  - action: press
    key: enter

  - action: click
    x: 100
    y: 200
    button: left
    clicks: 1

  - action: click_image
    image: images/boton.png
    timeout: 10
    clicks: 1

  - action: hotkey
    keys: ["ctrl", "s"]

  - action: activate
    title: "Chrome"

  - action: kill
    name: notepad
```

### Acciones disponibles

| Acción         | Parámetros principales               | Uso típico                          |
|----------------|--------------------------------------|-------------------------------------|
| `click`        | x, y, button, clicks                 | Clic normal                         |
| `double_click` | x, y                                 | Doble clic                          |
| `right_click`  | x, y                                 | Clic derecho                        |
| `move`         | x, y, duration                       | Mover ratón                         |
| `drag`         | x, y, duration                       | Arrastrar                           |
| `scroll`       | clicks                               | Scroll (negativo = abajo)           |
| `type` / `write`| text, interval                      | Escribir texto                      |
| `press`        | key                                  | Una tecla (`enter`, `esc`, `f1`...) |
| `hotkey`       | keys (lista)                         | `ctrl+c`, `alt+f4`, etc.            |
| `wait`         | seconds                              | Pausa                               |
| `click_image`  | image, timeout, clicks               | Buscar imagen y hacer clic          |
| `wait_image`   | image, timeout                       | Esperar a que aparezca una imagen   |
| `open`         | path                                 | Abrir programa                      |
| `activate`     | title                                | Traer ventana al frente             |
| `screenshot`   | path                                 | Guardar captura                     |
| `kill`         | name                                 | Cerrar proceso                      |
| `alert`        | text                                 | Mostrar mensaje                     |
| `comment`      | text                                 | Solo documentación                  |

---

## Flujo recomendado para crear un bot de juego

1. Abre el juego y colócalo en la resolución que vas a usar siempre.
2. Ejecuta `python main.py position` y anota coordenadas importantes.
3. Toma capturas de botones/recursos con `python main.py screenshot`.
4. Recorta las imágenes de los botones (con cualquier editor) y guárdalas en `images/`.
5. Crea o modifica un YAML usando `click_image` + `wait`.
6. Prueba con `loops: 1` primero.
7. Cuando funcione, aumenta los loops.

---

## Moderación / Administración

Puedes usar el bot también para tareas de administración local:

- Cerrar procesos (`kill`)
- Abrir y preparar herramientas de admin
- Rellenar formularios de tickets o paneles
- Combinarlo con scripts de Python propios importando `ActionEngine`

Ejemplo de extensión (crea un archivo `scripts/admin_tools.py`):

```python
from core.actions import ActionEngine

engine = ActionEngine()

# Cerrar todos los procesos de un programa
engine.kill_process("chrome")

# Abrir el administrador de tareas
engine.hotkey("ctrl", "shift", "esc")
```

---

## Estructura del proyecto

```
automation_bot/
├── main.py                 # CLI principal
├── requirements.txt
├── README.md
├── core/
│   ├── actions.py          # Motor de acciones (ratón, teclado, imágenes...)
│   ├── script_runner.py    # Ejecutor de scripts YAML
│   └── recorder.py         # Grabador de macros
├── examples/
│   ├── simple_click.yaml
│   ├── open_and_type.yaml
│   ├── form_filler.yaml
│   └── game_autofarm_example.yaml
└── scripts/                # Tus scripts personalizados
```

---

## Consejos avanzados

- **Reconocimiento de imágenes**: Es la forma más robusta de interactuar con UIs y juegos. Usa `confidence` entre 0.7-0.9.
- **Velocidad**: Aumenta `pyautogui.PAUSE` en `actions.py` si el sistema es lento.
- **Multi-monitor**: Las coordenadas son absolutas respecto a la pantalla virtual.
- **Extender**: Puedes importar `ActionEngine` en tus propios scripts Python y combinarlo con APIs, Selenium, etc.

¿Quieres que añada alguna funcionalidad concreta (Discord integration, más acciones, interfaz gráfica, etc.)? Dime y lo ampliamos.
