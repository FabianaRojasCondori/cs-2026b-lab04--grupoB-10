"""Proxy stdio MCP que registra el tráfico JSON-RPC real."""
import json
import os
import pathlib
import subprocess
import sys
import threading
import time


RAIZ = pathlib.Path(__file__).resolve().parents[1]
LOG = pathlib.Path(
    os.environ.get(
        "ECORECICLA_MCP_TRAFFIC_LOG",
        str(RAIZ / "trazas" / "mcp_trafico.jsonl"),
    )
)
LOG.parent.mkdir(parents=True, exist_ok=True)
t0 = time.perf_counter()
candado = threading.Lock()
servidor = subprocess.Popen(
    [sys.executable, *sys.argv[1:]],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
)


def registrar(direccion, linea):
    try:
        mensaje = json.loads(linea)
    except (ValueError, UnicodeDecodeError):
        return
    with candado, LOG.open("a", encoding="utf-8") as archivo:
        archivo.write(
            json.dumps(
                {
                    "t": round(time.perf_counter() - t0, 4),
                    "dir": direccion,
                    "msg": mensaje,
                },
                ensure_ascii=False,
            )
            + "\n"
        )


def servidor_a_host():
    for linea in servidor.stdout:
        registrar("servidor->host", linea)
        sys.stdout.buffer.write(linea)
        sys.stdout.buffer.flush()


threading.Thread(target=servidor_a_host, daemon=True).start()
for linea in sys.stdin.buffer:
    registrar("host->servidor", linea)
    servidor.stdin.write(linea)
    servidor.stdin.flush()
servidor.stdin.close()
servidor.wait()
