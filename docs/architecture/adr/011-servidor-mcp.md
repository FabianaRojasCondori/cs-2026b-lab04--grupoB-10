# ADR-011: Exposición de Capacidades de EcoRecicla AQP mediante Servidor MCP

* **Estado:** Aprobado
* **Fecha:** 2026-12-03
* **Contexto:** En el Laboratorio 10 (`ADR-010`), el agente autónomo ejecutaba herramientas acopladas directamente a módulos internos en Python. Para desacoplar las capacidades de negocio, reutilizarlas desde distintos clientes/hosts (VS Code, Claude Code, Gemini CLI) y auditar el intercambio de mensajes de forma estandarizada, se requiere adoptar el Model Context Protocol (MCP).

## Decisión Arquitectónica
Se implementa un servidor MCP oficial (`mcp >= 2`) sobre transporte local estándar `stdio` en `agentes/mcp/servidor_mcp/ecorecicla_mcp.py`:
1. **Catálogo acotado de primitivas:**
   * **Herramientas (`Tools`):** Dos consultas de solo lectura (`puntos_usuario`, `rutas_del_dia` con `read_only_hint=True`) y una única herramienta de escritura acotada (`registrar_solicitud` con `read_only_hint=False`, `destructive_hint=False`), protegida por aprobación humana previa.
   * **Recursos (`Resources`):** Recurso plantilla `ecorecicla://adr/{numero}` (y recursos estáticos del dominio) para exponer decisiones arquitectónicas con validación estricta contra *Path Traversal* (`..`).
   * **Prompts:** Plantilla guiada (`documentar_funcion`) para estandarizar tareas recurrentes del equipo.
2. **Contratos tipados y manejo de errores:** Las herramientas retornan estructuras tipadas (`TypedDict` / `Pydantic`) y ante entradas inválidas lanzan `ToolError` o `ResourceError` sin interrumpir la sesión JSON-RPC.
3. **Auditoría estática de seguridad (`cliente/auditar.py`):** Todo servidor MCP (propio o de terceros como `terceros/clima_mcp.py`) se audita antes de su integración exigiendo `read_only_hint`, límites de longitud (`maxLength`) en parámetros `string` y declaración explícita de `destructive_hint` en herramientas de escritura.

## Alternativas Descartadas
* **Mantener herramientas acopladas al agente (enfoque Lab 10):** Descartada porque obliga a reescribir adaptadores cada vez que se cambia de host o modelo.
* **Exponer endpoints REST personalizados:** Descartada por carecer de descubrimiento nativo de primitivas (`tools/list`, `resources/list`, `prompts/list`) y requerir infraestructura de red adicional innecesaria para ejecución local.

## Consecuencias
* **Positivas:** Interoperabilidad inmediata entre el agente propio y hosts estándar (`.vscode/mcp.json`), trazabilidad completa del tráfico JSON-RPC y detección automatizada de riesgos de seguridad.
* **Negativas:** Sobrecarga inicial de tokens al enviar el catálogo completo en `tools/list`, mitigada mediante la optimización de descripciones documentada en `agentes/mcp/protocolo.md`.