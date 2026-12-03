def imprimir_tabla_verdad(resultado: dict) -> None:
    variables = resultado["variables"]
    cabecera = " | ".join(variables) + " || F"
    print("\n--- TABLA DE VERDAD ---")
    print(f"Idx | {cabecera}")
    print("=" * (len(cabecera) + 8))
    for fila in resultado["tabla_verdad"]:
        bits_str = " | ".join(str(b) for b in fila["bits"])
        print(f"{fila['indice']:>3} | {bits_str} || {fila['salida']}")


def imprimir_tabla_induccion(res_induccion: dict) -> None:
    variables = res_induccion["variables"]
    cabecera = " | ".join(variables) + " || F | G | ¿F=G?"
    print("\n--- TABLA DE INDUCCIÓN PERFECTA ---")
    print(f"Idx | {cabecera}")
    print("-" * (len(cabecera) + 8))
    for fila in res_induccion["tabla"]:
        bits_str = " | ".join(str(b) for b in fila["bits"])
        marca = "OK" if fila["coincide"] else "X"
        print(f"{fila['indice']:>3} | {bits_str} || {fila['f']} | {fila['g']} |  {marca}")