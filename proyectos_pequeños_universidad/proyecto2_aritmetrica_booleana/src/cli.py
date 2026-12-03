import re
from typing import Any

def _pedir_modo_entrada() -> str:
    """Solicita la operación a realizar."""
    print("\n¿Qué quieres hacer hoy?")
    print("  1. Minimizar circuito por expresión lógica (ej: A*P + A*M*~T)")
    print("  2. Minimizar circuito por minterms / Don't Care (ej: 10, 11, 12, 13, 14, 15)")
    print("  3. Demostrar identidad F = G por Inducción Perfecta")
    print("  4. Obtener expresión dual (Principio de Dualidad)")
    while True:
        opcion = input("Selecciona una opción (1 / 2 / 3 / 4): ").strip()
        if opcion in ("1", "2", "3", "4"):
            return opcion
        print(" Opción no válida. Escribe '1', '2', '3' o '4'.")

def _pedir_enetero_rango(mensaje: str, minimo: int, maximo: int)-> int:
    while True:
        try:
            valor = int(input(mensaje).strip())
            if minimo <= valor <= maximo:
                return valor
            print(f" Introduce un número entre {minimo} y {maximo}")
        except ValueError:
            print(" Entrada no válida. Debes introucir un número entero")

def _pedir_variables_manual(num_vars: int)-> list[str]:
    """Solicita los nombres de las variables (ej: A P M T) o usa x, Y, Z por defecto"""
    sugerencia = ["A", "B", "C", "D", "E", "F", "G", "H"][:num_vars]
    print(f"Introduce los nombres de las {num_vars} variables separados por espacios")
    while True:
        entrada = input(f"(Pulsa ENTER para usar {''.join(sugerencia)}): ").strip()
        if not entrada:
            return sugerencia
        
        vars_lista = entrada.replace(",", " ").split()
        if len(vars_lista) != num_vars:
            print(f" Se esperaban {num_vars} varibles, recibidas {len(vars_lista)}.")
            continue
        if not all(v.isalpha() and len(v) == 1 for v in vars_lista):
            print(" Usa lentras individaules para cada variable (ej: A P M T).")
            continue
        if len(set(v.upper() for v in vars_lista)) != num_vars:
            print(" No puedes repetir nombre de varibles")
            continue
        return [v.upper() for v in vars_lista]
    
def _pedir_lista_indices(mensaje: str, max_indice: int, prohidos: set[int] | None = None) -> list[int]:
    """Solicita una lista de índices decimales (minterms o don't cares) validando rango y duplicados."""
    prohidos = prohidos or set()
    while True:
        entrada = input(mensaje).strip()
        if not entrada:
            return []

        partes = entrada.replace(",", " ").split()
        try:
            indices = [int(x) for x in partes]
        except ValueError:
            print(" Todos los valores deben ser número enteros (ej: 0, 2, 5, 7).")
            continue
        
        if any(idx < 0 or idx > max_indice for idx in indices):
            print(f" Todos los índices deben estar entre 0 y {max_indice}.")
            continue
        
        solapados = set(indices) & prohidos
        if solapados:
            print(f" Los índices {sorted(solapados)} ya fueron introducidos como minterms.")
            continue
        
        return sorted(set(indices))
    
def _normalizar_expresion(expersion_raw: str)-> tuple[bool, str, list[str], str]:
    """
    Valida y traduce una expresión booleana de usuario a sintexis evaluable en Python.
    Soporta:
        - AND: *, &, ·
        - OR: + , |
        - NOT: ~, !, ¬
    Devuelve: (es_valida, mensaje_error, lista_variables_ordenadas, expresion_python)
    """
    expr = expersion_raw.strip().upper()
    if not expr:
        return False, "La expresión no puede estar vacía.", [], ""
    
    if not re.fullmatch(r"[A-Z01\s\+\|\*\·\&\~\!\¬\(\)]+", expr):
        return False, "Caracteres no válidos. Usa letras (A-Z), paréntesis y operadores (+, *, ~).", [], ""
    
    variables = sorted(set(re.findall(r"[A-Z]", expr)))
    if not variables:
        return False, "Debes incluir al menos una variable (ej: A, B, X).", [], ""
    if len(variables) > 8:
        return False, "Máximo 8 variables soportadas por rendimineto de tabla de verdad.", [], ""
    
    expr_py = expr
    expr_py = expr_py.replace("+", " or ").replace("|", " or ")
    expr_py = expr_py.replace("*", " and ").replace("&", " and ").replace("·", " and ")
    expr_py = expr_py.replace("~", " not ").replace("!", " not ").replace("¬", " not ")
    expr_py = re.sub(r"\s+", " ", expr_py).strip()
    
    entorno_prueba = {var: False for var in variables}
    try:
        restultado = eval(expr_py, {"__builtins__": None}, entorno_prueba)
        if not isinstance(restultado, (bool, int)):
            return False, "La expresión no evalúa a un valor lógico válido.", [], ""
    except SyntaxError:
        return False, "Error de sintaxis en la expresión (revisa parénteis o operadores seguidos).", [], ""
    except Exception as exc:
        return False, f"Error al interpretar la expresión: {exc}.", [], ""
    
    return True, "OK", variables, expr_py

def _pedir_expresion() -> dict[str, Any]:
    """Solicita y valida una expresión booleana por consola."""
    print("\nOperadores soportados: AND (*, &), OR (+, |), NOT (~, !), parénteis ()")
    print("Ejemplo: A*P + A*M*~T + A*M*P + A*M*T*~P")
    while True:
        raw = input("\nF = ").strip()
        valida, msg, variables, expr_py = _normalizar_expresion(raw)
        if valida:
            return{
                "modo": "expresion",
                "variables": variables,
                "expresion_original": raw,
                "expresion_python": expr_py,
                "minterms": None,
                "dont_cares": [],
            }
        print(f"{msg}")
        
def _pedir_minterms_y_dc() -> dict[str, Any]:
    """Solicita número de variables, nombres, minterms y condiciones Don't Care."""
    num_vars = _pedir_enetero_rango("\nNúmero de variables (2 a 8): ", 2, 8)
    variables = _pedir_variables_manual(num_vars)
    max_indice = (2**num_vars) - 1

    print(f"\nRango válido de términos decimales: 0 a {max_indice}")
    minterms = _pedir_lista_indices("Introduce los minterms (Σm) separados por comas o espacios: ", max_indice)
    dont_cares = _pedir_lista_indices(
        "Introduce los Don't Care (d) [ENTER si no hay]: ",
        max_indice,
        prohidos=set(minterms),
    )

    return {
        "modo": "minterms",
        "variables": variables,
        "expresion_original": None,
        "expresion_python": None,
        "minterms": minterms,
        "dont_cares": dont_cares,
    }

def _pedir_induccion_perfecta() -> dict[str, Any]:
    """Solicita dos expresiones booleanas F y G para comprobar si F = G."""
    print("\n--- DEMOSTRACIÓN POR INDUCCIÓN PERFECTA (F = G) ---")
    print("Operadores soportados: AND (*, &), OR (+, |), NOT (~, !, ¬), paréntesis ()")

    while True:
        raw_f = input("\nF = ").strip()
        val_f, msg_f, vars_f, py_f = _normalizar_expresion(raw_f)
        if val_f:
            break
        print(f" {msg_f}")

    while True:
        raw_g = input("G = ").strip()
        val_g, msg_g, vars_g, py_g = _normalizar_expresion(raw_g)
        if not val_g:
            print(f" {msg_g}")
            continue
        variables_unidas = sorted(set(vars_f) | set(vars_g))
        if len(variables_unidas) > 8:
            print(" Entre F y G superan el máximo de 8 variables.")
            continue
        return {
            "modo": "induccion",
            "variables": variables_unidas,
            "f_original": raw_f,
            "g_original": raw_g,
            "f_python": py_f,
            "g_python": py_g,
        }


def _pedir_dualidad() -> dict[str, Any]:
    """Solicita una expresión booleana para calcular su dual."""
    print("\n--- PRINCIPIO DE DUALIDAD ---")
    print("Ejemplo: X*(Y + Z)  -->  X+(Y · Z)")
    while True:
        raw = input("\nExpresión F = ").strip()
        valida, msg, variables, _ = _normalizar_expresion(raw)
        if valida:
            return {
                "modo": "dualidad",
                "variables": variables,
                "expresion_original": raw,
            }
        print(f" {msg}")
    
    


def pedir_problema_booleano() -> dict[str, Any]:
    """Punto de entrada de la CLI: recoge y valida un problema de Álgebra de Boole."""
    print("\n=== CONFIGURACIÓN DEL CIRCUITO COMBINACIONAL ===")
    modo = _pedir_modo_entrada()
    if modo == "1":
        return _pedir_expresion()
    if modo == "2":
        return _pedir_minterms_y_dc()
    if modo == "3":
        return _pedir_induccion_perfecta()
    return _pedir_dualidad()
