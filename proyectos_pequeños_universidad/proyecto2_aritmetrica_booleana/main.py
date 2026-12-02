import sys
from src.cli import pedir_problema_booleano

def main() -> None:
    print("=== Optimizador de Circuitos Combinacionales ===")
    problema = pedir_problema_booleano()
    
    print("\nDatos  registrados correctamente:")
    for clave, valor in problema.items():
        print(f"  {clave}: {valor}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEjecución cancelada por el usuario.")
        sys.exit(0)