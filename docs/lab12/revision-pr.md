# E4 · Revisión del Pull Request #26 (`HU-12`)

- **Proyecto:** EcoRecicla AQP (`FabianaRojasCondori/cs-2026b-lab04--grupoB-10`)
- **Pull Request:** `#26` (`feature-lab12-ia-andres` → `main`)
- **Autora de la revisión humana:** Fabiana Rojas Condori
- **Asistente usado para revisión automática:** GitHub Copilot (VS Code)

## Lista de verificación aplicada (`calidad/revision_pr.md`)
- [x] El cambio implementa SOLO la tarea pedida y coincide con `specs/hu-12/spec.md` (criterios de aceptación).
- [x] Las pruebas se escribieron antes (`17e71f7`) y fallaban; ninguna prueba existente fue modificada para hacerla pasar.
- [x] Reutiliza funciones y entidades del proyecto (`CuentaPuntos` en `src/puntos/cuenta.py`) en lugar de duplicar reglas de negocio.
- [x] Respeta las fronteras de `.importlinter` (`FF-01` y `FF-02`: `2 kept, 0 broken`).
- [x] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt`.
- [x] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos o datos personales reales.
- [x] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [x] Compuertas de calidad (`calidad/verificar.py`, `lint-imports`, `pytest`) en verde en la integración continua.
- [x] El commit o PR indica la asistencia de IA (`Asistencia-IA:`).

## Comparación: Revisión de IA vs. Revisión Humana

| Hallazgo / Aspecto | Revisión IA (GitHub Copilot) | Revisión Humana (Fabiana Rojas Condori) | Decisión y acción tomada |
| --- | --- | --- | --- |
| **Orden de deduplicación** | **Detectado (Alta):** ordenar `candidatas` por fecha antes de llamar a `CuentaPuntos.acreditar()` alteraba cuál registro se acreditaba primero si un reintento tenía fecha anterior. | **Confirmado:** contradecía el escenario Gherkin *"con el monto del primer registro"* en `specs/hu-12/spec.md`. | **Corregido:** en `src/puntos/mensual.py` se deduplica primero respetando el orden de llegada y se ordena `ordenadas` al final. |
| **Caso borde en pruebas** | **Detectado:** `tests/test_puntos_mes.py` no cubría el caso donde el primer registro en la colección tiene fecha posterior al reintento duplicado. | **Confirmado:** agregar un caso nuevo amplía la cobertura del escenario sin alterar las pruebas originales de `T1`. | **Corregido:** se añadió `test_duplicado_conserva_primer_registro_de_entrada_aunque_fecha_sea_posterior` (24 pruebas pasando). |
| **Validación `puntos <= 0` en `_validar_entrega`** | **Sugerido:** observó que `_validar_entrega()` delega implícitamente los montos `<= 0` a `CuentaPuntos.acreditar()`. | **Descartado (falso positivo de diseño):** `specs/hu-12/plan.md` y `AGENTS.md` exigen reutilizar `CuentaPuntos` y no duplicar reglas de dominio. | **Sin cambios:** se conserva la única fuente de verdad en `CuentaPuntos.acreditar()`. |
| **Fallo de herramientas (`pytest-cov` / `ruff`)** | **Reportado como fallo:** ejecutó `python` global de Windows en lugar del entorno virtual `.venv`. | **Falso positivo de entorno:** ejecutando `.\.venv\Scripts\python.exe` todas las herramientas están disponibles y pasan en verde. | **Sin cambios en código:** verificado localmente con `.venv` y en GitHub Actions. |

## Síntesis de la comparación
- **Coincidencias:** tanto la revisión automática de Copilot como la revisión humana coincidieron en el defecto funcional del orden antes de deduplicar y en la necesidad de añadir el caso borde correspondiente antes de fusionar.
- **Falsos positivos de la IA:** Copilot interpretó como defectos del repositorio errores causados por ejecutar el intérprete global de Python fuera de `.venv` y propuso duplicar la validación `puntos <= 0` que intencionalmente reside en `CuentaPuntos`.