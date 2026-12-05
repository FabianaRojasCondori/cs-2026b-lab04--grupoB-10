# E5 · Compuertas de calidad frente a código sin revisar y nueva compuerta

- **Proyecto:** EcoRecicla AQP (`FabianaRojasCondori/cs-2026b-lab04--grupoB-10`)
- **Módulo evaluado:** `src.puntos.mensual` vs. borrador sin revisar `borrador_ia.puntos_v0`
- **Autora:** Fabiana Rojas Condori

## 1. Defectos detectados en el borrador sin revisar ("vibe coding")
Al solicitar `calcular_puntos_mes(entregas, vecino_id, anio, mes)` mediante un prompt vago de una línea sin proporcionar `AGENTS.md` ni `specs/hu-12/spec.md`, la IA generó un borrador (`borrador_ia/puntos_v0.py`) con cinco defectos críticos:
1. **Contrato de datos incompatible:** accede a cada entrega como diccionario (`entrega["vecino_id"]`) en lugar de la entidad de dominio `EntregaPuntos` y retorna un entero (`int`) en lugar de `ResumenMensualPuntos`.
2. **Omisión de filtros de estado:** suma entregas en estado `Cancelada`, `Pendiente`, `Asignada`, `Recogida` o `Pesada` sin exigir `estado == "PuntosAcreditados"`.
3. **Regresión de seguridad e idempotencia (`ISSUE-01` / `ADR-007`):** no reutiliza `CuentaPuntos.acreditar()`, permitiendo la acreditación duplicada de una misma entrega.
4. **Ausencia de validación de entradas:** acepta `mes=13`, años fuera de `2000..2100`, booleanos (`True`/`False`) o `vecino_id` vacío sin lanzar `ValueError`.
5. **Orden no determinista:** no ordena las entregas acreditadas por `(fecha, entrega_id)`.

## 2. Comparativa de compuertas: borrador sin revisar vs. versión final

| Compuerta de calidad | Borrador sin revisar (`borrador_ia.puntos_v0`) | Versión final (`src.puntos.mensual`) |
| --- | --- | --- |
| Dependencias aprobadas | **PASA** (1 importación aprobada) | **PASA** (4 importaciones aprobadas) |
| Pruebas (HU-12) | **FALLA** (0 pasan, 24 fallan) | **PASA** (24 pasan, 0 fallan) |
| Cobertura | **FALLA** (42 %; mínimo 85 %) | **PASA** (100 %; mínimo 85 %) |
| Ruff (estilo y errores) | **PASA** (0 hallazgos) | **PASA** (0 hallazgos) |
| Bandit (seguridad) | **PASA** (sin hallazgos) | **PASA** (sin hallazgos) |
| Radon (complejidad) | **PASA** (máximo B, CC=6) | **PASA** (máximo B, CC=9) |
| Secretos en el código | **PASA** (0 posibles secretos) | **PASA** (0 posibles secretos) |
| Arquitectura (`.importlinter`) | — *(compuerta añadida en E5)* | **PASA** (contratos verificados) |
| **Resultado total** | **5/7 compuertas aprobadas** | **8/8 compuertas aprobadas** |

### Salida real sobre borrador sin revisar (`borrador_ia.puntos_v0`)
```text
$ .\.venv\Scripts\python.exe calidad/verificar.py borrador_ia.puntos_v0

Compuertas de calidad · borrador_ia.puntos_v0
  [PASA] Dependencias aprobadas   1 importaciones aprobadas
  [FALLA] Pruebas (HU-12)          0 pasan, 24 fallan
  [FALLA] Cobertura                42 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)  0 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [PASA] Radon (complejidad)      máximo B (CC=6)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  Resultado: 5/7 compuertas aprobadas
```

### Salida real sobre versión final (src.puntos.mensual) con 8 compuertas
```text
$ .\.venv\Scripts\python.exe calidad/verificar.py src.puntos.mensual

Compuertas de calidad · src.puntos.mensual
  [PASA] Dependencias aprobadas   4 importaciones aprobadas
  [PASA] Pruebas (HU-12)          24 pasan, 0 fallan
  [PASA] Cobertura                100 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)  0 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [PASA] Radon (complejidad)      máximo B (CC=9)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  [PASA] Arquitectura (.importlinter) contratos verificados
  Resultado: 8/8 compuertas aprobadas
```
## 3. Nueva compuerta incorporada (g_arquitectura)
Se incorporó en calidad/verificar.py la octava compuerta Arquitectura (.importlinter), que ejecuta importlinter.cli y valida automáticamente los contratos arquitectónicos del Lab 08 (FF-01 y FF-02), bloqueando el Pull Request si código generado con IA introduce dependencias prohibidas entre módulos (por ejemplo, importar src.solicitudes desde src.puntos).
