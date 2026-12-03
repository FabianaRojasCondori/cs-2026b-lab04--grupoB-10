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