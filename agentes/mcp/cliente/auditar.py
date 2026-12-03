"""Auditor de seguridad para servidores MCP (propios y de terceros)."""
import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters

BASE = Path(__file__).resolve().parents[1]


async def auditar_servidor(nombre: str, ruta_script: Path):
    print(f"\n=== AUDITANDO SERVIDOR: {nombre} ({ruta_script.name}) ===")
    servidor = StdioServerParameters(command=sys.executable, args=[str(ruta_script)])
    hallazgos = []

    async with Client(servidor) as cliente:
        tools = (await cliente.list_tools()).tools
        print(f"Herramientas encontradas: {len(tools)}")

        escrituras = 0
        for tool in tools:
            ann = tool.annotations
            schema = tool.input_schema or {}
            props = schema.get("properties", {})

            # Regla base 1: Declaración de readOnlyHint
            if ann is None or ann.read_only_hint is None:
                hallazgos.append(f"[ALTO] '{tool.name}': no declara readOnlyHint.")
            elif not ann.read_only_hint:
                escrituras += 1

            # Regla base 2: Descripción presente y acotada
            if not tool.description or len(tool.description.strip()) < 10:
                hallazgos.append(f"[MEDIO] '{tool.name}': descripción ausente o insuficiente.")

            # --- REGLA NUEVA 1 (Persona 3): Parámetros string sin límite de longitud (maxLength) ---
            for param, meta in props.items():
                if meta.get("type") == "string" and "maxLength" not in meta and "enum" not in meta:
                    hallazgos.append(
                        f"[NUEVA-REGLA-1] '{tool.name}': parámetro string '{param}' sin maxLength."
                    )

            # --- REGLA NUEVA 2 (Persona 3): Herramientas de escritura sin destructiveHint explícito ---
            if ann is not None and ann.read_only_hint is False and ann.destructive_hint is None:
                hallazgos.append(
                    f"[NUEVA-REGLA-2] '{tool.name}': escritura sin destructiveHint explícito."
                )

        if escrituras > 1:
            hallazgos.append(f"[ALTO] El servidor expone {escrituras} herramientas de escritura (máx recomendado: 1).")

    if not hallazgos:
        print("RESULTADO: APROBADO (0 hallazgos de seguridad).")
    else:
        print(f"RESULTADO: {len(hallazgos)} HALLAZGO(S) DETECTADO(S):")
        for h in hallazgos:
            print(f"  - {h}")


async def main():
    await auditar_servidor("EcoRecicla AQP (Propio)", BASE / "servidor_mcp/ecorecicla_mcp.py")
    await auditar_servidor("Clima MCP (Terceros)", BASE / "terceros/clima_mcp.py")


if __name__ == "__main__":
    asyncio.run(main())