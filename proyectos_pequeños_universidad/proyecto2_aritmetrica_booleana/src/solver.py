from itertools import combinations, product
from typing import Any


def _generar_tabla_verdad(problema: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Construye la tabla de verdad completa (2^n filas).
    Cada fila contiene: 'indice', 'bits' (tupla de 0/1), 'valores' (dict var->bool) y 'salida' (1, 0 o 'X').
    """
    variables: list[str] = problema["variables"]
    num_vars = len(variables)
    modo = problema["modo"]
    tabla: list[dict[str, Any]] = []

    if modo == "expresion":
        expr_py: str = problema["expresion_python"]
        for idx, bits in enumerate(product((0, 1), repeat=num_vars)):
            entorno = {var: bool(bit) for var, bit in zip(variables, bits)}
            res = eval(expr_py, {"__builtins__": None}, entorno)
            salida = 1 if bool(res) else 0
            tabla.append({
                "indice": idx,
                "bits": bits,
                "valores": entorno,
                "salida": salida,
            })
    else:
        minterms = set(problema["minterms"] or [])
        dont_cares = set(problema["dont_cares"] or [])
        for idx, bits in enumerate(product((0, 1), repeat=num_vars)):
            entorno = {var: bool(bit) for var, bit in zip(variables, bits)}
            if idx in minterms:
                salida: int | str = 1
            elif idx in dont_cares:
                salida = "X"
            else:
                salida = 0
            tabla.append({
                "indice": idx,
                "bits": bits,
                "valores": entorno,
                "salida": salida,
            })

    return tabla


def _formatear_termino_sop(patron: str, variables: list[str]) -> str:
    """Convierte un patrón binario con guiones (ej: '10-0') en producto lógico (ej: \"A·B'·D'\")."""
    literales = []
    for bit, var in zip(patron, variables):
        if bit == "1":
            literales.append(var)
        elif bit == "0":
            literales.append(f"{var}'")
    return "·".join(literales) if literales else "1"


def _formatear_termino_pos(patron: str, variables: list[str]) -> str:
    """
    Convierte un patrón binario de maxterm/implicante de cero (ej. '01-1')
    en suma lógica (ej. \"(A + B' + D')\"). En POS, 0 -> variable directa, 1 -> negada.
    """
    literales = []
    for bit, var in zip(patron, variables):
        if bit == "0":
            literales.append(var)
        elif bit == "1":
            literales.append(f"{var}'")
    if not literales:
        return "0"
    if len(literales) == 1:
        return literales[0]
    return f"({' + '.join(literales)})"


def _combinar_patrones(p1: str, p2: str) -> str | None:
    """Si dos patrones difieren en exactamente 1 bit, devuelve el patrón fusionado con '-'."""
    diferencias = 0
    resultado = []
    for c1, c2 in zip(p1, p2):
        if c1 != c2:
            if c1 == "-" or c2 == "-":
                return None
            diferencias += 1
            resultado.append("-")
        else:
            resultado.append(c1)
    return "".join(resultado) if diferencias == 1 else None


def _quine_mccluskey(
    terminos_objetivo: list[int],
    dont_cares: list[int],
    num_vars: int,
) -> tuple[list[str], list[str], list[str]]:
    """
    Ejecuta el algoritmo de Quine-McCluskey.
    Devuelve: (implicantes_primos, implicantes_esenciales, cobertura_minima_patrones)
    """
    if not terminos_objetivo:
        return [], [], []

    todos = sorted(set(terminos_objetivo) | set(dont_cares))
    if len(todos) == 2 ** num_vars:
        patron_total = "-" * num_vars
        return [patron_total], [patron_total], [patron_total]

    grupos: dict[int, dict[str, set[int]]] = {}
    for num in todos:
        binario = format(num, f"0{num_vars}b")
        unos = binario.count("1")
        grupos.setdefault(unos, {})[binario] = {num}

    implicantes_primos: dict[str, set[int]] = {}

    while grupos:
        nuevos_grupos: dict[int, dict[str, set[int]]] = {}
        usados: set[str] = set()
        claves_ordenadas = sorted(grupos.keys())

        for i in range(len(claves_ordenadas) - 1):
            g1 = grupos[claves_ordenadas[i]]
            g2 = grupos[claves_ordenadas[i + 1]]

            for p1, cov1 in g1.items():
                for p2, cov2 in g2.items():
                    combinado = _combinar_patrones(p1, p2)
                    if combinado is not None:
                        usados.add(p1)
                        usados.add(p2)
                        unos = combinado.count("1")
                        nuevos_grupos.setdefault(unos, {}).setdefault(combinado, set()).update(cov1 | cov2)

        for grupo in grupos.values():
            for patron, cobertura in grupo.items():
                if patron not in usados:
                    implicantes_primos[patron] = cobertura

        grupos = nuevos_grupos

    objetivo_set = set(terminos_objetivo)
    tabla_cobertura: dict[str, set[int]] = {
        patron: (cov & objetivo_set)
        for patron, cov in implicantes_primos.items()
        if (cov & objetivo_set)
    }

    esenciales: set[str] = set()
    cubiertos: set[int] = set()

    for m in terminos_objetivo:
        candidatos = [p for p, cov in tabla_cobertura.items() if m in cov]
        if len(candidatos) == 1:
            esencial = candidatos[0]
            esenciales.add(esencial)
            cubiertos.update(tabla_cobertura[esencial])

    seleccionados = list(esenciales)
    restantes = objetivo_set - cubiertos

    if restantes:
        no_esenciales = [p for p in tabla_cobertura if p not in esenciales]
        mejor_extra: tuple[str, ...] | None = None

        for r in range(1, len(no_esenciales) + 1):
            for combo in combinations(no_esenciales, r):
                union_cov: set[int] = set()
                for p in combo:
                    union_cov.update(tabla_cobertura[p])
                if restantes.issubset(union_cov):
                    if mejor_extra is None or sum(num_vars - p.count("-") for p in combo) < sum(
                        num_vars - p.count("-") for p in mejor_extra
                    ):
                        mejor_extra = combo
            if mejor_extra is not None:
                seleccionados.extend(mejor_extra)
                break

    seleccionados.sort(key=lambda p: (num_vars - p.count("-"), p))
    lista_primos = sorted(tabla_cobertura.keys(), key=lambda p: (num_vars - p.count("-"), p))
    lista_esenciales = sorted(esenciales, key=lambda p: (num_vars - p.count("-"), p))

    return lista_primos, lista_esenciales, seleccionados


def resolver_circuito_booleano(problema: dict[str, Any]) -> dict[str, Any]:
    """
    Analiza y minimiza una función booleana completa:
      - Genera tabla de verdad
      - Obtiene expresiones canónicas SOP y POS
      - Minimiza mediante Quine-McCluskey (SOP mínima y POS mínima)
      - Detecta tautologías, contradicciones y expresión dual
    """
    variables: list[str] = problema["variables"]
    num_vars = len(variables)

    tabla_verdad = _generar_tabla_verdad(problema)

    minterms = [fila["indice"] for fila in tabla_verdad if fila["salida"] == 1]
    maxterms = [fila["indice"] for fila in tabla_verdad if fila["salida"] == 0]
    dont_cares = [fila["indice"] for fila in tabla_verdad if fila["salida"] == "X"]

    patrones_sop_canon = [format(m, f"0{num_vars}b") for m in minterms]
    patrones_pos_canon = [format(M, f"0{num_vars}b") for M in maxterms]

    sop_canonica = (
        " + ".join(_formatear_termino_sop(p, variables) for p in patrones_sop_canon)
        if patrones_sop_canon
        else "0 (Contradicción)"
    )
    pos_canonica = (
        " · ".join(_formatear_termino_pos(p, variables) for p in patrones_pos_canon)
        if patrones_pos_canon
        else "1 (Tautología)"
    )

    primos_sop, esenciales_sop, min_patrones_sop = _quine_mccluskey(minterms, dont_cares, num_vars)
    if not minterms:
        sop_minima = "0"
    elif min_patrones_sop == ["-" * num_vars]:
        sop_minima = "1"
    else:
        sop_minima = " + ".join(_formatear_termino_sop(p, variables) for p in min_patrones_sop)

    _, _, min_patrones_pos = _quine_mccluskey(maxterms, dont_cares, num_vars)
    if not maxterms:
        pos_minima = "1"
    elif min_patrones_pos == ["-" * num_vars]:
        pos_minima = "0"
    else:
        pos_minima = " · ".join(_formatear_termino_pos(p, variables) for p in min_patrones_pos)

    if len(minterms) + len(dont_cares) == 2 ** num_vars and len(minterms) > 0 and not maxterms:
        tipo_funcion = "TAUTOLOGIA"
    elif not minterms:
        tipo_funcion = "CONTRADICCION"
    else:
        tipo_funcion = "CONTINGENCIA"

    return {
        "variables": variables,
        "tabla_verdad": tabla_verdad,
        "minterms": minterms,
        "maxterms": maxterms,
        "dont_cares": dont_cares,
        "tipo_funcion": tipo_funcion,
        "sop_canonica": sop_canonica,
        "pos_canonica": pos_canonica,
        "implicantes_primos": [_formatear_termino_sop(p, variables) for p in primos_sop],
        "implicantes_esenciales": [_formatear_termino_sop(p, variables) for p in esenciales_sop],
        "patrones_sop_min": min_patrones_sop,
        "patrones_pos_min": min_patrones_pos,
        "sop_minima": sop_minima,
        "pos_minima": pos_minima,
    }
    
def comprobar_induccion_perfecta(
    variables: list[str],
    expr_f_py: str,
    expr_g_py: str,
) -> dict[str, Any]:
    """
    Comprueba si dos expresiones booleanas F y G son una identidad lógica
    mediante Inducción Perfecta (comparando sus salidas en las 2^n filas).
    """
    num_vars = len(variables)
    filas_comparativa: list[dict[str, Any]] = []
    contraejemplos: list[dict[str, Any]] = []

    for idx, bits in enumerate(product((0, 1), repeat=num_vars)):
        entorno = {var: bool(bit) for var, bit in zip(variables, bits)}
        val_f = 1 if bool(eval(expr_f_py, {"__builtins__": None}, entorno)) else 0
        val_g = 1 if bool(eval(expr_g_py, {"__builtins__": None}, entorno)) else 0
        coincide = val_f == val_g

        fila = {
            "indice": idx,
            "bits": bits,
            "f": val_f,
            "g": val_g,
            "coincide": coincide,
        }
        filas_comparativa.append(fila)
        if not coincide:
            contraejemplos.append(fila)

    return {
        "variables": variables,
        "es_identidad": len(contraejemplos) == 0,
        "tabla": filas_comparativa,
        "contraejemplos": contraejemplos,
    }


def obtener_expresion_dual(expresion_raw: str) -> str:
    """
    Aplica el Principio de Dualidad del Álgebra de Boole:
      - Intercambia OR (+, |) <-> AND (*, &, ·)
      - Intercambia constantes 0 <-> 1
      - Mantiene variables, paréntesis y negaciones intactas
    """
    resultado: list[str] = []
    for ch in expresion_raw.strip().upper():
        if ch in ("+", "|"):
            resultado.append("·")
        elif ch in ("*", "&", "·"):
            resultado.append("+")
        elif ch == "0":
            resultado.append("1")
        elif ch == "1":
            resultado.append("0")
        else:
            resultado.append(ch)
    return "".join(resultado)