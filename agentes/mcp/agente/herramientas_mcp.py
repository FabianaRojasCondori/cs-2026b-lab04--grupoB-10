"""Adaptador síncrono del agente al cliente MCP asíncrono."""
import asyncio
import json
import threading

from mcp import Client, StdioServerParameters
from mcp.types import Implementation


class HerramientasMCP:
    def __init__(self, servidor: StdioServerParameters, exponer_recursos=True):
        self._loop = asyncio.new_event_loop()
        self._hilo = threading.Thread(target=self._loop.run_forever, daemon=True)
        self._hilo.start()
        self._listo = threading.Event()
        self._cerrar = None
        self._error_inicio = None
        self._exponer_recursos = exponer_recursos
        self._conexion = asyncio.run_coroutine_threadsafe(
            self._conectar(servidor), self._loop
        )
        if not self._listo.wait(timeout=30):
            self.cerrar()
            raise TimeoutError("El servidor MCP no estuvo listo en 30 segundos")
        if self._error_inicio is not None:
            self.cerrar()
            raise RuntimeError(f"No se pudo iniciar el cliente MCP: {self._error_inicio}") from self._error_inicio

    async def _conectar(self, servidor):
        self._cerrar = asyncio.Event()
        try:
            async with Client(
                servidor,
                client_info=Implementation(name="agente-ecorecicla-lab10", version="1.1"),
            ) as cliente:
                self._cliente = cliente
                self._tools = {tool.name: tool for tool in (await cliente.list_tools()).tools}
                self._listo.set()
                await self._cerrar.wait()
        except Exception as error:
            self._error_inicio = error
            self._listo.set()
            raise
        finally:
            self._loop.call_soon(self._loop.stop)

    def _llamar(self, coroutine):
        return asyncio.run_coroutine_threadsafe(coroutine, self._loop).result(timeout=60)

    def catalogo(self) -> dict:
        catalogo = {
            nombre: (
                f"{(tool.description or '').strip()} Parámetros: "
                f"{json.dumps(tool.input_schema.get('properties', {}), ensure_ascii=False)}"
            )
            for nombre, tool in self._tools.items()
        }
        if self._exponer_recursos:
            catalogo["leer_recurso"] = (
                "Lee un recurso MCP por URI, por ejemplo "
                "ecorecicla://demo/contexto. Parámetros: uri"
            )
        return catalogo

    def herramientas_de_escritura(self) -> set[str]:
        """Las anotaciones son pistas; esta lista solo se usa con el servidor local confiable."""
        return {
            nombre
            for nombre, tool in self._tools.items()
            if not (tool.annotations and tool.annotations.read_only_hint is True)
        }

    def leer_recurso(self, uri: str) -> str:
        resultado = self._llamar(self._cliente.read_resource(uri))
        return "\n".join(getattr(contenido, "text", "") for contenido in resultado.contents)

    def __getattr__(self, nombre):
        herramientas = self.__dict__.get("_tools", {})
        if nombre.startswith("_") or nombre not in herramientas:
            raise AttributeError(nombre)

        def invocar(**argumentos):
            resultado = self._llamar(
                self._cliente.call_tool(nombre, argumentos)
            )
            if resultado.structured_content is not None:
                contenido = json.dumps(resultado.structured_content, ensure_ascii=False)
            else:
                contenido = " ".join(
                    getattr(item, "text", "") for item in resultado.content
                )
            return ("ERROR: " if resultado.is_error else "") + contenido

        return invocar

    def cerrar(self):
        if self._cerrar is not None and not self._conexion.done():
            self._loop.call_soon_threadsafe(self._cerrar.set)
            self._conexion.result(timeout=10)
