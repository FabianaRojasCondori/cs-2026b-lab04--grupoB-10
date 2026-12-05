# ADR-012: Política de uso de inteligencia artificial en el desarrollo de EcoRecicla AQP

- **Estado:** Aceptado
- **Fecha:** 2026-12-05
- **Autores:** Liz Velázquez, Fabiana Rojas Condori, Andrés Raúl Ore Soto (Equipo Grupo B-10)
- **Relacionado con:** `AGENTS.md`, `CLAUDE.md`, `ADR-001`, `ADR-007`, `ADR-008`, `ADR-010`, `ADR-011`

---

## 1. Contexto y problema

Durante el desarrollo de **EcoRecicla AQP**, el equipo incorporó asistentes de programación con capacidades de autocompletado, chat, revisión de Pull Requests y modo agente. Aunque la evidencia empírica propia (`docs/lab12/experimento.md`) mostró una reducción promedio del **24.5 %** en tiempo de implementación de tareas pequeñas (8.3 min con IA frente a 11.0 min manual), también demostró que el código generado sin especificación ni compuertas introduce regresiones de dominio (`borrador_ia/puntos_v0.py` falló 24/24 pruebas) y omite casos borde críticos (como valores booleanos en enteros o el orden de deduplicación).

Se requiere establecer una política formal y verificable que gobierne cómo se utilizan las herramientas de IA en el repositorio, delimitando responsabilidades humanas y controles técnicos obligatorios.

---

## 2. Decisión

### 2.1 Herramientas permitidas y modos de uso
El equipo aprueba el uso de los siguientes asistentes configurados con el contexto persistente del repositorio (`AGENTS.md` y `.github/prompts/`):
- **GitHub Copilot (plan educativo en VS Code y GitHub PR Review):** permitido para autocompletado, generación incremental de código en modo agente y primera revisión automatizada de Pull Requests.
- **Antigravity / Gemini (modo agente):** permitido para asistencia en especificaciones SDD (`spec.md`, `plan.md`, `tasks.md`), generación de pruebas unitarias TDD y refactorización guiada.

Queda prohibido utilizar herramientas de IA no aprobadas o sin soporte para archivos de contexto local (`AGENTS.md`) para generar código destinado a ramas protegidas.

### 2.2 Matriz de delegación: qué se delega y qué permanece bajo control humano

| Actividad | Rol de la IA (Permitido) | Responsabilidad Humana (Obligatoria) |
| :--- | :--- | :--- |
| **Especificación (`spec.md`, `plan.md`, `tasks.md`)** | Proponer borradores iniciales de escenarios Gherkin y descomposición de tareas. | Validar criterios de aceptación, casos borde de seguridad, fronteras de arquitectura y sección *Fuera de alcance*. |
| **Pruebas unitarias y de arquitectura (TDD)** | Generar plantillas de pruebas parametrizadas a partir de `spec.md`. | Verificar que las pruebas fallen en rojo antes de implementar y prohibir que la IA modifique pruebas existentes para forzar su paso. |
| **Implementación de código en `src/`** | Escribir la implementación mínima tarea por tarea reutilizando entidades (`CuentaPuntos`, `ReglasDistrito`). | Revisar línea por línea; **regla estricta: no se fusiona ningún código que el equipo no pueda explicar**. |
| **Revisión de Pull Requests** | Ejecutar una primera pasada automática buscando bugs lógicos o de estilo. | Realizar revisión cruzada humana completa usando `calidad/revision_pr.md`, filtrando falsos positivos y aprobando el merge. |
| **Decisiones de arquitectura y seguridad** | Sugerir alternativas técnicas y documentar diagramas. | Tomar la decisión final en ADRs y asumir la responsabilidad total por cualquier vulnerabilidad introducida. |

### 2.3 Compuertas de calidad obligatorias (CI y local)
Ningún Pull Request generado con asistencia de IA puede fusionarse a `main` sin aprobar las **8 compuertas automatizadas** ejecutadas por `python calidad/verificar.py <modulo>` y el workflow `.github/workflows/calidad.yml`:
1. **Dependencias aprobadas:** Solo paquetes declarados en `calidad/dependencias_aprobadas.txt` (prevención de *slopsquatting*).
2. **Pruebas unitarias (`pytest`):** Suite completa y pruebas de la historia en verde sin modificar aserciones previas.
3. **Cobertura de código (`pytest-cov`):** Mínimo **85 %** de cobertura en el módulo modificado.
4. **Estilo y análisis estático (`ruff`):** `0` advertencias o errores de formato/linting.
5. **Seguridad estática (`bandit`):** `0` hallazgos de vulnerabilidades (prohibido `shell=True`, `eval`, `exec`, `pickle` inseguro).
6. **Complejidad ciclomática (`radon`):** Máximo grado **B** ($CC \le 10$) por función o clase.
7. **Detección de secretos:** `0` credenciales, tokens o claves expuestas en el código.
8. **Contratos de arquitectura (`.importlinter`):** Cumplimiento estricto de `FF-01` (aislamiento del dominio) y `FF-02` (`src.puntos` no importa `src.solicitudes`).

### 2.4 Trazabilidad en commits y Pull Requests
- Toda historia desarrollada con IA debe dividirse en commits pequeños y verificables por tarea (`T1`, `T2`, `T3`...).
- Cuando una tarea o revisión cuente con asistencia significativa de IA, debe declararse explícitamente mediante el pie de commit `Asistencia-IA: <Herramienta> (<modo>)` o en la plantilla del Pull Request, además de registrarse en `docs/lab12/sesion-ia.md` o `bitacora-ia.md`.

### 2.5 Reglas sobre datos, secretos y licencias
- **Privacidad y datos ficticios:** Está estrictamente prohibido enviar datos personales reales de vecinos (DNI, nombres reales, direcciones, teléfonos) o credenciales/claves de API en prompts, ejemplos o fixtures de prueba. Solo se emplean datos sintéticos (`vecino-01`, `ENT-001`).
- **Propiedad intelectual y licencias:** No se permite copiar bloques de código de terceros sugeridos por asistentes que posean licencias incompatibles (como GPL restrictiva) sin revisión y atribución explícita; el código del proyecto se mantiene bajo licencia académica/abierta compatible con el repositorio.

---

## 3. Consecuencias

- **Positivas:**
  - Acelera el ciclo de desarrollo manteniendo la integridad arquitectónica (`FF-01`, `FF-02`) y la reutilización de reglas de negocio (`CuentaPuntos`).
  - Proporciona auditabilidad completa sobre qué escribió cada herramienta de IA y cómo fue verificado antes de llegar a `main`.
- **Negativas / Compromisos:**
  - Incrementa el tiempo de revisión de PR y exige mantener actualizados `AGENTS.md`, `.importlinter` y `calidad/dependencias_aprobadas.txt` cada vez que evoluciona el proyecto.
