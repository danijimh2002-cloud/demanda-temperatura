from datetime import date

import pytest

from src.ree import ErrorFuente, descargar_demanda, leer_demanda


def respuesta(valores, actualizado="2026-04-01T11:00:00.000+02:00"):
    return {"included": [{"attributes": {
        "last-update": actualizado,
        "values": [{"datetime": f, "value": v} for f, v in valores],
    }}]}


class Falsa:
    def __init__(self, estado, cuerpo):
        self.status_code = estado
        self.cuerpo = cuerpo

    def json(self):
        return self.cuerpo


def sin_datos():
    return Falsa(502, {"errors": [{"description": "No hay datos para los filtros seleccionados."}]})


def get_en_orden(*respuestas):
    cola = list(respuestas)
    return lambda url, **_: cola.pop(0)


def test_lee_filas_y_fecha_de_actualizacion():
    filas, actualizado = leer_demanda(respuesta([("2026-03-29T00:00:00.000+01:00", 10.0),
                                                 ("2026-03-30T00:00:00.000+02:00", 20.0)]))
    assert [f["fecha"] for f in filas] == ["2026-03-29", "2026-03-30"]
    assert actualizado == date(2026, 4, 1)


def test_tramo_sin_datos_no_rompe():
    buena = Falsa(200, respuesta([("2025-01-01T00:00:00.000+01:00", 1.0),
                                  ("2025-01-02T00:00:00.000+01:00", 2.0)]))
    filas, _ = descargar_demanda(date(2025, 1, 1), date(2026, 1, 5), get=get_en_orden(buena, sin_datos(), buena))
    assert len(filas) == 2


def test_otro_error_lanza_ErrorFuente():
    with pytest.raises(ErrorFuente):
        descargar_demanda(date(2025, 1, 1), date(2025, 1, 5), get=get_en_orden(Falsa(500, {})))


def test_todo_sin_datos_lanza_ErrorFuente():
    with pytest.raises(ErrorFuente):
        descargar_demanda(date(2026, 12, 25), date(2026, 12, 26), get=get_en_orden(sin_datos()))


def test_descarta_los_dias_fuera_del_periodo_pedido():
    de_mas = Falsa(200, respuesta([("2025-01-01T00:00:00.000+01:00", 1.0),
                                   ("2025-01-02T00:00:00.000+01:00", 2.0)]))
    filas, _ = descargar_demanda(date(2025, 1, 1), date(2025, 1, 1), get=get_en_orden(de_mas, de_mas))
    assert [f["fecha"] for f in filas] == ["2025-01-01"]


def test_la_actualizacion_es_la_del_ultimo_dia_publicado():
    largo = Falsa(200, respuesta([("2026-12-23T00:00:00.000+01:00", 1.0)], actualizado="2026-12-09T09:00:00.000+01:00"))
    dia = Falsa(200, respuesta([("2026-12-23T00:00:00.000+01:00", 1.0)], actualizado="2026-12-23T11:00:00.000+01:00"))
    _, actualizado = descargar_demanda(date(2026, 12, 1), date(2026, 12, 26), get=get_en_orden(largo, dia))
    assert actualizado == date(2026, 12, 23)
