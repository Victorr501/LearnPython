# Optimizador y Sintetizador de Circuitos Combinacionales (CLI)

Aplicación de línea de comandos desarrollada en **Python** para resolver problemas de **Álgebra de Boole y Diseño Lógico Combinacional**. El programa automatiza tanto la **Fase de Diseño** (tablas de verdad, formas canónicas y minimización equivalente a Mapas de Karnaugh) como la **Fase de Implementación** (síntesis con puertas directas o inversoras y cálculo de ahorro de hardware).

---

## Objetivos del Proyecto

* **Aterrizar la teoría de Sistemas Digitales en código:** Programar desde cero algoritmos de minimización lógica sin depender de cajas negras.
* **Arquitectura modular y limpia:** Separar la entrada/validación por consola (`cli.py`), el motor algebraico (`solver.py`) y la generación de esquemas lógicos (`circuit.py`).
* **Verificación automática:** Servir como herramienta de comprobación para ejercicios de tablas de verdad, equivalencias lógicas, Mapas de Karnaugh y diseño de circuitos combinacionales.

---

## Funcionalidades Principales

### 1. Entrada Flexible (`src/cli.py`)
* **Por expresión booleana:** Parseo de fórmulas escritas por el usuario (ej. `A*P + A*M*~T` o `(X + Y) * ~Z`).
* **Por tabla de verdad / notación decimal:** Introducción directa de *minterms* ($\sum m$), *maxterms* ($\prod M$) y condiciones indiferentes / *Don't Care* ($d$).

### 2. Motor de Diseño y Minimización (`src/solver.py`)
* **Generación de Tabla de Verdad:** Evaluación exhaustiva de las $2^n$ combinaciones posibles.
* **Formas Canónicas:** Obtención automática de la **FND / SOP** (Suma de Productos) y **FNC / POS** (Producto de Sumas).
* **Algoritmo de Quine-McCluskey:** Reducción exacta equivalente a los **Mapas de Karnaugh**, identificando implicantes primos e implicantes primos esenciales para obtener la expresión mínima **SOP** y **POS**.
* **Comprobador de Propiedades y Demostraciones:**
  * Verificación de **tautologías** y **contradicciones**.
  * Demostración de identidades por **inducción perfecta** (comparación caso a caso de tablas de verdad).
  * Cálculo de la **expresión dual** aplicando el Principio de Dualidad.

### 3. Fase de Implementación y Visualización (`src/circuit.py`)
* **Síntesis de Puertas Lógicas:**
  * Implementación con **puertas directas** (`AND`, `OR`, `NOT`).
  * Conversión a lógica universal mediante leyes de De Morgan (**solo puertas `NAND`** o **solo puertas `NOR`**).
* **Métrica de Optimización de Hardware:** Comparativa del número de puertas lógicas y literales necesarios antes vs. después de simplificar el circuito.
* **Esquema en Consola:** Representación visual ASCII del circuito lógico resultante.

---

## Estructura del Proyecto

```text
proyecto2_optimizador_booleano/
├── src/
│   ├── __init__.py       # Paquete importable
│   ├── cli.py            # Interfaz de consola y validación de expresiones/minterms
│   ├── solver.py         # Tablas de verdad, formas canónicas y Quine-McCluskey
│   └── circuit.py        # Síntesis NAND/NOR, conteo de puertas y esquema ASCII
├── main.py               # Punto de entrada (compatible con el Launcher Hub raíz)
└── README.md             # Documentación del proyecto
```

---

## Stack Tecnológico

* **Lenguaje:** Python 3.10+ (utilizando únicamente librería estándar: `itertools`, `re`, `dataclasses` para practicar algoritmia pura).
* **Exportación gráfica:** `matplotlib` / `schemdraw` para renderizar diagramas de puertas lógicas en imagen.

---

## Fases de Desarrollo

1. **Fase 1 (Tablas de Verdad y Canónicas):** Evaluador de expresiones booleanas, generación de tablas de verdad y extracción de SOP / POS.
2. **Fase 2 (Motor Quine-McCluskey):** Implementación de la agrupación por peso de Hamming, obtención de implicantes primos y selección de cobertura mínima (SOP y POS mínimas).
3. **Fase 3 (Implementación y Puertas Universales):** Transformación de la función mínima a redes `NAND-NAND` y `NOR-NOR`, cálculo de ahorro de puertas y dibujo ASCII.
4. **Fase 4 (Modo Demostración y Casos Prácticos):** Comprobador de identidades por inducción perfecta y resolución de problemas completos (como el sistema de alarma de 4 variables o controladores combinacionales).