"""Temperatura media diaria de varias ciudades (Open-Meteo)."""
from datetime import date

import requests

from src.config import CIUDADES
from src.ree import ErrorFuente

URL = "https://archive-api.open-meteo.com/v1/archive"


def leer_temperaturas(respuesta: list[dict]) -> list[dict]:
    """Media de las ciudades por día. Si falta alguna, ese día queda sin valor."""
    try:
        if len(respuesta) != len(CIUDADES):
            raise ErrorFuente("Open-Meteo: no han llegado todas las ciudades")
        fechas = respuesta[0]["daily"]["time"]
        series = [ciudad["daily"]["temperature_2m_mean"] for ciudad in respuesta]
        filas = []
        for fecha, valores in zip(fechas, zip(*series, strict=True), strict=True):
            media = None if None in valores else round(sum(valores) / len(valores), 2)
            filas.append({"fecha": fecha, "temperatura_c": media})
        return filas
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ErrorFuente(f"Open-Meteo: respuesta con un formato inesperado ({error!r})") from error


def descargar_temperaturas(inicio: date, fin: date, get=requests.get) -> list[dict]:
    """Pide todas las ciudades en una sola petición."""
    parametros = {
        "latitude": ",".join(str(lat) for lat, _ in CIUDADES.values()),
        "longitude": ",".join(str(lon) for _, lon in CIUDADES.values()),
        "start_date": str(inicio),
        "end_date": str(fin),
        "daily": "temperature_2m_mean",
        "timezone": "Europe/Madrid",
    }
    try:
        respuesta = get(URL, params=parametros, timeout=60)
        if respuesta.status_code != 200:
            raise ErrorFuente(f"Open-Meteo: error HTTP {respuesta.status_code}")
        return leer_temperaturas(respuesta.json())
    except (requests.RequestException, ValueError) as error:
        raise ErrorFuente(f"Open-Meteo: no se pudo descargar ({error})") from error
