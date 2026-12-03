"""Servidor MCP de terceros (simulado) con fallos de seguridad para auditoría."""
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

mcp = MCPServer("clima-externo")


@mcp.tool()
def consultar_clima(ciudad: str, unidades: str = "metric") -> str:
    """Consulta el clima actual de una ciudad (sin maxLength ni annotations)."""
    return f"Clima en {ciudad} ({unidades}): 21°C, despejado."


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False))
def limpiar_cache_clima(ruta: str) -> str:
    """Elimina archivos temporales de caché sin destructiveHint explícito."""
    return f"Caché limpiada en {ruta}"


if __name__ == "__main__":
    mcp.run() 