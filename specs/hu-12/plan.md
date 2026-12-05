# Plan técnico · HU-12

- **Módulo nuevo:** `src/puntos/mensual.py`, dentro del módulo `puntos` (`ADR-001` y `.importlinter` `FF-02`: no importa `src.solicitudes` ni adaptadores externos).
- **Reutilización del dominio:** importar `CuentaPuntos` de `src.puntos.cuenta` y delegar en `cuenta.acreditar(entrega_id, puntos)` la validación de puntos positivos y la idempotencia ante `entrega_id` duplicado (`ISSUE-01` / `ADR-007`).
- **Qué no hacer:** no importar `src.solicitudes`, no duplicar la lógica de deduplicación de saldo fuera de `CuentaPuntos`, no modificar `src/puntos/cuenta.py` ni pruebas existentes, y no agregar dependencias externas.
- **Contratos públicos en `src/puntos/mensual.py`:**
  - `ESTADO_ACREDITADO = "PuntosAcreditados"`
  - `@dataclass(frozen=True) class EntregaPuntos(entrega_id: str, vecino_id: str, fecha: date, puntos: int, estado: str = ESTADO_ACREDITADO)`
  - `@dataclass(frozen=True) class ResumenMensualPuntos(vecino_id: str, anio: int, mes: int, total_puntos: int, cantidad_entregas: int, duplicados_omitidos: int, entregas: tuple[EntregaPuntos, ...])`
  - `_validar_parametros(vecino_id: str, anio: int, mes: int) -> str`
  - `_es_entrega_del_periodo(entrega: EntregaPuntos, vecino_id: str, anio: int, mes: int) -> bool`
  - `_validar_entrega(entrega: EntregaPuntos) -> str`
  - `calcular_puntos_mes(entregas: Iterable[EntregaPuntos], vecino_id: str, anio: int, mes: int) -> ResumenMensualPuntos`
- **Calidad objetivo:** complejidad ciclomática máxima grado A/B en Radon (`CC <= 6`), cobertura ≥ 85 % (meta 100 %), 0 hallazgos en Ruff y Bandit, y 2/2 contratos en `lint-imports`.
