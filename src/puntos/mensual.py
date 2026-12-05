"""Cálculo de puntos mensuales de un vecino reutilizando CuentaPuntos (HU-12)."""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

from src.puntos.cuenta import CuentaPuntos

ESTADO_ACREDITADO = "PuntosAcreditados"


@dataclass(frozen=True)
class EntregaPuntos:
    """Representa una entrega de reciclaje asociada a un vecino y una fecha."""

    entrega_id: str
    vecino_id: str
    fecha: date
    puntos: int
    estado: str = ESTADO_ACREDITADO


@dataclass(frozen=True)
class ResumenMensualPuntos:
    """Resumen mensual consolidado sin doble conteo de entregas."""

    vecino_id: str
    anio: int
    mes: int
    total_puntos: int
    cantidad_entregas: int
    duplicados_omitidos: int
    entregas: tuple[EntregaPuntos, ...]


def _validar_parametros(vecino_id: str, anio: int, mes: int) -> str:
    """Valida el identificador del vecino y el periodo año-mes."""
    if not isinstance(vecino_id, str) or not vecino_id.strip():
        raise ValueError("El identificador de vecino es obligatorio")
    if isinstance(anio, bool) or not isinstance(anio, int) or not 2000 <= anio <= 2100:
        raise ValueError("El año debe ser un entero entre 2000 y 2100")
    if isinstance(mes, bool) or not isinstance(mes, int) or not 1 <= mes <= 12:
        raise ValueError("El mes debe ser un entero entre 1 y 12")
    return vecino_id.strip()


def _es_entrega_del_periodo(entrega: EntregaPuntos, vecino_id: str, anio: int, mes: int) -> bool:
    """Indica si la entrega acreditada pertenece al vecino y mes solicitados."""
    return (
        isinstance(entrega.vecino_id, str)
        and entrega.vecino_id.strip() == vecino_id
        and entrega.estado == ESTADO_ACREDITADO
        and entrega.fecha.year == anio
        and entrega.fecha.month == mes
    )


def _validar_entrega(entrega: EntregaPuntos) -> str:
    """Valida los campos obligatorios de una entrega y normaliza su identificador."""
    if not isinstance(entrega.entrega_id, str) or not entrega.entrega_id.strip():
        raise ValueError("El identificador de entrega es obligatorio")
    if isinstance(entrega.puntos, bool) or not isinstance(entrega.puntos, int):
        raise ValueError("Los puntos deben ser un entero positivo")
    return entrega.entrega_id.strip()


def calcular_puntos_mes(
    entregas: Iterable[EntregaPuntos],
    vecino_id: str,
    anio: int,
    mes: int,
) -> ResumenMensualPuntos:
    """Calcula el total mensual de puntos acreditados reutilizando CuentaPuntos."""
    vecino_limpio = _validar_parametros(vecino_id, anio, mes)
    cuenta = CuentaPuntos(vecino_limpio)
    candidatas = [e for e in entregas if _es_entrega_del_periodo(e, vecino_limpio, anio, mes)]
    ordenadas = sorted(
        candidatas,
        key=lambda e: (e.fecha, e.entrega_id.strip() if isinstance(e.entrega_id, str) else ""),
    )

    acreditadas = []
    duplicados = 0
    for entrega in ordenadas:
        eid = _validar_entrega(entrega)
        previos = len(cuenta.movimientos)
        cuenta.acreditar(eid, entrega.puntos)
        if len(cuenta.movimientos) == previos:
            duplicados += 1
        else:
            acreditadas.append(entrega)

    return ResumenMensualPuntos(
        vecino_id=vecino_limpio,
        anio=anio,
        mes=mes,
        total_puntos=cuenta.saldo,
        cantidad_entregas=len(acreditadas),
        duplicados_omitidos=duplicados,
        entregas=tuple(acreditadas),
    )
