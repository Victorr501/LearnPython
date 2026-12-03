from typing import Any

def _formatear_nand_termino(patron: str, varibles: list[str])-> str:
    """Convierte un patrón SOP (ej. '10-') en una puerta NAND: NAND(A, B')"""
    
    literales = []
    for bit, var in zip(patron, varibles):
        if bit == "1":
            literales.append(var)
        elif bit == "0":
            literales.append(f"{var}'")
    if not literales:
        return "1"
    if len(literales) == 1:
        return f"NAND({literales[0]}, {literales[0]})"
    return f"NAND({', '.join(literales)})"

def _formatear_nor_termino(patron: str, variables: list[str])-> str:
    """Convierte un patrón POS (ej. '01-') en una puerta NOR: NOR(A, B')."""
    literales = []
    for bit, var in zip(patron, variables):
        if bit == "0":
            literales.append(var)
        elif bit == "1":
            literales.append(f"{var}'")
    if not literales:
        return "0"
    if len(literales) == 1:
        return f"NOR({literales[0]}, {literales[0]})"
    return f"NOR({', '.join(literales)})"


def sintetizar_puertas_universales(resultado: dict[str, Any]) -> dict[str, str]:
    """
    Traduce las expresiones mínimas SOP y POS a implementaciones exclusivas
    con puertas NAND y puertas NOR aplicando las leyes de De Morgan.
    """
    variables: list[str] = resultado["variables"]
    num_vars = len(variables)
    patrones_sop: list[str] = resultado["patrones_sop_min"]
    patrones_pos: list[str] = resultado["patrones_pos_min"]

    # 1. Síntesis solo NAND (a partir de SOP mínima)
    if not patrones_sop:
        expr_nand = "0 (Conexión directa a GND)"
    elif patrones_sop == ["-" * num_vars]:
        expr_nand = "1 (Conexión directa a VCC)"
    elif len(patrones_sop) == 1:
        p = patrones_sop[0]
        literales = [
            var if bit == "1" else f"NAND({var},{var})"
            for bit, var in zip(p, variables)
            if bit != "-"
        ]
        if len(literales) == 1:
            expr_nand = literales[0]
        else:
            interno = f"NAND({', '.join(literales)})"
            expr_nand = f"NAND({interno}, {interno})"
    else:
        terminos_nand = []
        for p in patrones_sop:
            literales_activos = [bit for bit in p if bit != "-"]
            if len(literales_activos) == 1:
                # Un literal suelto entra invertido a la NAND final: NAND(X, X)
                for bit, var in zip(p, variables):
                    if bit == "1":
                        terminos_nand.append(f"NAND({var}, {var})")
                    elif bit == "0":
                        terminos_nand.append(var)
            else:
                terminos_nand.append(_formatear_nand_termino(p, variables))
        expr_nand = f"NAND({', '.join(terminos_nand)})"

    # 2. Síntesis solo NOR (a partir de POS mínima)
    if not patrones_pos:
        expr_nor = "1 (Conexión directa a VCC)"
    elif patrones_pos == ["-" * num_vars]:
        expr_nor = "0 (Conexión directa a GND)"
    elif len(patrones_pos) == 1:
        p = patrones_pos[0]
        literales = [
            var if bit == "0" else f"NOR({var},{var})"
            for bit, var in zip(p, variables)
            if bit != "-"
        ]
        if len(literales) == 1:
            expr_nor = literales[0]
        else:
            interno = f"NOR({', '.join(literales)})"
            expr_nor = f"NOR({interno}, {interno})"
    else:
        terminos_nor = []
        for p in patrones_pos:
            literales_activos = [bit for bit in p if bit != "-"]
            if len(literales_activos) == 1:
                for bit, var in zip(p, variables):
                    if bit == "0":
                        terminos_nor.append(f"NOR({var}, {var})")
                    elif bit == "1":
                        terminos_nor.append(var)
            else:
                terminos_nor.append(_formatear_nor_termino(p, variables))
        expr_nor = f"NOR({', '.join(terminos_nor)})"

    return {
        "solo_nand": expr_nand,
        "solo_nor": expr_nor,
    }


def _contar_recursos_sop(patrones: list[str], num_vars: int) -> dict[str, int]:
    """Calcula el número de puertas NOT, AND, OR y literales para una lista de patrones SOP."""
    if not patrones or patrones == ["-" * num_vars]:
        return {"not": 0, "and": 0, "or": 0, "literales": 0, "total_puertas": 0}

    vars_negadas: set[int] = set()
    puertas_and = 0
    total_literales = 0

    for patron in patrones:
        literales_termino = 0
        for idx, bit in enumerate(patron):
            if bit != "-":
                literales_termino += 1
                if bit == "0":
                    vars_negadas.add(idx)
        total_literales += literales_termino
        if literales_termino >= 2:
            puertas_and += 1

    puertas_not = len(vars_negadas)
    puertas_or = 1 if len(patrones) >= 2 else 0
    total_puertas = puertas_not + puertas_and + puertas_or

    return {
        "not": puertas_not,
        "and": puertas_and,
        "or": puertas_or,
        "literales": total_literales,
        "total_puertas": total_puertas,
    }


def calcular_ahorro_hardware(resultado: dict[str, Any]) -> dict[str, Any]:
    """Compara el coste en puertas lógicas de la SOP Canónica frente a la SOP Mínima."""
    variables: list[str] = resultado["variables"]
    num_vars = len(variables)
    minterms: list[int] = resultado["minterms"]

    patrones_canon = [format(m, f"0{num_vars}b") for m in minterms]
    patrones_min: list[str] = resultado["patrones_sop_min"]

    antes = _contar_recursos_sop(patrones_canon, num_vars)
    despues = _contar_recursos_sop(patrones_min, num_vars)

    puertas_ahorradas = antes["total_puertas"] - despues["total_puertas"]
    if antes["total_puertas"] > 0:
        porcentaje_ahorro = (puertas_ahorradas / antes["total_puertas"]) * 100.0
    else:
        porcentaje_ahorro = 0.0

    return {
        "antes": antes,
        "despues": despues,
        "puertas_ahorradas": puertas_ahorradas,
        "porcentaje_ahorro": porcentaje_ahorro,
    }


def generar_diagrama_ascii(resultado: dict[str, Any]) -> str:
    """Genera un esquema lógico en arte ASCII del circuito SOP minimizado."""
    variables: list[str] = resultado["variables"]
    num_vars = len(variables)
    patrones: list[str] = resultado["patrones_sop_min"]

    lineas: list[str] = ["--- ESQUEMA DEL CIRCUITO COMBINACIONAL (SOP MÍNIMA) ---"]

    if not patrones:
        lineas.append("  [GND (0)] ----------------------------------------> F = 0")
        return "\n".join(lineas)

    if patrones == ["-" * num_vars]:
        lineas.append("  [VCC (1)] ----------------------------------------> F = 1")
        return "\n".join(lineas)

    # Caso de un único producto (sin puerta OR final)
    if len(patrones) == 1:
        p = patrones[0]
        entradas = [
            f"{var} ─[NOT]─" if bit == "0" else f"{var} ───────"
            for bit, var in zip(p, variables)
            if bit != "-"
        ]
        if len(entradas) == 1:
            lineas.append(f"  {entradas[0]}─────────────────────────────────> F")
        else:
            for idx, ent in enumerate(entradas):
                conector = "┐" if idx == 0 else ("┘" if idx == len(entradas) - 1 else "┤")
                etiqueta_and = "──[ AND ]──> F" if idx == len(entradas) // 2 else ""
                lineas.append(f"  {ent}{conector}{etiqueta_and}")
        return "\n".join(lineas)

    # Caso general: Nivel 1 (AND / cables directos) -> Nivel 2 (OR final)
    num_terminos = len(patrones)
    fila_or_central = num_terminos // 2

    for t_idx, p in enumerate(patrones):
        literales = [
            f"{var}'" if bit == "0" else var
            for bit, var in zip(p, variables)
            if bit != "-"
        ]
        etiqueta_entradas = ", ".join(literales).ljust(14)

        if len(literales) == 1:
            bloque_nivel1 = f"──(cable)──"
        else:
            bloque_nivel1 = f"──[ AND ]──"

        if t_idx == 0:
            bus_or = "┐"
        elif t_idx == num_terminos - 1:
            bus_or = "┘"
        else:
            bus_or = "┤"

        salida_or = "──[ OR ]──> F" if t_idx == fila_or_central else ""
        lineas.append(f"  ({etiqueta_entradas}) {bloque_nivel1}{bus_or}{salida_or}")

    return "\n".join(lineas)