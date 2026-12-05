# AGENTS.md — EcoRecicla AQP (reglas para asistentes y agentes de código)

## Contexto
Monolito modular en Python (`ADR-001`, `ADR-008`, `ADR-010`, `ADR-011`).
Módulos de dominio en `src/`: `src/solicitudes`, `src/rutas` y `src/puntos`.
Contratos de arquitectura verificados por `.importlinter`:
- `FF-01`: el dominio (`src.solicitudes.modelos`, `src.solicitudes.estados`, `src.puntos.reglas`) no importa adaptadores, externos ni `ia`.
- `FF-02`: `src.puntos` no importa `src.solicitudes`.
Además, las fitness functions de rendimiento y disponibilidad viven en `tests/test_fitness.py`.
Cada historia de usuario tiene `specs/<hu>/spec.md`, `plan.md` y `tasks.md`: léelos completos antes de escribir código.

## Forma de trabajo
1. Una tarea de `tasks.md` a la vez. Primero la prueba en rojo (debe fallar), luego el código mínimo para que pase en verde.
2. Reutiliza clases y funciones existentes antes de crear nuevas:
   - `CuentaPuntos` en `src/puntos/cuenta.py` (regla de idempotencia ante acreditación duplicada, `ISSUE-01` / `ADR-007`).
   - `fabrica_estandar()` y `ReglasDistrito` en `src/puntos/` (`ADR-008`).
   - `planificar_ruta()` en `src/rutas/planificador.py`.
3. Respeta las fronteras de `.importlinter` y no degrades las métricas de `tests/test_fitness.py`.
4. Explica en el resumen qué cambiaste, por qué y cómo lo verificaste.

## Compuertas de calidad (todas deben pasar)
- `python calidad/verificar.py <modulo>`: dependencias aprobadas, pruebas, cobertura ≥ 85 %, `ruff`, `bandit`, `radon` (máx. B) y detección de secretos.
- `lint-imports`: contratos `FF-01` y `FF-02` sin violaciones (`2 kept, 0 broken`).
- `python -m pytest -q`: suite completa del proyecto sin fallos.

## Prohibido
- Agregar dependencias que no estén en `calidad/dependencias_aprobadas.txt`.
- Romper las fronteras entre módulos definidas en `.importlinter`.
- Modificar pruebas existentes para hacerlas pasar, o usar `shell=True`, `eval`, `exec` o `pickle` con datos externos.
- Incluir claves, tokens o datos personales reales (DNI, teléfonos o direcciones reales) en código, pruebas o prompts.
