# 🐍 LearnPython - Laboratorio & Launcher Hub

Repositorio personal de prácticas, algoritmos y proyectos de ingeniería desarrollados en Python. Incluye un **lanzador interactivo por terminal (`main.py`)** que unifica todo el espacio de trabajo y permite ejecutar cualquier proyecto o script de forma aislada desde un único menú.

---

## 📂 Estructura del Repositorio

```text
LearnPython/
├── .venv/                              # Entorno virtual global del repositorio
├── main.py                             # Lanzador principal (CLI Hub interactivo)
├── requirements.txt                    # Dependencias compartidas (NumPy, Matplotlib, etc.)
├── proyectos_pequeños_universidad/     # Aplicaciones completas y prácticas de Ingeniería
│   ├── proyecto1_resolucion_sistema_lineal/
│   │   ├── src/                        # Lógica modularizada (cli, solver, plotter)
│   │   ├── main.py                     # Punto de entrada del proyecto
│   │   └── README.md                   # Documentación específica del proyecto
│   └── proyecto2_aritmetrica_booleana/
│       ├── src/                        # Lógica modularizada (cli, solver, circuit)
│       ├── main.py                     # Punto de entrada del proyecto
│       └── README.md                   # Documentación específica del proyecto
├── leet_code/                          # Problemas de algoritmia estructurados como subproyectos
│   └── ejemplo_problema/
│       └── main.py                     # Punto de entrada del ejercicio
└── aprender/                           # Apuntes ejecutables, sintaxis y pruebas de concepto
```

---

## 🚀 Cómo funciona el Lanzador (`main.py`)

El archivo `main.py` en la raíz actúa como un **centro de control en bucle infinito** hasta que decidas salir:

1. **Autodescubrimiento dinámico:** Escanea automáticamente las tres carpetas principales sin necesidad de registrar manualmente cada proyecto o archivo nuevo:
   * En **`proyectos_pequeños_universidad/`** (opción **1**) y **`leet_code/`** (opción **2**) busca subcarpetas que contengan su propio `main.py` (tratando cada ejercicio o aplicación como un módulo autocontenido).
   * En **`aprender/`** (opción **3**) lista directamente todos los archivos `.py` sueltos.
2. **Aislamiento de ejecución (`cwd`):** Cada programa se ejecuta en un subproceso independiente dentro de su propio directorio de trabajo. Esto evita conflictos con rutas relativas o importaciones internas (como `from src.solver import ...`).
3. **Entorno unificado:** Al ejecutarse mediante `sys.executable`, hereda automáticamente el entorno virtual `.venv` activo en la raíz.

---

## 🛠️ Instalación y Uso

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/Victorr501/LearnPython.git](https://github.com/Victorr501/LearnPython.git)
   cd LearnPython
   ```

2. **Crear y activar el entorno virtual:**
   ```bash
   python3 -m venv .venv
   ```
   * **Windows (PowerShell):** `.\.venv\Scripts\Activate.ps1`
   * **Linux / macOS:** `source .venv/bin/activate`

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Arrancar el lanzador principal:**
   ```bash
   python main.py
   ```

---

## ⌨️ Control de Ejecución y Atajos de Cierre

| Acción | macOS | Windows |
| :--- | :--- | :--- |
| **Salir del menú / submenú** | Opción `0` + `Enter` | Opción `0` + `Enter` |
| **Detener script en ejecución (terminal)** | `Control` + `C` | `Ctrl` + `C` |
| **Cerrar ventana gráfica (ej. Matplotlib)** | `Cmd (⌘)` + `W` | `Alt` + `F4` |
| **Cerrar aplicación completa (VS Code / Terminal)** | `Cmd (⌘)` + `Q` | `Alt` + `F4` |

---

## ➕ Cómo añadir contenido nuevo

* **Nuevo proyecto universitario o ejercicio de LeetCode:** Crea una subcarpeta dentro de `proyectos_pequeños_universidad/` (opción **1**) o `leet_code/` (opción **2**) con su propio `main.py` (y su carpeta `src/` con `__init__.py` si usa varios módulos). Aparecerá automáticamente en su menú correspondiente.
* **Nuevo apunte o prueba rápida:** Guarda cualquier archivo `.py` directamente dentro de `aprender/` (opción **3**).4