"""Descarga, valida y guarda los datos.

Uso (PowerShell):
    python -m src
    python -m src --desde 2025-01-01 --hasta 2025-12-31
"""
import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src.config import INICIO, RANGO_DEMANDA, RANGO_TEMPERATURA
from src.meteo import descargar_temperaturas
from src.ree import ErrorFuente, descargar_demanda
from src.validacion import dias_que_faltan, validar

SALIDA = Path("datos")


def _cuentas(filas: list, buenas: pd.DataFrame, malas: pd.DataFrame, inicio: date, fin: date) -> dict:
    return {"leidos": len(filas), "aceptados": len(buenas), "rechazados": len(malas),
            "faltan": dias_que_faltan(buenas["fecha"], inicio, fin)}   # días sin dato válido


def ejecutar(inicio: date, fin: date, salida: Path, demanda=descargar_demanda,
             temperaturas=descargar_temperaturas) -> dict:
    """Descarga las dos fuentes antes de escribir: si una falla, no se toca nada."""
    filas_d, actualizado = demanda(inicio, fin)
    filas_t = temperaturas(inicio, fin)

    buenas_d, malas_d = validar(filas_d, "demanda_mwh", RANGO_DEMANDA, limite=actualizado)
    buenas_t, malas_t = validar(filas_t, "temperatura_c", RANGO_TEMPERATURA)
    resumen = {
        "desde": str(inicio), "hasta": str(fin), "actualizado_ree": str(actualizado),
        "demanda": _cuentas(filas_d, buenas_d, malas_d, inicio, fin),
        "temperatura": _cuentas(filas_t, buenas_t, malas_t, inicio, fin),
    }

    salida.mkdir(parents=True, exist_ok=True)
    buenas_d.to_csv(salida / "demanda.csv", index=False)
    buenas_t.to_csv(salida / "temperatura.csv", index=False)
    rechazados = [malas.assign(fuente=nombre) for nombre, malas in
                  (("demanda", malas_d), ("temperatura", malas_t)) if not malas.empty]
    columnas = ["fuente", "fecha", "motivo", "demanda_mwh", "temperatura_c"]
    todos = pd.concat(rechazados) if rechazados else pd.DataFrame()
    todos.reindex(columns=columnas).to_csv(salida / "rechazados.csv", index=False)
    (salida / "resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    return resumen


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m src")
    parser.add_argument("--desde", type=date.fromisoformat, default=INICIO)
    parser.add_argument("--hasta", type=date.fromisoformat, default=date.today() - timedelta(days=1))
    args = parser.parse_args()
    if args.hasta < args.desde:
        parser.error("--hasta no puede ser anterior a --desde")
    try:
        resumen = ejecutar(args.desde, args.hasta, SALIDA)
    except ErrorFuente as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"Periodo {resumen['desde']} a {resumen['hasta']} (REE actualizado el {resumen['actualizado_ree']})")
    for fuente in ("demanda", "temperatura"):
        c = resumen[fuente]
        print(f"{fuente}: {c['leidos']} leídos, {c['aceptados']} aceptados, "
              f"{c['rechazados']} rechazados, {len(c['faltan'])} días sin dato")
    return 0


if __name__ == "__main__":
    sys.exit(main())
