"""Resume el tráfico capturado por el espía en una secuencia Mermaid y métricas."""
import collections
import json
import pathlib
from collections import deque


RAIZ = pathlib.Path(__file__).resolve().parents[1]
ARCHIVO = RAIZ / "trazas" / "mcp_trafico.jsonl"


def cargar(archivo=ARCHIVO):
    return [json.loads(linea) for linea in archivo.open(encoding="utf-8")]


def a_mermaid(eventos, herramientas_con_aprobacion=("registrar_solicitud",)) -> str:
    lineas = [
        "sequenceDiagram",
        "    autonumber",
        "    actor U as Humano",
        "    participant A as Agente (host MCP)",
        "    participant S as Servidor MCP EcoRecicla",
    ]
    for evento in eventos:
        mensaje = evento["msg"]
        if evento["dir"] == "host->servidor" and "method" in mensaje:
            parametros = mensaje.get("params") or {}
            nombre = parametros.get("name") or parametros.get("uri") or ""
            if nombre in herramientas_con_aprobacion:
                lineas.append(
                    f"    Note over A: Política local solicita aprobación previa para {nombre}"
                )
            lineas.append(f"    A->>S: {mensaje['method']} {nombre}".rstrip())
        elif evento["dir"] == "servidor->host" and "id" in mensaje:
            resultado = mensaje.get("result", {})
            if "error" in mensaje or resultado.get("isError"):
                lineas.append("    S--xA: Error (isError=true)")
            elif "tools" in resultado:
                lineas.append(f"    S-->>A: {len(resultado['tools'])} herramientas descubiertas")
            else:
                lineas.append("    S-->>A: Resultado")
    return "\n".join(lineas)


def metricas(eventos) -> dict:
    solicitudes = collections.defaultdict(deque)
    for evento in eventos:
        mensaje = evento["msg"]
        if evento["dir"] == "host->servidor" and "id" in mensaje:
            solicitudes[mensaje["id"]].append(evento)

    latencias = collections.defaultdict(list)
    errores = 0
    for evento in eventos:
        mensaje = evento["msg"]
        if evento["dir"] != "servidor->host" or not solicitudes[mensaje.get("id")]:
            continue
        solicitud = solicitudes[mensaje["id"]].popleft()
        latencias[solicitud["msg"]["method"]].append(
            round((evento["t"] - solicitud["t"]) * 1000, 1)
        )
        resultado = mensaje.get("result", {})
        errores += bool(resultado.get("isError") or "error" in mensaje)
    return {
        "mensajes": len(eventos),
        "errores": errores,
        "latencia_ms": dict(latencias),
        "bytes": sum(
            len(
                json.dumps(
                    evento["msg"], ensure_ascii=False, separators=(",", ":")
                ).encode("utf-8")
            )
            for evento in eventos
        ),
    }


if __name__ == "__main__":
    eventos = cargar()
    (RAIZ / "trazas" / "mcp_trafico.mmd").write_text(
        a_mermaid(eventos), encoding="utf-8"
    )
    print(json.dumps(metricas(eventos), ensure_ascii=False, indent=2))
