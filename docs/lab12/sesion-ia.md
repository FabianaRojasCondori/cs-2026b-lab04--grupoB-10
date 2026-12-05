# Sesión de desarrollo asistido por IA — Lab 12 (Parte A: E1, E2 y E3)

- **Proyecto:** EcoRecicla AQP (`FabianaRojasCondori/cs-2026b-lab04--grupoB-10`)
- **Historia:** `HU-12 · Calcular los puntos de un usuario en el mes`
- **Rama:** `feature-lab12-ia-andres` (base `main`: `bdfaa5b`)
- **Integrante:** Andrés Raúl Ore Soto (Parte A: E1, E2 y E3)
- **Asistente:** Antigravity (Gemini, modo agente)

---

## Registro de prompts, respuestas y decisiones

| Paso / Tarea | Prompt resumido | Resumen de la respuesta de la IA | Decisión del equipo y motivo |
| --- | --- | --- | --- |
| **E1** · Contexto y compuertas | «Copia y adapta `AGENTS.md`, `pyproject.toml`, `calidad/` y `.github/workflows/calidad.yml` a EcoRecicla AQP; ejecuta `verificar.py` sobre los módulos actuales de `src/` sin alterar el código heredado.» | Generó `AGENTS.md`, `CLAUDE.md`, `pyproject.toml`, `calidad/` y `calidad.yml`. Al probar `verificar.py` en Windows sobre `src/`, se detectaron 4 ajustes necesarios: ignorar importaciones relativas (`level > 0`), comparar cobertura por ruta POSIX completa (`as_posix()`), crear `trazas/` automáticamente e invocar `ruff`/`bandit`/`radon` vía `sys.executable -m`. | **Corregida.** Se aplicaron los 4 ajustes técnicos en `calidad/verificar.py` y se documentó la línea base real en `docs/lab12/e1-linea-base.md` (8/10 módulos en 7/7; `src.solicitudes.servicio` en 6/7 por Ruff; `src.solicitudes.generador_docstrings` en 5/7 por `ast`/`prompts` y Radon `CC=12`). |
| **E2** · Especificación, plan y tareas | «Redacta un borrador de `specs/hu-12/spec.md`, `plan.md` y `tasks.md` para HU-12 (Caso 10: calcular los puntos de un usuario en el mes, escenario obligatorio de acreditación duplicada de la misma entrega).» | Propuso 6 escenarios Gherkin (cálculo mensual, reintento duplicado reutilizando `CuentaPuntos`, exclusión de estados no acreditados, vecino sin entregas, parámetros inválidos y entregas malformadas), `plan.md` sobre `src/puntos/mensual.py` respetando `FF-02` y `tasks.md` con 5 tareas (`T1`–`T5`). | **Corregida.** Se precisó en `spec.md` el rechazo explícito de booleanos en `anio`/`mes`/`puntos` (porque en Python `bool` hereda de `int`), la sección `Fuera de alcance` y la separación de `_validar_entrega` en `plan.md` para no exceder grado B en Radon. |
| **E3 · T1** · Pruebas en ROJO y prompt del equipo | «Lee `AGENTS.md` y `specs/hu-12/*`. Implementa SOLO `T1`: crea los prompts `.github/prompts/implementar-tarea.prompt.md` y `.claude/commands/implementar-tarea.md`, escribe `tests/test_puntos_mes.py` y verifica que FALLA antes de escribir código.» | Creó los prompts reutilizables adaptados a EcoRecicla AQP y 10 funciones de prueba (23 casos parametrizados) usando `importlib.import_module(os.environ.get("MODULO", "src.puntos.mensual"))` y `_EntregaFallback`. | **Aceptada.** `pytest -q tests/test_puntos_mes.py` falló en recolección (`ModuleNotFoundError: No module named 'src.puntos.mensual'`) y `ruff check tests/test_puntos_mes.py` pasó con 0 hallazgos, evitando tener que editar las pruebas después. |
| **E3 · T2** · Modelo y validación | «Implementa SOLO `T2`: crea `src/puntos/mensual.py` con `EntregaPuntos`, `ResumenMensualPuntos` y `_validar_parametros`, sin tocar `tests/test_puntos_mes.py`.» | Implementó las `dataclass(frozen=True)`, la constante `ESTADO_ACREDITADO`, `_validar_parametros` (rechazando vacíos, booleanos y rangos inválidos) y el esqueleto de `calcular_puntos_mes` con `NotImplementedError`. | **Aceptada.** Pasaron los 12 casos de validación de parámetros y fallaron los 11 casos funcionales (`11 failed, 12 passed in 0.15s`), confirmando avance incremental sin tocar `tests/`. |
| **E3 · T3** · Lógica reutilizando `CuentaPuntos` | «Implementa SOLO `T3`: completa `_es_entrega_del_periodo`, `_validar_entrega` y `calcular_puntos_mes` reutilizando `CuentaPuntos.acreditar()`.» | Implementó el filtrado inmutable por vecino/año/mes/estado, orden determinista por `(fecha, entrega_id)`, normalización de `entrega_id` y acreditación mediante `CuentaPuntos(vecino_limpio).acreditar(eid, entrega.puntos)` contando `duplicados_omitidos`. | **Aceptada.** Los 23 casos de `tests/test_puntos_mes.py` pasaron en verde (`23 passed in 0.05s`), la suite completa pasó (`113 passed in 0.37s`) y `lint-imports` mantuvo `2 kept, 0 broken`. |
| **E3 · T4** · Compuertas y CI | «Implementa SOLO `T4`: ejecuta `calidad/verificar.py src.puntos.mensual`, actualiza `.github/workflows/calidad.yml` y registra la sesión.» | Ejecutó las 7 compuertas obteniendo `7/7 compuertas aprobadas` (`100 %` cobertura, 0 Ruff, 0 Bandit, Radon máx. B con `CC=9`, 0 secretos) y actualizó `calidad.yml` para apuntar a `src.puntos.mensual`. | **Aceptada.** Ninguna prueba fue modificada tras `T1`, como verifica `git log --stat tests/test_puntos_mes.py`. |

---

## Evidencias reales de ejecución

### 1. T1 — Pruebas en ROJO (antes del código)

```text
$ .\.venv\Scripts\python.exe -m pytest -q tests/test_puntos_mes.py
=================================== ERRORS ====================================
__________________ ERROR collecting tests/test_puntos_mes.py __________________
E   ModuleNotFoundError: No module named 'src.puntos.mensual'
=========================== short test summary info ===========================
ERROR tests/test_puntos_mes.py
1 error in 0.17s
```

### 2. T2 — Progreso parcial (validación en verde, cálculo pendiente)

```text
$ .\.venv\Scripts\python.exe -m pytest -q tests/test_puntos_mes.py
FFFFF............FFFFFF                                                  [100%]
11 failed, 12 passed in 0.15s
```

### 3. T3 — Pruebas en VERDE y contratos de arquitectura

```text
$ .\.venv\Scripts\python.exe -m pytest -q tests/test_puntos_mes.py
.......................                                                  [100%]
23 passed in 0.05s

$ .\.venv\Scripts\python.exe -m pytest -q
........................................................................ [ 63%]
.........................................                                [100%]
113 passed in 0.37s

$ .\.venv\Scripts\lint-imports.exe
FF-01 El dominio no importa adaptadores ni SDKs externos (ADR-005) KEPT
FF-02 El módulo de puntos no depende del módulo de solicitudes KEPT
Contracts: 2 kept, 0 broken.
```

### 4. T4 — Compuertas de calidad (`calidad/verificar.py`) y Radon

```text
$ .\.venv\Scripts\python.exe calidad/verificar.py src.puntos.mensual

Compuertas de calidad · src.puntos.mensual
  [PASA] Dependencias aprobadas   4 importaciones aprobadas
  [PASA] Pruebas (HU-12)          23 pasan, 0 fallan
  [PASA] Cobertura                100 % (mínimo 85 %)
  [PASA] Ruff (estilo y errores)  0 hallazgo(s)
  [PASA] Bandit (seguridad)       sin hallazgos
  [PASA] Radon (complejidad)      máximo B (CC=9)
  [PASA] Secretos en el código    0 posible(s) secreto(s)
  Resultado: 7/7 compuertas aprobadas

$ .\.venv\Scripts\python.exe -m radon cc -s src/puntos/mensual.py
src/puntos/mensual.py
    F 35:0 _validar_parametros - B (9)
    F 66:0 calcular_puntos_mes - B (6)
    F 46:0 _es_entrega_del_periodo - A (5)
    F 57:0 _validar_entrega - A (5)
    C 12:0 EntregaPuntos - A (1)
    C 23:0 ResumenMensualPuntos - A (1)
```

---

## Lista de verificación del checkpoint (Parte A)

- [x] **Las pruebas existían antes del código:** `tests/test_puntos_mes.py` se creó y confirmó en rojo en el commit `17e71f7` (`E3 T1`), antes de crear `src/puntos/mensual.py` en `9041ee0` (`E3 T2`).
- [x] **Ninguna prueba fue modificada para pasar:** `git log --stat tests/test_puntos_mes.py` muestra un único commit (`17e71f7`).
- [x] **Las compuertas se ejecutaron:** `python calidad/verificar.py src.puntos.mensual` aprobó `7/7` compuertas (`100 %` cobertura) y `lint-imports` mantuvo `2 kept, 0 broken`.
