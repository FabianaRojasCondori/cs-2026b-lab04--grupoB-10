"""Cálculo de concordancia y kappa de Cohen ponderada (cuadrática) para el modelo juez (E7)."""

import json
from pathlib import Path


def kappa_ponderada(y1: list[int], y2: list[int], min_val: int = 1, max_val: int = 5) -> float:
    """Calcula la kappa de Cohen con pesos cuadráticos entre dos evaluadores en escala [1..5]."""
    n = len(y1)
    k = max_val - min_val + 1
    matriz = [[0] * k for _ in range(k)]
    for a, b in zip(y1, y2, strict=True):
        matriz[a - min_val][b - min_val] += 1

    hist_a = [sum(matriz[i][j] for j in range(k)) for i in range(k)]
    hist_b = [sum(matriz[i][j] for i in range(k)) for j in range(k)]

    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            peso = ((i - j) ** 2) / ((k - 1) ** 2)
            esperado = (hist_a[i] * hist_b[j]) / n
            num += peso * matriz[i][j]
            den += peso * esperado
    return 1.0 - (num / den) if den > 0 else 1.0


def evaluar_ronda(registros: list[dict], titulo: str) -> None:
    print(f"\n=== {titulo} (n={len(registros)} respuestas funcionales) ===")
    pares = [
        ("liz_velazquez", "fabiana_rojas"),
        ("juez", "liz_velazquez"),
        ("juez", "fabiana_rojas"),
    ]
    print(f"{'Par comparado':<32} {'Exacto':>8} {'±1':>8} {'Kappa pond.':>12}")
    print("-" * 64)
    for a, b in pares:
        va = [r[a] for r in registros]
        vb = [r[b] for r in registros]
        exacto = sum(1 for x, y in zip(va, vb, strict=True) if x == y) / len(va)
        mas_menos_1 = sum(1 for x, y in zip(va, vb, strict=True) if abs(x - y) <= 1) / len(va)
        kp = kappa_ponderada(va, vb)
        print(f"{f'{a} vs {b}':<32} {exacto:>7.0%} {mas_menos_1:>7.0%} {kp:>12.2f}")

    desacuerdos = [
        r["id"]
        for r in registros
        if abs(r["juez"] - r["liz_velazquez"]) > 1 or abs(r["juez"] - r["fabiana_rojas"]) > 1
    ]
    print(f"Desacuerdos mayores (>1 punto): {desacuerdos if desacuerdos else 'Ninguno'}")


def main() -> None:
    ruta = Path(__file__).with_name("calificaciones.json")
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    evaluar_ronda(datos["ronda_1_inicial"], "Ronda 1: Rúbrica inicial sin penalización explícita de alucinación")
    evaluar_ronda(datos["ronda_2_recalibrada"], "Ronda 2: Rúbrica recalibrada (regla estricta sobre evidencia MCP)")


if __name__ == "__main__":
    main()

