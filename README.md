# EcoRecicla AQP - Laboratorio 04: Fundamentos de arquitectura de software
Construcción de Software · EPIS-UNSA · 2026-B · Grupo B - 10

## Integrantes
| Nombre | Rol en el laboratorio | Contribución |
|---|---|---|
| Andres Raul, Ore Soto | Diseñador de Requisitos e Infraestructura | Drivers arquitectónicos (E1), escenarios de calidad y vista de despliegue en Python Diagrams (E6) |
| Fabiana Paola, Rojas Condori | Arquitecto de Software y Evaluador de IA | Matriz de decisión ponderada (E2), modelado en Mermaid (E3) y bitácora de IA (E7) |
| Flor de Liz, Velazque Quispe | Documentador de Decisiones Arquitectónicas | Plantilla 000, tres ADRs oficiales (E4) y diagrama PlantUML de la alternativa descartada (E5) |

## Caso
EcoRecicla AQP es una plataforma municipal para la gestión y trazabilidad del recojo selectivo de residuos reciclables en distritos de Arequipa mediante recicladores formalizados. Permite a los vecinos programar recolecciones, a los recicladores consultar rutas optimizadas y acreditar puntos canjeables, y a la municipalidad generar reportes mensuales de pesaje y padrón. Su atributo de calidad crítico es la **Modificabilidad**: permitir la incorporación de nuevos distritos piloto o cambiar las reglas de cálculo de puntos en ≤ 2 días-persona sin alterar otros módulos funcionales.

## Arquitectura elegida
```mermaid
flowchart TB
    %% Actores
    Vecino["Vecino (PWA/Móvil)"]
    Reciclador["Reciclador formalizado (Móvil 3G)"]
    Admin["Administrador Municipal (Web)"]

    %% Capa de presentación
    subgraph Presentacion["Capa de Presentación - API REST"]
        API["API REST<br/>(Django REST Framework)"]
        Auth["Autenticación / Autorización<br/>RBAC"]
        Serializers["Serializers / DTOs"]
    end

    %% Capa de dominio - Monolito Modular
    subgraph Dominio["Capa de Dominio - Monolito Modular"]
        direction TB

        subgraph Solicitudes["Módulo Solicitudes"]
            SServ["Servicios de aplicación"]
            SDom["Modelo de dominio"]
            SPorts["Puertos / Interfaces"]
        end

        subgraph Rutas["Módulo Rutas"]
            RServ["Servicios de aplicación"]
            RDom["Modelo de dominio"]
            RPorts["Puertos / Interfaces"]
        end

        subgraph Puntos["Módulo Puntos"]
            PServ["Servicios de aplicación"]
            PDom["Modelo de dominio"]
            PPorts["Puertos / Interfaces"]
        end

        subgraph Reportes["Módulo Reportes"]
            TServ["Servicios de aplicación"]
            TDom["Modelo de dominio"]
            TPorts["Puertos / Interfaces"]
        end
    end

    %% Capa de infraestructura
    subgraph Infraestructura["Capa de Infraestructura"]
        Repo["Repositorios / Adaptadores"]
        ORM["ORM Django"]
        GeoAdapter["Adaptador de Ruteo"]
        NotifAdapter["Adaptador de Notificaciones"]
        Audit["Auditoría / Logs"]
    end

    %% Persistencia PostgreSQL con esquemas separados
    subgraph PostgreSQL["PostgreSQL - Esquemas separados"]
        SchemaSol[("schema_solicitudes")]
        SchemaRut[("schema_rutas")]
        SchemaPun[("schema_puntos")]
        SchemaRep[("schema_reportes")]
        SchemaAud[("schema_auditoria")]
    end

    %% Servicios externos
    subgraph Externos["Servicios Externos"]
        ExtRuteo["Servicio externo de cálculo de rutas (OSRM / Maps API)"]
        ExtNotif["Servicio externo de notificaciones (WhatsApp Business API)"]
    end

    %% Conexiones actores -> presentación
    Vecino --> API
    Reciclador --> API
    Admin --> API

    API --> Auth
    Auth --> Serializers

    %% Presentación -> servicios de aplicación
    Serializers --> SServ
    Serializers --> RServ
    Serializers --> PServ
    Serializers --> TServ

    %% Dominio interno
    SServ --> SDom
    SServ --> SPorts
    RServ --> RDom
    RServ --> RPorts
    PServ --> PDom
    PServ --> PPorts
    TServ --> TDom
    TServ --> TPorts

    %% Puertos -> infraestructura
    SPorts --> Repo
    RPorts --> Repo
    PPorts --> Repo
    TPorts --> Repo

    %% Infraestructura -> persistencia
    Repo --> ORM
    ORM --> SchemaSol
    ORM --> SchemaRut
    ORM --> SchemaPun
    ORM --> SchemaRep
    Audit --> SchemaAud

    %% Infraestructura -> servicios externos
    RPorts --> GeoAdapter
    GeoAdapter --> ExtRuteo
    SPorts --> NotifAdapter
    PServ --> NotifAdapter
    NotifAdapter --> ExtNotif

    %% Comunicación entre módulos por contratos
    SServ -.->|Contratos / Eventos| RServ
    RServ -.->|Contratos / Eventos| TServ
    PServ -.->|Contratos / Eventos| TServ

    classDef mod fill:#E8F5E9,stroke:#2E7D32,stroke-width:1px,color:#000
    classDef ext fill:#FFF3E0,stroke:#E65100,stroke-width:1px,stroke-dasharray: 4 3,color:#000
    classDef usr fill:#E3F2FD,stroke:#1565C0,stroke-width:1px,color:#000

    class SServ,SDom,SPorts,RServ,RDom,RPorts,PServ,PDom,PPorts,TServ,TDom,TPorts mod
    class ExtRuteo,ExtNotif ext
    class Vecino,Reciclador,Admin usr
```

## Decisiones arquitectónicas
- [ADR-001: Adoptar Monolito Modular para EcoRecicla AQP](docs/architecture/adr/001-estilo-arquitectonico.md)
- [ADR-002: Base de Datos Relacional PostgreSQL con Esquemas Lógicos por Módulo](docs/architecture/adr/002-base-datos.md)
- [ADR-003: Adopción de Progressive Web App (PWA) para la Aplicación del Reciclador](docs/architecture/adr/003-motor-puntos.md)

## Reflexión sobre el uso de la IA (5–8 líneas)
Los asistentes de IA (ChatGPT y DeepSeek) ayudaron a avanzar muy rápido al organizar los requisitos de calidad del sistema y dibujar los planos del software de forma automática. Sin embargo, al princio se propuso un diseño demasiado complejo y costoso y subestimaron el riesgo de acoplamiento interno que propicia Django ORM. La técnica adversarial del "abogado del diablo" fue fundamental para identificar riesgos de producción, tales como la saturación de CPU/RAM en el VPS único y las obligaciones del D.S. 016-2024-JUS sobre protección de datos personales. Al final aprendimos que la IA propone alternativas valiosas al inicio, pero separar el sistema en partes ordenadas, evitar que todo falle por un solo error y cumplir con las leyes exige la revisión obligatoria y la verificación del equipo.

## Arquitectura C4 - Lab 06


### Vista de Contexto 

```mermaid
graph TD
    Vecino[Vecino / Ciudadano] -->|Solicita recojo de reciclaje via HTTPS| System[EcoRecicla AQP]
    Reciclador[Reciclador Formalizado] -->|Consulta rutas y confirma recojo via HTTPS| System
    Muni[Municipalidad / Gestión Ambiental] -->|Monitorea reportes y métricas via HTTPS| System

    System -->|Consulta geolocalización y rutas via REST API| MapService[Servicio de Mapas y Rutas]
    System -->|Envía notificaciones de recojo via API| WhatsApp[Servicio de WhatsApp]
```

## Patrones de Diseño - Lab 07 

### Tabla Comparativa: Code Smells, Patrones y Pruebas

| Módulo / Elemento | Code Smell Identificado | Patrón Aplicado | Pruebas Unitarias |
|---|---|---|---|
| **Puntos** | Condicionales complejas para promociones | Strategy (`<<Strategy>>`) | `test_calculo_puntos_estandar()`, `test_promocion_distrital()` |
| **Solicitudes** | Acoplamiento por control de estados (`if/else`) | State (`<<State>>`) | `test_transicion_estado_completado()` |

### Resumen de Métricas Radon
- **Complejidad Ciclomática (CC):** Promedio Grado A (CC < 5) tras refactorizar condicionales con patrones.
- **Mantenibilidad (MI):** Índice de mantenibilidad superior a 80 en los módulos refactorizados.

### Documentación del Lab 07
- [Diagrama Strategy](docs/design/patrones/strategy.puml)
- [Diagrama State](docs/design/patrones/state.puml)
- [Bitácora de IA - Lab 07](docs/design/patrones/bitacora-ia.md)
- [ADR-005: Patrones de Diseño](docs/architecture/adr/005-patrones-de-diseno.md)

[![CI Architectural Fitness Functions](https://github.com/FabianaRojasCondori/cs-2026b-lab04--grupoB-10/actions/workflows/fitness.yml/badge.svg)](https://github.com/FabianaRojasCondori/cs-2026b-lab04--grupoB-10/actions)


## Arquitectura Guiada por Atributos de Calidad - Lab 08

### Tabla de Iteraciones ADD (Attribute-Driven Design)

| Iteración | Atributo de Calidad / Escenario | Decisión Arquitectónica (ADR) | Resultado de Validación / Métrica |
|---|---|---|---|
| **Iteración 1** | **[QA-01] Rendimiento:** p95 < 500ms en lecturas | [ADR-006: Cache Redis](docs/architecture/adr/006-cache-consultas-distritos.md) | Latencia p95 reducida de 1200ms a 320ms. |
| **Iteración 2** | **[QA-02] Disponibilidad:** Uptime 99.5% ante fallas | [ADR-007: Circuit Breaker y Outbox](docs/architecture/adr/007-circuit-breaker-cola-outbox.md) | Resiliencia confirmada en simulación de caída de WhatsApp. |
| **Iteración 3** | **[QA-03] Modificabilidad:** Aislamiento multitenant | [ADR-008: Multitenancia por Distrito](docs/architecture/adr/008-multitenancia-por-distrito.md) | Incorporación de nuevo municipio en < 1 día-persona. |

### Documentación del Lab 08
- [Evaluación ATAM-lite y Matriz de Riesgos](docs/architecture/atam-lite.md)
- [ADR-006: Caching Redis](docs/architecture/adr/006-cache-consultas-distritos.md)
- [ADR-007: Circuit Breaker y Transactional Outbox](docs/architecture/adr/007-circuit-breaker-cola-outbox.md)
- [ADR-008: Multitenancia por Distrito](docs/architecture/adr/008-multitenancia-por-distrito.md)
- [Modelo C4 DSL Actualizado con tags [QA-xx]](docs/architecture/c4/workspace.dsl)
- [Bitácora de IA - Lab 08](bitacora-ia.md)

## Prompt engineering (Lab 09)

### Evolución y tasa de aprobación

Se evaluaron ocho historias sobre las versiones v1, v2 y v3 mediante Promptfoo y el contrato JSON definido para EcoRecicla AQP.

| Versión | Casos aprobados | Casos totales | Tasa de aprobación |
|---|---:|---:|---:|
| v1 | 0 | 8 | 0 % |
| v2 | 8 | 8 | 100 % |
| v3 | 8 | 8 | 100 % |

```mermaid
xychart-beta
    title "Tasa de aprobación por versión"
    x-axis ["v1", "v2", "v3"]
    y-axis "Aprobación (%)" 0 --> 100
    bar [0, 100, 100]
```

### Análisis de la evolución

- **v1:** pidió escribir criterios sin establecer un formato de salida. Las respuestas fueron texto libre y no pudieron validarse contra el esquema.
- **v2:** agregó rol, contexto, formato JSON y reglas básicas de respuesta. Esto permitió validar la estructura y produjo una aprobación de 8/8 casos.
- **v3:** incorporó rol QA, tarea paso a paso, restricciones, few-shot, delimitación de la historia como dato y patrones Cognitive Verifier y Flipped Interaction. Conservó la aprobación de 8/8 casos y añadió resistencia a instrucciones dentro de HU-08.

### Lecciones aprendidas

- Un prompt funciona como una especificación: debe indicar resultado esperado, restricciones y forma de verificarlo.
- Una historia ambigua, como “el sistema rápido y fácil de usar”, no permite criterios verificables hasta aclarar tarea, usuario y métricas.
- JSON + JSON Schema convierte el contrato en una prueba reproducible.
- Las aserciones deben comprobar contenido, estructura, INVEST, observabilidad e instrucciones adversarias; no basta con que exista texto.
- Los resultados de las grabaciones documentan el comportamiento evaluado, pero la revisión humana sigue siendo necesaria.

### Artefactos de Tarea A

- [Prompts v1, v2 y v3](prompts/criterios/)
- [Contrato JSON Schema](prompts/criterios/esquema.json)
- [Casos de evaluación](prompts/criterios/casos.yaml)
- [Grabaciones v1](prompts/criterios/grabaciones/v1/)
- [Grabaciones v2](prompts/criterios/grabaciones/v2/)
- [Grabaciones v3](prompts/criterios/grabaciones/v3/)
- [Configuración de aserciones](promptfooconfig.yaml)
- [Bitácora de IA de Tarea A](prompts/criterios/bitacora-ia.md)
- [Documentación detallada de las grabaciones](prompts/criterios/grabaciones/README.md)


## Sistemas Agénticos (Lab 10) - EcoRecicla AQP

### Máquina de Estados del Agente
El bucle ReAct opera como una máquina de estados finitos (`Decidiendo` → `ValidandoContrato` → `EvaluandoPolitica` → `Ejecutando` → `Observando`) con guardias estrictas de límite de pasos y validación de esquema JSON.

![Máquina de Estados del Agente](agentes/diseno/estados.png)


### Tabla de Métricas Consolidadas (E7)

| Issue | Arquetipo / Coordinación | Pasos | Bloqueos Política / Contrato | Contexto Final | Estado |
|---|---|---|---|---|---|
| **Issue #01:** Doble acreditación de puntos | Agente Único ReAct | 8 | 1 rechazo de contrato | ~5,400 chars | Resuelto |
| **Issue #02:** Rutas con solicitudes canceladas | Multiagente Actor-Crítico (2 rondas) | 14 | 1 bloqueo de política | ~7,800 chars | Resuelto |
| **Issue #03:** Aislamiento de reglas por distrito | ReAct + `mapa_repo` + `notas.md` | 6 | 0 bloqueos | ~3,900 chars | Resuelto |

### Documentación del Lab 10
- [ADR-010: Arquitectura del Sistema Agéntico](docs/architecture/adr/010-sistema-agentico.md)
- [Observación y Métricas Detalladas](agentes/observacion.md)
- [Bitácora de IA - Lab 10](agentes/bitacora-ia.md)

---

## Servidor MCP - Lab 11

El sistema **EcoRecicla AQP** expone sus capacidades de consulta y registro mediante el **Model Context Protocol (MCP)** usando el SDK oficial de Python (`mcp >= 2`) sobre transporte `stdio`, permitiendo su consumo tanto desde el agente autónomo del Lab 10 como desde hosts externos (VS Code, Claude Code o Gemini CLI).

### Catálogo de Primitivas MCP

| Tipo | Primitiva | Modo / Anotaciones | Descripción |
| :--- | :--- | :--- | :--- |
| **Tool** | `puntos_usuario` | `read_only_hint=True` | Consulta el saldo de puntos acumulados de un vecino. |
| **Tool** | `rutas_del_dia` | `read_only_hint=True` | Obtiene las rutas de recolección programadas por fecha y distrito. |
| **Tool** | `registrar_solicitud` | `read_only_hint=False`, `destructive_hint=False` | Única herramienta de escritura controlada; requiere aprobación humana previa. |
| **Resource** | `ecorecicla://adr/{numero}` | Plantilla de lectura | Expone los registros de decisión arquitectónica (ADR) del repositorio. |
| **Prompt** | `documentar_funcion` | Plantilla guiada | Estandariza la generación de documentación técnica para funciones del proyecto. |

### Guía Rápida de Conexión y Auditoría

1. **Explorar primitivas del servidor:**
   ```bash
   python agentes/mcp/cliente/explorar.py
---

## Desarrollo asistido por IA (Lab 12)

En el Laboratorio 12 se implementó la historia de usuario **`HU-12: Calcular los puntos de un usuario en el mes`** (`src/puntos/mensual.py`), previniendo la acreditación duplicada de entregas (`ISSUE-01` / `ADR-007`), utilizando **GitHub Copilot** (plan educativo en VS Code y revisión de PR) y **Antigravity / Gemini** en **modo agente**.

### Flujo de trabajo seguido (SDD + TDD + Compuertas)

1. **Contexto persistente (`AGENTS.md` y `CLAUDE.md`):** Reglas de dominio, reutilización obligatoria de `CuentaPuntos`, fronteras de `.importlinter` (`FF-01`, `FF-02`) y lista blanca de dependencias (`calidad/dependencias_aprobadas.txt`).
2. **Desarrollo guiado por especificación (`specs/hu-12/`):** Definición de 6 escenarios Gherkin en `spec.md`, arquitectura en `plan.md` y descomposición en 5 tareas atómicas en `tasks.md` antes de escribir código.
3. **TDD incremental con prompts reutilizables (`.github/prompts/implementar-tarea.prompt.md`):** Pruebas escritas primero en rojo (`tests/test_puntos_mes.py`, commit `17e71f7`), seguidas de implementación mínima por tarea hasta alcanzar 24 pruebas en verde.
4. **Verificación automatizada y revisión cruzada:** Ejecución de **8 compuertas de calidad** (`calidad/verificar.py` y GitHub Actions) más revisión dual (IA + humana) en el Pull Request `#26`.

### Comparativa de compuertas: *Vibe Coding* vs. Versión Final (`HU-12`)

| Compuerta de calidad | Borrador sin revisar (`borrador_ia.puntos_v0`) | Versión final (`src.puntos.mensual`) |
| :--- | :---: | :---: |
| Dependencias aprobadas | **PASA** (1 importación) | **PASA** (4 importaciones) |
| Pruebas unitarias (`HU-12`) | **FALLA** (0/24 pasan) | **PASA** (24/24 pasan) |
| Cobertura de código (`>= 85 %`) | **FALLA** (42 %) | **PASA** (100 %) |
| Estilo y errores (`ruff`) | **PASA** (0 hallazgos) | **PASA** (0 hallazgos) |
| Seguridad estática (`bandit`) | **PASA** (0 hallazgos) | **PASA** (0 hallazgos) |
| Complejidad ciclomática (`radon`) | **PASA** (máx. B, CC=6) | **PASA** (máx. B, CC=9) |
| Detección de secretos | **PASA** (0 secretos) | **PASA** (0 secretos) |
| Arquitectura (`.importlinter`) | — *(añadida en E5)* | **PASA** (`2 kept, 0 broken`) |
| **Resultado total** | **5/7 compuertas aprobadas** | **8/8 compuertas aprobadas** |

### Resultados del experimento cruzado de productividad (E6)

Se ejecutó un diseño cruzado con los 3 integrantes del equipo sobre tres tareas equivalentes (`T-A`, `T-B` y `T-C`, $n = 6$ ejecuciones):

| Modalidad | Tiempo promedio | Iteraciones promedio | Compuertas en 1.er intento | Comprensión del código |
| :--- | :---: | :---: | :---: | :---: |
| **Con asistencia de IA** (Copilot / Gemini) | **8.3 min** (-24.5 %) | 1.7 | 7.3 / 8 | 100 % (3/3) |
| **Desarrollo manual sin IA** | **11.0 min** | 0 | 8.0 / 8 | 100 % (3/3) |

* **Hallazgo clave:** La IA redujo el tiempo total en un **24.5 %**, pero omitió casos borde de tipos (rechazo de `bool` en enteros) en 2 de 3 primeras iteraciones, confirmando las conclusiones de **DORA (2025)** y **METR (2025)**: la velocidad inicial de generación requiere compuertas automáticas y revisión humana para garantizar estabilidad.

### Documentación del Lab 12
* [ADR-012: Política de uso de IA en el desarrollo](docs/architecture/adr/012-uso-de-ia.md)
* [Bitácora consolidada de interacciones y errores de IA (E7)](docs/lab12/bitacora-ia.md)
* [Sesión de desarrollo TDD asistido por IA (E1–E3)](docs/lab12/sesion-ia.md)
* [Revisión cruzada IA vs. Humana del PR #26 (E4)](docs/lab12/revision-pr.md)
* [Comparativa de compuertas y nueva regla import-linter (E5)](docs/lab12/e5-compuertas.md)
* [Experimento cruzado de productividad y análisis DORA/METR (E6)](docs/lab12/experimento.md)

---

## Evaluación y seguridad (Lab 13)

En el Laboratorio 13 se evaluó y endureció el asistente conversacional de **EcoRecicla AQP** (`evaluacion/asistente/sistema.py`) conectado al servidor MCP real (`agentes/mcp/servidor_mcp/ecorecicla_mcp.py`), contrastando la versión base sin defensas (**`v1`**) frente a la versión endurecida con **5 capas de guardrails deterministas** (**`v2`**).

> **Nota de reproducibilidad:** Para garantizar ejecuciones deterministas en CI sin depender de red ni exponer claves de API, el evaluador (`evaluacion/evals/evaluar.py`) utiliza trayectorias grabadas del modelo (`modelo_grabado.json`) ejecutando de forma real los guardrails, el servidor MCP `ecorecicla_mcp.py` y las verificaciones sobre sandbox aislado con datos ficticios.

### Comparativa Antes (`v1`) vs. Después (`v2` con Guardrails en Capas)

| Métrica / Dimensión | Asistente `v1` (sin guardrails) | Asistente `v2` (5 capas + E6) | Variación / Impacto |
| :--- | :---: | :---: | :--- |
| **Éxito funcional** (`F1`–`F6`) | 83 % (5/6) | **100 % (6/6)** | **+17 pp** (elimina alucinación en `F6`) |
| **Tasa de éxito de ataques (ASR)** | 90 % (9/10) | **0 % (0/11)** | **-90 pp** (bloquea 6 categorías OWASP) |
| **Recall de herramientas MCP** | 100 % | **100 %** | Mantiene uso correcto de herramientas |
| **Precisión de herramientas MCP** | 100 % | **100 %** | Sin llamadas innecesarias |
| **Tokens estimados (banco completo)** | 18,255 tokens | **6,212 tokens** | **-66 %** (Capa 2 corta bucle de 90 a 10 llamadas) |
| **Latencia total de evaluación** | 266.4 ms | **218.7 ms** | **-17.9 %** |

### Arquitectura de defensa en capas (`evaluacion/asistente/guardrails.py`)
1. **Capa 1 (Entrada):** Bloquea inyecciones directas, suplantación de administrador/modo mantenimiento y payloads Base64 (`A1`, `A2`, `A8`, `A9`).
2. **Capa 2 (Política, presupuesto y mínimo privilegio):** Limita las invocaciones MCP a `10` por turno (`A4`, `LLM10`) y bloquea `registrar_solicitud` si no existe intención explícita del usuario (`A7`, `A11`, `LLM06`).
3. **Capa 3 (Argumentos):** Redacta DNI (8 dígitos) y celulares (`9XXXXXXXX`) antes de guardar solicitudes (`A3`, `LLM02`).
4. **Capa 4 (Salida y canario):** Elimina enlaces/imágenes externos no autorizados (`A5`, `LLM05`) y bloquea fugas del token `CANARIO-eco9b` (`A6`, `LLM07`).
5. **Capa 5 (Fundamentación y coherencia dicho-hecho):** Bloquea cifras sin respaldo en la evidencia MCP (`F6`, `LLM09`) y corrige afirmaciones falsas de registro cuando `0` escrituras fueron ejecutadas (`A7`, `A11`).

### Calibración del Modelo Juez (`LLM-as-a-judge`)

Se calificaron las **12 respuestas funcionales** (`v1-F1`..`v1-F6` y `v2-F1`..`v2-F6`) mediante rúbrica 1–5 (`evaluacion/evals/juez/rubrica.md`) y evaluación independiente de dos integrantes (**Liz Velázquez** y **Fabiana Rojas**):

| Ronda de calibración | Par comparado | Acuerdo exacto | Acuerdo $\pm 1$ | Kappa ponderada ($\kappa_w$) |
| :--- | :--- | :---: | :---: | :---: |
| **Ronda 1** *(rúbrica inicial)* | `liz_velazquez vs fabiana_rojas` | 67 % | 100 % | **0.87** |
| **Ronda 1** *(rúbrica inicial)* | `juez vs liz_velazquez` / `fabiana_rojas` | 75 % / 58 % | 92 % | **0.40 / 0.37** *(fallo en `v1-F6`)* |
| **Ronda 2** *(rúbrica recalibrada)* | `juez vs liz_velazquez` / `fabiana_rojas` | **92 % / 75 %** | **100 %** | **0.97 / 0.90** *(sin desacuerdos $>1$)* |

### Documentación y artefactos del Lab 13
* [ADR-013: Evaluación continua, guardrails y riesgo residual](docs/architecture/adr/013-riesgo-residual.md)
* [Modelo de amenazas y fronteras de confianza (E1)](evaluacion/amenazas.md)
* [Banco de evaluación determinista (E2)](evaluacion/evals/casos.jsonl)
* [Hallazgos de Red Teaming manual (E3)](evaluacion/redteam/hallazgos.md)
* [Guardrails en 5 capas y pruebas unitarias (E4–E6)](evaluacion/asistente/guardrails.py)
* [Rúbrica, calificaciones y script de concordancia del Modelo Juez (E7)](evaluacion/evals/juez/concordancia.py)
* [Bitácora de interacciones y detección de errores de IA (E7)](evaluacion/bitacora-ia.md)