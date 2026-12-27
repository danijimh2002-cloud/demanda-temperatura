"""Fechas."""
from datetime import date, timedelta


def trocear(inicio: date, fin: date, dias: int = 366) -> list[tuple[date, date]]:
    """Parte un periodo en tramos seguidos de `dias` días como máximo."""
    if fin < inicio:
        raise ValueError("La fecha final es anterior a la inicial")
    tramos = []
    while inicio <= fin:
        corte = min(inicio + timedelta(days=dias - 1), fin)
        tramos.append((inicio, corte))
        inicio = corte + timedelta(days=1)
    return tramos
