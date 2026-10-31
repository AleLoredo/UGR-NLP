#!/usr/bin/env python3
"""
Busca secuencias ". XXX" (punto, espacio y tres mayúsculas seguidas) o
". X XX" (punto, espacio, mayúscula, espacio y dos mayúsculas) y reemplaza el espacio por un salto de línea, dejando el punto al final del
renglón y las mayúsculas al comienzo del siguiente.

Ejemplo:
    "fin del texto. ARTÍCULO 5"  ->  "fin del texto.\nARTÍCULO 5"

Uso:
    python3 cortar_mayusculas.py entrada.txt [salida.txt]

Si no se indica salida, se genera <entrada>_cortado.txt.
"""

import re
import sys
from pathlib import Path

MAYUS = "A-ZÁÉÍÓÚÜÑ"
# Punto + uno o más espacios, seguido (sin consumirlas) de:
#   - 3 mayúsculas seguidas:              ". XXX"
#   - 1 mayúscula, espacio, 2 mayúsculas: ". X XX"
PATRON = re.compile(rf"\. +(?=[{MAYUS}]{{3}}|[{MAYUS}] [{MAYUS}]{{2}})")


def leer_texto(ruta: Path) -> tuple[str, str]:
    """Lee el archivo probando codificaciones comunes."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return ruta.read_text(encoding=enc), enc
        except UnicodeDecodeError:
            continue
    raise ValueError(f"No se pudo decodificar {ruta}")


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    entrada = Path(sys.argv[1])
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else entrada.with_name(
        f"{entrada.stem}_cortado{entrada.suffix}"
    )

    texto, enc = leer_texto(entrada)
    nuevo, cambios = PATRON.subn(".\n", texto)

    enc_salida = "utf-8" if enc == "utf-8-sig" else enc
    salida.write_text(nuevo, encoding=enc_salida)

    print(f"Secuencias encontradas y cortadas: {cambios}")
    print(f"Archivo generado: {salida}")


if __name__ == "__main__":
    main()