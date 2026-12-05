"""Cálculo de puntos mensuales de un vecino reutilizando CuentaPuntos (HU-12)."""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date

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


def calcular_puntos_mes(
    entregas: Iterable[EntregaPuntos],
    vecino_id: str,
    anio: int,
    mes: int,
) -> ResumenMensualPuntos:
    """Calcula el total mensual de puntos acreditados para un vecino."""
    _validar_parametros(vecino_id, anio, mes)
    raise NotImplementedError("Cálculo mensual pendiente de implementar en T3")
