"""Carga los CSV en PostgreSQL y ejecuta las consultas.

Uso (PowerShell), después de `python -m src`:
    python -m src.bd cargar
    python -m src.bd consultas
"""
import argparse
import csv
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

import psycopg

from src.__main__ import SALIDA

SQL = Path(__file__).resolve().parent.parent / "sql"
URL = "postgresql://postgres@127.0.0.1:5432/demanda"   # se cambia con DATABASE_URL


def crear_esquema(con) -> None:
    con.execute((SQL / "esquema.sql").read_text(encoding="utf-8"))


def cargar(con, desde: date, hasta: date, demanda: list, temperatura: list) -> None:
    """Sustituye todo el contenido en una sola transacción: si algo falla, no cambia nada."""
    dias = [(desde + timedelta(days=n),) for n in range((hasta - desde).days + 1)]
    with con.transaction(), con.cursor() as cur:
        cur.execute("TRUNCATE dias, demanda, temperatura")
        cur.executemany("INSERT INTO dias (fecha) VALUES (%s)", dias)
        cur.executemany("INSERT INTO demanda VALUES (%s, %s)", demanda)
        cur.executemany("INSERT INTO temperatura VALUES (%s, %s)", temperatura)


def consultar(con, nombre: str) -> tuple[list[str], list[tuple]]:
    """Ejecuta sql/consultas/<nombre>.sql y devuelve columnas y filas."""
    cur = con.execute((SQL / "consultas" / f"{nombre}.sql").read_text(encoding="utf-8"))
    return [c.name for c in cur.description], cur.fetchall()


def _leer_csv(ruta: Path) -> list[tuple[str, str]]:
    with ruta.open(encoding="utf-8", newline="") as archivo:
        return [tuple(fila) for fila in list(csv.reader(archivo))[1:]]   # sin la cabecera


def _mostrar(titulo: str, columnas: list[str], filas: list[tuple]) -> None:
    tabla = [columnas] + [["-" if v is None else str(v) for v in fila] for fila in filas]
    anchos = [max(len(fila[i]) for fila in tabla) for i in range(len(columnas))]
    print(f"\n== {titulo} ==")
    for fila in tabla:
        print("  ".join(valor.ljust(ancho) for valor, ancho in zip(fila, anchos)))


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m src.bd")
    parser.add_argument("accion", choices=["cargar", "consultas"])
    args = parser.parse_args()
    if args.accion == "cargar" and not (SALIDA / "resumen.json").exists():
        print("Error: no hay datos. Ejecuta antes: python -m src", file=sys.stderr)
        return 1
    try:
        with psycopg.connect(os.environ.get("DATABASE_URL", URL), autocommit=True, connect_timeout=10) as con:
            crear_esquema(con)
            if args.accion == "cargar":
                resumen = json.loads((SALIDA / "resumen.json").read_text(encoding="utf-8"))
                demanda = _leer_csv(SALIDA / "demanda.csv")
                temperatura = _leer_csv(SALIDA / "temperatura.csv")
                cargar(con, date.fromisoformat(resumen["desde"]), date.fromisoformat(resumen["hasta"]),
                       demanda, temperatura)
                print(f"Cargados {len(demanda)} días de demanda y {len(temperatura)} de temperatura.")
            else:
                for ruta in sorted((SQL / "consultas").glob("*.sql")):
                    _mostrar(ruta.stem, *consultar(con, ruta.stem))
    except psycopg.Error as error:
        print(f"Error de PostgreSQL: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
