import sys
from src.cli import pedir_problema_booleano
from src.tools import imprimir_tabla_verdad, imprimir_tabla_induccion
from src.solver import (
    resolver_circuito_booleano,
    comprobar_induccion_perfecta,
    obtener_expresion_dual,
)
from src.circuit import (
    sintetizar_puertas_universales,
    calcular_ahorro_hardware,
    generar_diagrama_ascii,
)


def main() -> None:
    print("=== Optimizador y Sintetizador de Circuitos Combinacionales ===")
    problema = pedir_problema_booleano()
    modo = problema["modo"]

    if modo == "induccion":
        res_ind = comprobar_induccion_perfecta(
            problema["variables"],
            problema["f_python"],
            problema["g_python"],
        )
        imprimir_tabla_induccion(res_ind)
        print("\n" + "=" * 62)
        print(f"F = {problema['f_original']}")
        print(f"G = {problema['g_original']}")
        print("-" * 62)
        if res_ind["es_identidad"]:
            print("RESULTADO: ES UNA IDENTIDAD LÓGICA (F = G en los 2^n casos).")
        else:
            primero = res_ind["contraejemplos"][0]
            print(f"RESULTADO: NO ES IDENTIDAD. Falla en {len(res_ind['contraejemplos'])} caso(s).")
            print(f"Primer contraejemplo -> Índice {primero['indice']} {primero['bits']}: F={primero['f']}, G={primero['g']}")
        print("=" * 62)
        return

    if modo == "dualidad":
        dual = obtener_expresion_dual(problema["expresion_original"])
        print("\n" + "=" * 62)
        print(f"Expresión original : F  = {problema['expresion_original']}")
        print(f"Expresión dual     : Fd = {dual}")
        print("=" * 62)
        return

    # Modos 1 y 2: Minimización y síntesis completa del circuito
    resultado = resolver_circuito_booleano(problema)
    universales = sintetizar_puertas_universales(resultado)
    ahorro = calcular_ahorro_hardware(resultado)
    esquema = generar_diagrama_ascii(resultado)

    imprimir_tabla_verdad(resultado)

    print("\n" + "=" * 62)
    print(f"Tipo de función : {resultado['tipo_funcion']}")
    print(f"Minterms (Σm)   : {resultado['minterms']}")
    print(f"Maxterms (ΠM)   : {resultado['maxterms']}")
    if resultado["dont_cares"]:
        print(f"Don't Care (d)  : {resultado['dont_cares']}")
    print("-" * 62)
    print(f"SOP Canónica    : F = {resultado['sop_canonica']}")
    print(f"POS Canónica    : F = {resultado['pos_canonica']}")
    print("-" * 62)
    print(f"Implicantes Primos     : {', '.join(resultado['implicantes_primos']) or 'Ninguno'}")
    print(f"Implicantes Esenciales : {', '.join(resultado['implicantes_esenciales']) or 'Ninguno'}")
    print("-" * 62)
    print(f"SOP MÍNIMA   : F = {resultado['sop_minima']}")
    print(f"POS MÍNIMA   : F = {resultado['pos_minima']}")
    print("-" * 62)
    print(f"Solo NAND    : F = {universales['solo_nand']}")
    print(f"Solo NOR     : F = {universales['solo_nor']}")
    print("-" * 62)
    antes = ahorro["antes"]
    despues = ahorro["despues"]
    print(
        f"Hardware Antes (SOP Canónica) : {antes['total_puertas']} puertas "
        f"(NOT:{antes['not']}, AND:{antes['and']}, OR:{antes['or']}) | {antes['literales']} literales"
    )
    print(
        f"Hardware Después (SOP Mínima) : {despues['total_puertas']} puertas "
        f"(NOT:{despues['not']}, AND:{despues['and']}, OR:{despues['or']}) | {despues['literales']} literales"
    )
    print(
        f"Ahorro Total                  : {ahorro['puertas_ahorradas']} puertas "
        f"({ahorro['porcentaje_ahorro']:.1f} % de reducción)"
    )
    print("=" * 62)
    print(f"\n{esquema}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEjecución cancelada por el usuario.")
        sys.exit(0)