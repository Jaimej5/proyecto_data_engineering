"""
Ejecuta un fichero .sql sobre los CSV del proyecto y muestra el resultado. Lee un fichero .sql, convierte tus CSV en tablas y ejecuta cada consulta mostrando el resultado.

Uso:
    python src/ejecutar_sql.py sql/01_joins.sql
"""

import sys # Para hablar con el sistema
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parents[1]

# Cada CSV se convierte en una tabla con este nombre
TABLAS = {
    "activos": RAIZ / "data" / "input" / "activos_sucios.csv",
    "organizaciones": RAIZ / "data" / "input" / "organizaciones.csv",
    "incidencias": RAIZ / "data" / "input" / "incidencias.csv",
}


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python src/ejecutar_sql.py <fichero.sql>")
        return 1

    ruta_sql = Path(sys.argv[1])
    if not ruta_sql.is_absolute():
        ruta_sql = RAIZ / ruta_sql
    if not ruta_sql.exists():
        print(f"No existe: {ruta_sql}")
        return 1

    con = duckdb.connect()
    for nombre, ruta in TABLAS.items():
        con.execute(
            f"CREATE TABLE {nombre} AS "
            f"SELECT * FROM read_csv_auto('{ruta.as_posix()}', all_varchar = true)" # all_varchar = true → todas las columnas se leen como TEXTO, tal cual vienen.
        )
        # Igual que tu CSV sucio: convertir tipos será trabajo nuestro (lección 2).

    # Separa el fichero en consultas por cada ";" y descarta las que solo son comentarios
    consultas = [c.strip() for c in ruta_sql.read_text(encoding="utf-8").split(";")]
    consultas = [
        c for c in consultas
        if c and not all(l.strip().startswith("--") or not l.strip() for l in c.splitlines())
    ]

    for i, consulta in enumerate(consultas, start=1):
        # El título de cada consulta es su primer comentario "--"
        titulo = next(
            (l.strip("- ").strip() for l in consulta.splitlines() if l.strip().startswith("--")),
            f"Consulta {i}",
        )
        print(f"\n=== {i}. {titulo} ===")
        try:
            print(con.sql(consulta))
        except duckdb.Error as e:
            print(f"ERROR: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main())