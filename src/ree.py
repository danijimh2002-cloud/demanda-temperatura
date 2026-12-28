"""Demanda eléctrica diaria de Red Eléctrica (REData)."""
from datetime import date

import requests

from src.fechas import trocear

URL = "https://apidatos.ree.es/es/datos/demanda/evolucion"


class ErrorFuente(Exception):
    """Una fuente de datos no ha respondido como se esperaba."""


def leer_demanda(respuesta: dict) -> tuple[list[dict], date]:
    """De la respuesta saca las filas y la fecha de última actualización."""
    try:
        datos = respuesta["included"][0]["attributes"]
        # Los 10 primeros caracteres son el día en hora de España
        filas = [{"fecha": v["datetime"][:10], "demanda_mwh": v["value"]} for v in datos["values"]]
        return filas, date.fromisoformat(datos["last-update"][:10])
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ErrorFuente(f"REE: respuesta con un formato inesperado ({error!r})") from error


def _sin_datos(respuesta) -> bool:
    """REE contesta 502 cuando el tramo pedido aún no tiene datos."""
    if respuesta.status_code != 502:
        return False
    try:
        return respuesta.json()["errors"][0]["description"].startswith("No hay datos")
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        return False


def _pedir(desde: date, hasta: date, get) -> tuple[list[dict], date] | None:
    """Una petición. Devuelve None si ese tramo aún no tiene datos."""
    parametros = {"start_date": f"{desde}T00:00", "end_date": f"{hasta}T23:59", "time_trunc": "day"}
    try:
        respuesta = get(URL, params=parametros, timeout=60)
        if _sin_datos(respuesta):
            return None
        if respuesta.status_code != 200:
            raise ErrorFuente(f"REE: error HTTP {respuesta.status_code}")
        filas, actualizado = leer_demanda(respuesta.json())
    except (requests.RequestException, ValueError) as error:
        raise ErrorFuente(f"REE: no se pudo descargar ({error})") from error
    # REE a veces devuelve días de más: se quedan solo los pedidos
    return [f for f in filas if str(desde) <= f["fecha"] <= str(hasta)], actualizado


def descargar_demanda(inicio: date, fin: date, get=requests.get) -> tuple[list[dict], date]:
    """Descarga el periodo por tramos de 366 días como máximo."""
    filas = []
    for desde, hasta in trocear(inicio, fin):
        tramo = _pedir(desde, hasta, get)
        if tramo:
            filas += tramo[0]
    if not filas:
        raise ErrorFuente("REE: no hay datos en el periodo pedido")
    # La fecha de actualización de un periodo largo no es la de su último día: se pide aparte
    ultimo = date.fromisoformat(max(f["fecha"] for f in filas))
    dia = _pedir(ultimo, ultimo, get)
    if not dia:
        raise ErrorFuente("REE: no se pudo confirmar la fecha de actualización")
    return filas, dia[1]
