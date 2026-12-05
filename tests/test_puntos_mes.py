"""Pruebas TDD de HU-12: cálculo de puntos mensuales sin acreditación duplicada."""
from dataclasses import dataclass
from datetime import date
import importlib
import os
import pytest

mod = importlib.import_module(os.environ.get("MODULO", "src.puntos.mensual"))


@dataclass(frozen=True)
class _EntregaFallback:
    entrega_id: str
    vecino_id: str
    fecha: date
    puntos: int
    estado: str = "PuntosAcreditados"


Entrega = getattr(mod, "EntregaPuntos", _EntregaFallback)

ENTREGAS_DEMO = [
    Entrega("sol-002", "vecino-7", date(2026, 11, 12), 15),
    Entrega("sol-001", "vecino-7", date(2026, 11, 5), 20),
    Entrega("sol-003", "vecino-7", date(2026, 10, 28), 30),
    Entrega("sol-004", "vecino-8", date(2026, 11, 10), 40),
    Entrega("sol-005", "vecino-7", date(2026, 11, 18), 25, estado="Cancelada"),
]


def test_calculo_mensual_suma_entregas_acreditadas_y_ordena():
    resumen = mod.calcular_puntos_mes(ENTREGAS_DEMO, "vecino-7", 2026, 11)
    assert resumen.vecino_id == "vecino-7"
    assert resumen.anio == 2026
    assert resumen.mes == 11
    assert resumen.total_puntos == 35
    assert resumen.cantidad_entregas == 2
    assert resumen.duplicados_omitidos == 0
    assert [e.entrega_id for e in resumen.entregas] == ["sol-001", "sol-002"]


def test_acreditacion_duplicada_misma_entrega_no_suma_dos_veces():
    entregas = [
        Entrega("sol-001", "vecino-7", date(2026, 11, 5), 20),
        Entrega("sol-001", "vecino-7", date(2026, 11, 5), 20),
        Entrega("sol-002", "vecino-7", date(2026, 11, 12), 15),
    ]
    resumen = mod.calcular_puntos_mes(entregas, "vecino-7", 2026, 11)
    assert resumen.total_puntos == 35
    assert resumen.cantidad_entregas == 2
    assert resumen.duplicados_omitidos == 1
    assert [e.entrega_id for e in resumen.entregas] == ["sol-001", "sol-002"]


def test_duplicado_con_espacios_o_monto_alterado_se_ignora():
    entregas = [
        Entrega("sol-001", "vecino-7", date(2026, 11, 5), 20),
        Entrega(" sol-001 ", "vecino-7", date(2026, 11, 6), 999),
    ]
    resumen = mod.calcular_puntos_mes(entregas, "vecino-7", 2026, 11)
    assert resumen.total_puntos == 20
    assert resumen.cantidad_entregas == 1
    assert resumen.duplicados_omitidos == 1


def test_duplicado_conserva_primer_registro_de_entrada_aunque_fecha_sea_posterior():
    entregas = [
        Entrega("sol-001", "vecino-7", date(2026, 11, 12), 20),
        Entrega("sol-001", "vecino-7", date(2026, 11, 5), 999),
    ]
    resumen = mod.calcular_puntos_mes(entregas, "vecino-7", 2026, 11)
    assert resumen.total_puntos == 20
    assert resumen.cantidad_entregas == 1
    assert resumen.duplicados_omitidos == 1


def test_excluye_estados_no_acreditados():
    entregas = [
        Entrega("sol-10", "vecino-7", date(2026, 11, 2), 10, estado="Pendiente"),
        Entrega("sol-11", "vecino-7", date(2026, 11, 3), 10, estado="Asignada"),
        Entrega("sol-12", "vecino-7", date(2026, 11, 4), 10, estado="Recogida"),
        Entrega("sol-13", "vecino-7", date(2026, 11, 5), 10, estado="Pesada"),
        Entrega("sol-14", "vecino-7", date(2026, 11, 6), 10, estado="Cancelada"),
        Entrega("sol-15", "vecino-7", date(2026, 11, 7), 12, estado="PuntosAcreditados"),
    ]
    resumen = mod.calcular_puntos_mes(entregas, "vecino-7", 2026, 11)
    assert resumen.total_puntos == 12
    assert resumen.cantidad_entregas == 1
    assert [e.entrega_id for e in resumen.entregas] == ["sol-15"]


def test_vecino_sin_entregas_en_el_mes_devuelve_cero():
    resumen = mod.calcular_puntos_mes(ENTREGAS_DEMO, "vecino-9", 2026, 11)
    assert resumen.total_puntos == 0
    assert resumen.cantidad_entregas == 0
    assert resumen.duplicados_omitidos == 0
    assert resumen.entregas == ()


@pytest.mark.parametrize("mes", [0, 13, -1, True, "11"])
def test_mes_invalido_lanza_value_error(mes):
    with pytest.raises(ValueError, match="mes"):
        mod.calcular_puntos_mes(ENTREGAS_DEMO, "vecino-7", 2026, mes)


@pytest.mark.parametrize("anio", [1999, 2101, False, "2026"])
def test_anio_invalido_lanza_value_error(anio):
    with pytest.raises(ValueError, match="año"):
        mod.calcular_puntos_mes(ENTREGAS_DEMO, "vecino-7", anio, 11)


@pytest.mark.parametrize("vecino_id", ["", "   ", None])
def test_vecino_invalido_lanza_value_error(vecino_id):
    with pytest.raises(ValueError, match="vecino"):
        mod.calcular_puntos_mes(ENTREGAS_DEMO, vecino_id, 2026, 11)


@pytest.mark.parametrize(
    "entrega_id,puntos",
    [("", 10), ("   ", 10), ("sol-x", 0), ("sol-x", -5), ("sol-x", True)],
)
def test_entrega_invalida_lanza_value_error(entrega_id, puntos):
    entregas = [Entrega(entrega_id, "vecino-7", date(2026, 11, 5), puntos)]
    with pytest.raises(ValueError):
        mod.calcular_puntos_mes(entregas, "vecino-7", 2026, 11)


def test_no_muta_lista_de_entrada():
    original = list(ENTREGAS_DEMO)
    copia = list(original)
    mod.calcular_puntos_mes(original, "vecino-7", 2026, 11)
    assert original == copia
