# E6 — Protocolo MCP: tráfico y costo del catálogo

## Alcance y método

Se procesó la captura real `trazas/mcp_trafico.jsonl` con
`python agentes/mcp/cliente/traza_mcp.py`. La captura contiene dos conexiones:
un intento interactivo interrumpido después de las consultas y la ejecución E4
completada con aprobación humana. Se conservan ambas; por eso aparecen dos
errores intencionales de `vecino-70`.

El total de bytes es la suma del tamaño UTF-8 de cada mensaje JSON-RPC
reconstruido en formato compacto, sin los campos de tiempo y dirección que añade
el espía al JSONL. La latencia se calcula emparejando solicitud y respuesta por
ID en orden de captura; el cliente abre una sesión nueva en cada ejecución y
reinicia sus IDs. El catálogo medido es el JSON compacto que el adaptador entrega
al agente, incluidos los esquemas de entrada y la herramienta sintética de
lectura de recursos. Los tokens son una aproximación: caracteres / 4.

## Diagrama de secuencia

El diagrama se generó desde la captura y se guarda también como
[mcp_trafico.mmd](trazas/mcp_trafico.mmd).

```mermaid
sequenceDiagram
    autonumber
    actor U as Humano
    participant A as Agente (host MCP)
    participant S as Servidor MCP EcoRecicla
    A->>S: server/discover
    S-->>A: Resultado
    A->>S: tools/list
    S-->>A: 3 herramientas descubiertas
    A->>S: tools/call puntos_usuario
    S--xA: Error (isError=true)
    A->>S: tools/call puntos_usuario
    S-->>A: Resultado
    A->>S: tools/call rutas_del_dia
    S-->>A: Resultado
    A->>S: server/discover
    S-->>A: Resultado
    A->>S: tools/list
    S-->>A: 3 herramientas descubiertas
    A->>S: tools/call puntos_usuario
    S--xA: Error (isError=true)
    A->>S: tools/call puntos_usuario
    S-->>A: Resultado
    A->>S: tools/call rutas_del_dia
    S-->>A: Resultado
    Note over A: Política local solicita aprobación previa para registrar_solicitud
    A->>S: tools/call registrar_solicitud
    S-->>A: Resultado
```

No se generó PNG: Graphviz (`dot`), necesario para renderizar la imagen en este
entorno, no está instalado. El archivo Mermaid permanece disponible para
renderizarlo en un entorno con Graphviz o un renderizador Mermaid.

## Métricas de tráfico inicial

| Métrica | Resultado |
|---|---:|
| Mensajes JSON-RPC capturados | 22 (11 solicitudes y 11 respuestas) |
| Errores de herramienta (`isError=true`) | 2 |
| Bytes JSON-RPC transferidos (UTF-8 reconstruidos) | 17 311 |

| Método | Muestras | Latencia media | Mínima | Máxima |
|---|---:|---:|---:|---:|
| `server/discover` | 2 | 1 138,55 ms | 1 118,8 ms | 1 158,3 ms |
| `tools/list` | 2 | 2,75 ms | 2,6 ms | 2,9 ms |
| `tools/call` | 7 | 7,46 ms | 3,5 ms | 12,1 ms |

La métrica agregada incluye las dos sesiones de la captura, no solo la
trayectoria final de E4.

## Costo del catálogo: antes y después

Se serializó el mismo catálogo del adaptador con JSON compacto y
`ensure_ascii=False`; se contabilizaron sus caracteres y se estimaron los tokens
como caracteres / 4. Se acortaron las descripciones de las tres herramientas en
`servidor_mcp/ecorecicla_mcp.py`. Se conservaron los formatos, valores válidos,
límites, salidas y la indicación de aprobación para la escritura.

| Medición | Antes | Después |
|---|---:|---:|
| Caracteres del catálogo | 1 968 | 1 874 |
| Tokens aproximados | 492 | 468 |
| Reducción | — | 24 tokens (4,9 %); 94 caracteres (4,8 %) |

La aproximación de tokens no sustituye al tokenizer del modelo; sirve para
comparar ambos catálogos con el mismo método.

## Verificación y conclusión

- Pruebas de contrato MCP y del agente: **69 aprobadas, 1 omitida**.
- Se reprodujeron las decisiones de lectura de la trayectoria E4 con el
  catálogo optimizado: `puntos_usuario` (incluido el error intencional y su
  corrección) y `rutas_del_dia` siguieron respondiendo correctamente.
- El catálogo siguió identificando `registrar_solicitud` como la única
  herramienta de escritura.
- La ruta devuelve tres paradas en esta verificación porque incluye la solicitud
  demo aprobada durante E4.

La concisión redujo ligeramente el contexto aproximado sin eliminar las
restricciones necesarias para seleccionar y usar las herramientas. Las pruebas
y la repetición de las decisiones registradas confirman que el agente conserva
el flujo de consultas y recuperación ante el error. La captura incluye dos
sesiones, por lo que las métricas deben interpretarse como evidencia de esta
ejecución y no como un benchmark general.
