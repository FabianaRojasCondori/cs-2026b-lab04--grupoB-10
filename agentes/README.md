# Sistema agéntico de EcoRecicla AQP (Lab 10)

Mini framework de agentes del curso (bucle ReAct como máquina de estados) apuntando a una
copia del repositorio (`agentes/trabajo/`, ignorada por git). **El agente propone; el contrato y la
política filtran; el humano aprueba.**

    pip install pytest radon
    python -m pytest -q pruebas_agente                     # contrato, política y sandbox (sin LLM)
    python ejecutar_issue1.py                              # E2: agente único sobre ISSUE-01 (ModeloInteractivo)
    python agente/traza.py trazas/issue1_agente_unico.jsonl   # traza JSONL -> diagrama Mermaid + métricas
    python diagramas_png.py trazas/issue1_agente_unico.mmd diseno/estados.puml   # PNG vía kroki.io
    python orquestador.py --issue 2 --interactivo          # E5: planificador -> [ejecutor <-> revisor] -> humano

| Carpeta / archivo | Contenido | Entregable |
|---|---|---|
| `diseno/lienzo.md` | lienzo de diseño (7 decisiones) | E1 |
| `diseno/estados.puml` + `.png` | máquina de estados del agente | E3 |
| `agente/` | núcleo ReAct, contrato, política, herramientas (sandbox), modelos, traza | E2–E5 |
| `mcp/agente/herramientas_mcp.py` | adaptador del cliente MCP para las herramientas del servidor | E4 |
| `pruebas_agente/` | pruebas del contrato, la política y el sandbox | E3, E4 |
| `sandbox.py` | copia parcial del repo a `trabajo/` | E2 |
| `ejecutar_issue1.py` | agente único con ModeloInteractivo | E2 |
| `orquestador.py` | coordinación por gestor + actor-crítico + humano | E5, E6 |
| `trayectorias/*.json` | decisiones grabadas del asistente | E2, E5 |
| `trazas/*.jsonl`, `*.mmd`, `*.png` | trazas y diagramas generados | E2, E5, E7 |

## Conexión al servidor MCP del Lab 11 (E4)

Desde la raíz del repositorio, instala las dependencias de `agentes/mcp/requirements.txt`
y ejecuta el adaptador MCP con el agente interactivo:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r agentes\mcp\requirements.txt
.\.venv\Scripts\python.exe agentes\ejecutar_mcp.py
```

El agente descubre las herramientas del servidor EcoRecicla a través de
`agentes/mcp/cliente/espia.py`. Las herramientas marcadas como escritura se
añaden automáticamente a `Politica.requieren_aprobacion`; la consola pide
confirmación `s/n` antes de enviar la llamada al servidor. El escenario consulta
puntos y rutas, prueba una consulta de puntos con el identificador ficticio
inválido `vecino-70` y solicita corregirlo a `vecino-7` antes de crear una
solicitud de demostración.

La ejecución interactiva guarda las decisiones en
`agentes/mcp/trayectorias/ecorecicla_mcp.json`, la traza ReAct y el tráfico
JSON-RPC reenviado por el espía en `agentes/mcp/trazas/`. Para resumir el tráfico:

```powershell
.\.venv\Scripts\python.exe agentes\mcp\cliente\traza_mcp.py
```

Los datos son ficticios. El alta se realiza únicamente en el almacenamiento
local de demostración de `agentes/mcp/datos/solicitudes/`, ignorado por Git.
El resultado y la descripción de la recuperación de error están en
[`mcp/entrega-e4.md`](mcp/entrega-e4.md).
El análisis de la captura, las latencias y la reducción del catálogo para E6
está en [`mcp/protocolo.md`](mcp/protocolo.md).

## Cómo pasa un cambio del sandbox al repositorio

El agente edita solo `agentes/trabajo/src/...`. Al terminar, el script imprime el diff
(`ver_cambios`). Un integrante lo revisa y, si lo aprueba, copia el archivo corregido a `src/`
(por ejemplo `cp agentes/trabajo/src/puntos/cuenta.py src/puntos/cuenta.py`), corre
`python -m pytest -q` en la raíz y hace el commit. Nunca se fusiona un cambio sin esa revisión.
