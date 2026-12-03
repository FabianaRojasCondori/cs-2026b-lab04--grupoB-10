# E4 — Integración del agente del Lab 10 con MCP

## Escenario ejecutado

El agente consultó los puntos ficticios de `vecino-7` y la ruta de Cayma para
`2026-11-25`. Para comprobar recuperación ante errores, se hizo una primera
consulta intencionalmente inválida con `vecino-70`. El servidor MCP respondió
con `isError: true` y los identificadores permitidos; en la siguiente decisión
el agente corrigió el argumento a `vecino-7` y obtuvo saldo 25.

Después consultó la ruta, que devolvió dos paradas, y solicitó registrar una
solicitud demo. La política detuvo la llamada y pidió aprobación humana por
consola. Tras la aprobación explícita, la herramienta creó la solicitud
`2c323e1d-4fc9-4a27-a957-1a986cf010ef`, estado `Pendiente`. El registro es
ficticio y local; no se enviaron notificaciones ni se contactó a vecinos.

## Evidencias

- `agentes/mcp/trayectorias/ecorecicla_mcp.json`: cuatro decisiones de herramienta
  y una respuesta final del agente.
- `agentes/mcp/trazas/ecorecicla_mcp.jsonl`: observaciones del error, la corrección,
  las dos consultas y el registro aprobado.
- `agentes/mcp/trazas/mcp_trafico.jsonl`: mensajes JSON-RPC capturados por el
  espía, con resultados `isError`.
- `agentes/mcp/trazas/mcp_trafico.mmd`: diagrama de secuencia.
- `agentes/mcp/datos/solicitudes/2c323e1d-4fc9-4a27-a957-1a986cf010ef.json`:
  solicitud demo creada; el directorio está ignorado por Git.

El archivo de tráfico contiene también una ejecución inicial interrumpida
antes de la escritura y la ejecución completa posterior. Ambas son tráfico MCP
real; por eso aparecen dos errores de vecino desconocido en el archivo, aunque
la trayectoria final documenta una sola corrección de error. El resumen cuenta
22 mensajes JSON-RPC, dos respuestas `isError: true` y latencias no negativas.

Para regenerar el resumen y el diagrama desde la captura:

```powershell
.\.venv\Scripts\python.exe agentes\mcp\cliente\traza_mcp.py
```
