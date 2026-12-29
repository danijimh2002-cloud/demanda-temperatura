"""Separa los datos buenos de los rechazados. No usa la red."""
from collections.abc import Iterable
from datetime import date, timedelta

import pandas as pd


def _motivo(fecha: str, valor, rango, limite, vistas: set) -> str | None:
    """Por qué se rechaza una fila, o None si vale."""
    if valor is None or pd.isna(valor):
        return "vacio"
    if not rango[0] <= valor <= rango[1]:
        return "fuera_de_rango"
    if limite and date.fromisoformat(fecha) >= limite:
        return "dia_incompleto"
    if fecha in vistas:
        return "duplicado"
    return None


def validar(filas: list[dict], columna: str, rango: tuple[float, float],
            limite: date | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (aceptadas, rechazadas); las rechazadas llevan su motivo."""
    aceptadas, rechazadas, vistas = [], [], set()
    for fila in filas:
        motivo = _motivo(fila["fecha"], fila[columna], rango, limite, vistas)
        if motivo:
            rechazadas.append({**fila, "motivo": motivo})
        else:
            aceptadas.append(fila)
            vistas.add(fila["fecha"])
    return (pd.DataFrame(aceptadas, columns=["fecha", columna]),
            pd.DataFrame(rechazadas, columns=["fecha", columna, "motivo"]))


def dias_que_faltan(fechas: Iterable[str], inicio: date, fin: date) -> list[str]:
    """Días del periodo que no aparecen en los datos."""
    presentes = set(fechas)
    todos = (str(inicio + timedelta(days=n)) for n in range((fin - inicio).days + 1))
    return [dia for dia in todos if dia not in presentes]
