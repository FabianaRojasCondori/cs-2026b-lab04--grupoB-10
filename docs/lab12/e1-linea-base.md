# E1 · Línea base de compuertas de calidad (EcoRecicla AQP)

Ejecución inicial de `python calidad/verificar.py <modulo>` sobre los módulos actuales de `src/` antes de iniciar HU-12 (sin modificar el código heredado, conforme a la guía del Lab 12).

## Resumen por módulo

| Módulo | Compuertas | Estado | Fallos detectados |
| --- | --- | --- | --- |
| `src.puntos.cuenta` | 7/7 | PASA | — |
| `src.puntos.reglas` | 7/7 | PASA | — |
| `src.puntos.distritos` | 7/7 | PASA | — |
| `src.puntos.servicio` | 7/7 | PASA | — |
| `src.rutas.planificador` | 7/7 | PASA | — |
| `src.solicitudes.modelos` | 7/7 | PASA | — |
| `src.solicitudes.estados` | 7/7 | PASA | — |
| `src.solicitudes.servicio` | 6/7 | FALLA | Ruff: 2 hallazgos de estilo/importaciones no usadas (`Vecino`, `ItemMaterial`) |
| `src.solicitudes.ia` | 7/7 | PASA | — |
| `src.solicitudes.generador_docstrings` | 5/7 | FALLA | Dependencias no aprobadas (`ast`, `prompts`); Radon: máximo C (`CC=12`) |

## Salidas destacadas

```text
Compuertas de calidad · src.puntos.cuenta
  [PASA] Dependencias aprobadas   0 importaciones aprobadas
  [PASA] Pruebas (proyecto)       90 pasan, 0 fallan
  [PASA] Cobertura                93 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)  0 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [PASA] Radon (complejidad)      máximo A (CC=3)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  Resultado: 7/7 compuertas aprobadas

Compuertas de calidad · src.solicitudes.servicio
  [PASA] Dependencias aprobadas   0 importaciones aprobadas
  [PASA] Pruebas (proyecto)       90 pasan, 0 fallan
  [PASA] Cobertura                100 % (mínimo 85 %)
  [FALLA] Ruff (estilo y errores)  2 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [PASA] Radon (complejidad)      máximo B (CC=6)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  Resultado: 6/7 compuertas aprobadas

Compuertas de calidad · src.solicitudes.generador_docstrings
  [FALLA] Dependencias aprobadas   no aprobadas: ast, prompts
  [PASA] Pruebas (proyecto)       90 pasan, 0 fallan
  [PASA] Cobertura                87 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)  0 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [FALLA] Radon (complejidad)      máximo C (CC=12)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  Resultado: 5/7 compuertas aprobadas
```

## Contratos de arquitectura (`.importlinter`)

```text
FF-01 El dominio no importa adaptadores ni SDKs externos (ADR-005) KEPT
FF-02 El módulo de puntos no depende del módulo de solicitudes KEPT
Contracts: 2 kept, 0 broken.
```
