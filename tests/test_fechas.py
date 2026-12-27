from datetime import date, timedelta

import pytest

from src.fechas import trocear


def test_rango_corto_es_un_tramo():
    assert trocear(date(2024, 1, 1), date(2024, 1, 31)) == [(date(2024, 1, 1), date(2024, 1, 31))]


def test_rango_largo_sin_huecos_ni_solapes():
    tramos = trocear(date(2024, 1, 1), date(2026, 12, 26))
    assert all((b - a).days < 366 for a, b in tramos)
    assert all(tramos[i + 1][0] == tramos[i][1] + timedelta(days=1) for i in range(len(tramos) - 1))
    assert (tramos[0][0], tramos[-1][1]) == (date(2024, 1, 1), date(2026, 12, 26))


def test_fin_anterior_al_inicio():
    with pytest.raises(ValueError):
        trocear(date(2024, 2, 1), date(2024, 1, 1))
