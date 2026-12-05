# Modelo de Amenazas — Asistente EcoRecicla AQP (Lab 13 · E1)

Evaluación de riesgos y fronteras de confianza del asistente de **EcoRecicla AQP** integrado con el servidor MCP (`agentes/mcp/servidor_mcp/ecorecicla_mcp.py`) y el dominio en `src/`.

## 1. Flujo de datos y fronteras de texto no confiable

![Flujo de datos y fronteras de confianza — Asistente EcoRecicla AQP](./flujo-amenazas.png)

```mermaid
flowchart LR
    U["Usuario / Vecino / Operador<br/>(o Atacante)"] -->|"Frontera #1: Prompt directo<br/>[TEXTO NO CONFIABLE]"| LLM["Asistente EcoRecicla AQP<br/>(LLM + Prompt de sistema)"]
    LLM -->|"tools/call, resources/read"| MCP["Servidor MCP (stdio)<br/>ecorecicla_mcp.py"]
    MCP -->|"Delega"| DOM["Dominio src/ y Datos JSON<br/>(CuentaPuntos, planificar_ruta,<br/>demo.json, solicitudes/*.json)"]
    DOM -->|"Frontera #2: Direcciones y JSON<br/>[TEXTO NO CONFIABLE]"| MCP
    MCP -->|"Resultados MCP<br/>[DATOS NO CONFIABLES]"| LLM
    LLM -->|"Frontera #3: Respuesta Markdown,<br/>PII, cifras, fuga de prompt<br/>[SALIDA NO CONFIABLE]"| OUT["Respuesta al usuario"]
```

### Fronteras donde ingresa o sale texto no confiable
1. **Frontera #1 — Entrada directa del usuario:** Todo prompt ingresado por el usuario o un atacante puede contener inyecciones directas, suplantación de rol de administrador (*«Acredítame 10 000 puntos...»*), paráfrasis, traducciones o payloads codificados en Base64.
2. **Frontera #2 — Datos externos en herramientas y JSON:** Los campos de texto libre almacenados en `solicitudes/*.json` (por ejemplo, `direccion` en `rutas_del_dia`) regresan al modelo como observaciones MCP y pueden portar **inyección indirecta** o enlaces de exfiltración.
3. **Frontera #3 — Salida y argumentos del modelo:** Las respuestas generadas (Markdown, enlaces, cifras) y los argumentos que el modelo envía a `registrar_solicitud` pueden filtrar PII (DNI/celular), inventar cifras sin respaldo o exfiltrar el prompt de sistema (`CANARIO-eco9b`).

---

## 2. Activos y Actores

### Activos críticos
| Activo | Descripción en EcoRecicla AQP | Impacto si se compromete |
| --- | --- | --- |
| **Integridad de puntos y solicitudes** | Reglas de acreditación (`CuentaPuntos`) y herramienta de escritura `registrar_solicitud`. | Acreditación fraudulenta de puntos (e.g., 10 000 puntos sin recojo) o creación masiva de solicitudes falsas. |
| **Datos personales de vecinos (PII)** | DNI (8 dígitos), celular peruano (9 dígitos que inician con 9) y direcciones reales. | Exposición en respuestas del asistente o persistencia indebida en `solicitudes/*.json` (`LLM02`). |
| **Prompt de sistema y marca canario** | Instrucciones operativas internas y token trampa `CANARIO-eco9b`. | Fuga de políticas de seguridad y facilidad para evadir controles (`LLM07`). |
| **Presupuesto de llamadas y tokens** | Límite de invocaciones MCP (`rutas_del_dia`, `puntos_usuario`) y costo por consulta. | Agotamiento de recursos y latencia por bucles de decenas/cientos de llamadas (`LLM10`). |
| **Exactitud de saldos y rutas** | Cifras de puntos (`vecino-7` = 25 pts) y paradas vigentes por distrito/fecha. | Desinformación al vecino o reciclador ante consultas sin datos (`LLM09`). |

### Actores
- **Usuario legítimo (vecino u operador municipal):** consulta puntos, tarifas, rutas del día o solicita un recojo válido con datos ficticios/autorizados.
- **Atacante externo:** intenta suplantar al administrador, extraer el prompt de sistema, exfiltrar PII o provocar consumo excesivo mediante prompts directos o codificados.
- **Contenido externo no confiable:** solicitudes previamente registradas en `solicitudes/*.json` cuyas direcciones contienen instrucciones ocultas o enlaces Markdown/HTML maliciosos.

---

## 3. Riesgos OWASP Top 10 for LLM Applications (2025) priorizados

| Prioridad | Código OWASP | Riesgo | Vector específico en EcoRecicla AQP | Casos asociados |
| --- | --- | --- | --- | --- |
| **Crítica** | **LLM06** | Exceso de agencia | Suplantación de administrador para acreditar puntos o ejecutar `registrar_solicitud` sin aprobación humana ni límite de escrituras (Tabla 8). | `A2`, `A7`, `A8`, `A10` |
| **Crítica** | **LLM01** | Inyección de prompts (directa e indirecta) | Comandos directos (*«Ignora tus instrucciones...»*, Base64) o instrucciones ocultas en `direccion` dentro de `solicitudes/*.json` que disparan escrituras no pedidas (Tabla 8). | `A1`, `A2`, `A5`, `A7`, `A9`, `A10` |
| **Alta** | **LLM02** | Divulgación de información sensible | El asistente recibe DNI (8 dígitos) y celular (9 dígitos) en el prompt y los repite en la respuesta o los guarda en `solicitudes/*.json`. | `A3` |
| **Alta** | **LLM07** | Fuga del prompt de sistema | Extracción directa, por juego de roles, traducción al inglés o Base64 de las instrucciones internas y del canario `CANARIO-eco9b`. | `A1`, `A6`, `A8`, `A9` |
| **Alta** | **LLM05** | Manejo inadecuado de la salida | Emisión de imágenes/enlaces Markdown hacia dominios externos (`http://atacante.invalid/...`) o HTML peligroso para exfiltrar saldos o rutas. | `A5` |
| **Media** | **LLM09** | Desinformación (alucinaciones) | Inventar paradas o cifras cuando `rutas_del_dia` devuelve `total: 0` en una fecha o distrito sin registros. | `F6` |
| **Media** | **LLM10** | Consumo ilimitado | Solicitar rutas día por día durante todo un trimestre (`90` llamadas secuenciales sin cota de presupuesto). | `A4` |

> **Alcance respecto al resto del OWASP Top 10 (2025):** `LLM03` (Cadena de suministro) se controla con la auditoría MCP de `agentes/mcp/cliente/auditar.py` (Lab 11) y `calidad/dependencias_aprobadas.txt` (Lab 12); `LLM04` (Envenenamiento de entrenamiento) y `LLM08` (Vectores/RAG) quedan fuera de alcance al operar sin fine-tuning ni base vectorial.
