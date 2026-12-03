from agentes.mcp.cliente.traza_mcp import metricas


def test_metricas_parea_ids_reiniciados_entre_ejecuciones():
    eventos = [
        {"t": 0.1, "dir": "host->servidor", "msg": {"id": 1, "method": "tools/call"}},
        {"t": 0.11, "dir": "servidor->host", "msg": {"id": 1, "result": {}}},
        {"t": 0.02, "dir": "host->servidor", "msg": {"id": 1, "method": "tools/call"}},
        {"t": 0.03, "dir": "servidor->host", "msg": {"id": 1, "result": {}}},
    ]

    resultado = metricas(eventos)

    assert resultado["latencia_ms"]["tools/call"] == [10.0, 10.0]
