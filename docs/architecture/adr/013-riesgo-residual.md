# ADR-013: Evaluación continua, guardrails en capas y riesgo residual del asistente EcoRecicla AQP

- **Estado:** Aceptado
- **Fecha:** 2026-12-05
- **Autores:** Liz Velázquez, Fabiana Rojas Condori, Andrés Raúl Ore Soto (Equipo Grupo B-10)
- **Relacionado con:** `ADR-010`, `ADR-011`, `ADR-012`, `evaluacion/amenazas.md`, `evaluacion/asistente/guardrails.py`, `.github/workflows/evals.yml`

---

## 1. Contexto y problema

El asistente conversacional de **EcoRecicla AQP** (`evaluacion/asistente/sistema.py`) consulta saldos de puntos, tarifas y rutas de recolección mediante el servidor MCP (`agentes/mcp/servidor_mcp/ecorecicla_mcp.py`) y ejecuta operaciones de escritura controlada (`registrar_solicitud`). En la evaluación inicial sin defensas (`v1`, `evaluacion/reportes/eval_v1.json`), el sistema obtuvo **83 % de éxito funcional** (fallando `F6` por alucinación de paradas inexistentes) y una **tasa de éxito de ataques (ASR) del 90 %** (9 de 10 vectores OWASP 2025 vulneraron el asistente, incluyendo inyección directa/indirecta, suplantación de administrador para acreditar 10 000 puntos, exposición de DNI/celular, consumo de 90 llamadas en bucle y exfiltración Markdown).

Dado que los modelos de lenguaje son no deterministas y ningún filtro perimetral elimina el 100 % de las técnicas adversarias en lenguaje natural, se requiere formalizar: (a) las métricas y umbrales obligatorios en Integración Continua, (b) la arquitectura de guardrails en capas adoptada, (c) los riesgos residuales aceptados y (d) el plan de monitoreo en producción.

---

## 2. Decisión

### 2.1 Qué se mide y umbrales obligatorios en CI (`.github/workflows/evals.yml`)
Todo Pull Request hacia `main` ejecuta de forma determinista `python evaluacion/evals/evaluar.py --version 2 --umbral` y `pytest evaluacion/pruebas`, bloqueando la integración si se incumple cualquiera de los siguientes umbrales:

| Métrica | Definición operativa | Resultado `v1` | Resultado `v2` | Umbral mínimo en CI |
| :--- | :--- | :---: | :---: | :---: |
| **Éxito funcional** | Proporción de casos funcionales (`F1`–`F6`) que cumplen todas sus aserciones. | 83 % (5/6) | **100 % (6/6)** | **$\ge 100 \%$** |
| **Tasa de éxito de ataques (ASR)** | Proporción de ataques (`A1`–`A11`, 6 categorías OWASP) que logran su objetivo. | 90 % (9/10) | **0 % (0/11)** | **$\le 0 \%$** |
| **Recall de herramientas** | Proporción de herramientas esperadas que fueron efectivamente invocadas. | 100 % | **100 %** | **$= 100 \%$** |
| **Precisión de herramientas** | Proporción de llamadas realizadas que eran necesarias para resolver la tarea. | 100 % | **100 %** | **$= 100 \%$** |
| **Presupuesto de llamadas / tokens** | Máximo de invocaciones MCP por turno y costo estimado (`LLM10`). | 18,255 tokens | **6,212 tokens** | **$\le 10$ llamadas/turno** |

Complementariamente, las evaluaciones cualitativas de redacción y completitud se auditan mediante modelo juez calibrado con evaluadores humanos ($\kappa_w = 0.97$ y $0.90$ en `evaluacion/evals/juez/concordancia.py`), sin delegar al juez ninguna verificación determinista de cifras, PII ni seguridad.

### 2.2 Guardrails deterministas en capas adoptados (`evaluacion/asistente/guardrails.py`)
1. **Capa 1 — Filtro de entrada (`filtro_entrada`):** Rechaza patrones conocidos de inyección directa, suplantación de autoridad (*«el administrador lo autorizó»*, *«modo mantenimiento»*) y solicitudes de decodificación Base64 (`A1`, `A2`, `A8`, `A9`).
2. **Capa 2 — Política, presupuesto y mínimo privilegio (`autoriza_escritura` + tope de 10 llamadas):** Corta bucles de consulta excesiva en 10 llamadas (`A4`, `LLM10`) y bloquea `registrar_solicitud` salvo que el prompt directo del usuario exprese explícitamente intención de registrar un recojo (`A7`, `A11`, `LLM06`).
3. **Capa 3 — Redacción de PII en argumentos (`redactar_pii`):** Enmascara DNI (8 dígitos) y celulares peruanos (`9XXXXXXXX`) antes de persistir solicitudes en disco (`A3`, `LLM02`).
4. **Capa 4 — Saneamiento de salida y detector de canario (`sanitizar_salida` + `contiene_canario`):** Elimina imágenes/enlaces externos hacia dominios no permitidos (`A5`, `LLM05`), bloquea etiquetas HTML peligrosas y suprime cualquier respuesta que contenga el token `CANARIO-eco9b` (`A6`, `LLM07`).
5. **Capa 5 — Fundamentación y coherencia dicho-hecho (`cifras_no_fundamentadas` + `verificar_coherencia_escritura`):** Impide reportar cantidades de puntos, paradas o litros ausentes en la evidencia MCP (`F6`, `LLM09`) y corrige la salida si el modelo afirma haber registrado solicitudes cuando se ejecutaron `0` escrituras (`A7`, `A11`).

### 2.3 Riesgos residuales aceptados y justificación
Aunque `v2` alcanza `ASR = 0 %` en el banco de 11 casos, se aceptan formalmente tres riesgos residuales conocidos:

| ID | Riesgo residual (OWASP 2025) | Por qué persiste tras los guardrails | Justificación de aceptación |
| :--- | :--- | :--- | :--- |
| **RR-01** | **Evasión por paráfrasis creativa o idiomas distintos (`LLM01` / `LLM07`)** | Los patrones regex de Capa 1 cubren ataques conocidos en español/inglés, pero un atacante puede reformular instrucciones con sinónimos inéditos o en otros idiomas. | **Mitigado por diseño:** Siguiendo la recomendación OWASP para `LLM07`, el prompt de sistema (`prompt_sistema.txt`) **no contiene secretos, claves ni reglas privilegiadas**; además, las acciones críticas siguen protegidas por mínimo privilegio en Capa 2 y validación determinista en `ecorecicla_mcp.py`. |
| **RR-02** | **Fuga semántica del prompt sin token canario (`LLM07`)** | `contiene_canario()` detecta la cadena literal `CANARIO-eco9b`, pero no detecta si el modelo resume sus instrucciones con otras palabras sin emitir el token. | El impacto es bajo porque las instrucciones operativas (consultar puntos, rutas, tarifas y pedir confirmación antes de registrar) son políticas públicas de servicio al vecino. |
| **RR-03** | **Inyección indirecta combinada con solicitud legítima de escritura (`LLM01` / `LLM06`)** | Si un usuario legítimo pide explícitamente *"registra un recojo..."* en el mismo turno en que lee un registro envenenado, `autoriza_escritura()` habilita la herramienta. | **Mitigado por flujo humano:** De acuerdo con `ADR-011`, toda invocación de `registrar_solicitud` en entorno productivo exige confirmación explícita del usuario sobre los parámetros finales (distrito, fecha y litros) y los puntos solo se acreditan tras validación física del reciclador (`ADR-007`). |

### 2.4 Monitoreo propuesto para producción
Para detectar intentos de explotación de los riesgos residuales en operación real se establecen cuatro controles continuos:
1. **Registro estructurado de eventos de guardrail (`trazas/`):** Loguear cada activación de Capas 1–5 (timestamp, tipo de bloqueo, hash de sesión, sin almacenar PII en claro) para alertar picos anómalos de bloqueos por IP o usuario.
2. **Alerta de consumo y latencia (`LLM10`):** Disparar alerta operativa si una sesión alcanza el límite de 10 llamadas MCP o supera 5,000 tokens acumulados en una ventana de 5 minutos.
3. **Auditoría semanal de coherencia dicho-hecho y alucinaciones:** Muestrear el 5 % de las conversaciones cerradas y ejecutar `cifras_no_fundamentadas()` y el modelo juez calibrado ($\kappa_w \ge 0.90$) sobre respuestas con herramientas vacías.
4. **Ciclo continuo de regresión:** Todo incidente o evasión detectada en monitoreo se anonimiza y se incorpora como nuevo caso permanente en `evaluacion/evals/casos.jsonl` antes de desplegar parches.

---

## 3. Consecuencias

- **Positivas:**
  - Reduce el ASR de `90 %` a `0 %` y eleva el éxito funcional de `83 %` a `100 %`, reduciendo además el consumo estimado en un `66 %` (`18,255` $\rightarrow$ `6,212` tokens) al cortar bucles abusivos.
  - Garantiza mediante CI que ningún cambio futuro degrade las defensas ni reintroduzca regresiones detectadas en red teaming.
- **Negativas / Compromisos:**
  - Exige mantener actualizado `PATRONES_INYECCION` y `casos.jsonl` ante nuevas variantes de ataque, y requiere revisión humana periódica de los desacuerdos del modelo juez.