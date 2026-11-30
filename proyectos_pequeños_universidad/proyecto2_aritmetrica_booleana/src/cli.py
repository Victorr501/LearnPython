import re
from typing import Any

def _pedir_modo_entrada() -> str:
    """Solicita si el usuario quiere introducir una expresión lógica o minterms"""
    print("\n¿Cómo quieres definir la función booleana?")
    print(" 1. Por expresión lógica (ej: A*P + A*M*)~T)")
    print(" 2. Pro lista de minterms / Don't Care (ej: 10, 11, 12, 13, 14, 15)")
    while True:
        opcion = input("Seleciona una opción (1 / 2): ").strip()
        if opcion in ("1", "2"):
            return opcion
        print(" Opción no válida. Escribe '1' o '2'.")

def _pedir_enetero_rango(mensaje: str, minimo: int, maximo: int)-> int:
    """Solicita un entero dentro de un rango cerrado [minimo, maximo]"""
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
    
