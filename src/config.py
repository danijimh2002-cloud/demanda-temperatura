"""Valores fijos del proyecto."""
from datetime import date

# Ciudades cuya temperatura se promedia: (latitud, longitud)
CIUDADES = {
    "Madrid": (40.42, -3.70),
    "Barcelona": (41.39, 2.17),
    "Valencia": (39.47, -0.38),
    "Sevilla": (37.39, -5.99),
    "Bilbao": (43.26, -2.93),
}

INICIO = date(2024, 1, 1)

# Rangos plausibles: fuera de ellos, el dato se rechaza
RANGO_DEMANDA = (300_000, 1_200_000)
RANGO_TEMPERATURA = (-20, 45)
