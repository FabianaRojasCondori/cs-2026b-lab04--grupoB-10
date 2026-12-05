"""Compuertas de calidad para código asistido por IA: la IA propone, las compuertas verifican.

Uso: python calidad/verificar.py src.puntos.mensual   (código de salida 1 si alguna falla)
"""
import ast
import importlib.util
import json
import os
import pathlib
import re
import subprocess
import sys

RAIZ = pathlib.Path(__file__).resolve().parents[1]
APROBADAS = {
    linea.strip()
    for linea in (RAIZ / "calidad/dependencias_aprobadas.txt").read_text(encoding="utf-8").splitlines()
    if linea.strip() and not linea.startswith("#")
}
UMBRAL_COBERTURA = 85
RANGOS = "ABCDEF"


def correr(cmd, **kw):
    return subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, **kw)


def g_dependencias(archivo):
    arbol = ast.parse(archivo.read_text(encoding="utf-8"))
    usados = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                usados.add(alias.name.split(".")[0])
        elif isinstance(nodo, ast.ImportFrom) and nodo.level == 0 and nodo.module:
            usados.add(nodo.module.split(".")[0])
    malos = sorted(u for u in usados if u not in APROBADAS)
    detalle = f"no aprobadas: {', '.join(malos)}" if malos else f"{len(usados)} importaciones aprobadas"
    return not malos, detalle


def g_pruebas(modulo, archivo):
    (RAIZ / "trazas").mkdir(parents=True, exist_ok=True)
    rel = archivo.relative_to(RAIZ)
    rel_posix = rel.as_posix()
    es_hu12 = (
        (modulo == "src.puntos.mensual" or modulo.startswith("borrador_ia."))
        and (RAIZ / "tests/test_puntos_mes.py").exists()
    )
    objetivo = "tests/test_puntos_mes.py" if es_hu12 else "tests"
    etiqueta = "Pruebas (HU-12)" if es_hu12 else "Pruebas (proyecto)"
    r = correr(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "--no-header",
            "-p",
            "no:cacheprovider",
            objetivo,
            f"--cov={rel.parent.as_posix()}",
            "--cov-report=json:trazas/.cov.json",
        ],
        env={**os.environ, "MODULO": modulo},
    )
    lineas = r.stdout.strip().splitlines() or r.stderr.strip().splitlines() or ["?"]
    resumen = lineas[-1]
    pasadas = int(m.group(1)) if (m := re.search(r"(\d+) passed", resumen)) else 0
    fallidas = int(m.group(1)) if (m := re.search(r"(\d+) (failed|error)", resumen)) else 0
    cov = 0.0
    try:
        datos = json.loads((RAIZ / "trazas/.cov.json").read_text(encoding="utf-8"))["files"]
        cov = next(
            (v["summary"]["percent_covered"] for k, v in datos.items() if pathlib.Path(k).as_posix().endswith(rel_posix)),
            0.0,
        )
    except (OSError, KeyError, StopIteration):
        pass
    ok_p = fallidas == 0 and pasadas > 0
    detalle_p = f"{pasadas} pasan, {fallidas} fallan" + ("" if pasadas or fallidas else f" ({resumen[:60]})")
    return (
        etiqueta,
        (ok_p, detalle_p, pasadas, fallidas),
        (cov >= UMBRAL_COBERTURA, f"{cov:.0f} % (mínimo {UMBRAL_COBERTURA} %)", cov),
    )


def g_ruff(archivo):
    r = correr([sys.executable, "-m", "ruff", "check", "--output-format=json", str(archivo)])
    n = len(json.loads(r.stdout or "[]"))
    return n == 0, f"{n} hallazgo(s)", n


def g_bandit(archivo):
    r = correr([sys.executable, "-m", "bandit", "-q", "-f", "json", str(archivo)])
    res = json.loads(r.stdout or "{}").get("results", [])
    detalle = ", ".join(sorted({f"{x['test_id']} ({x['issue_severity']})" for x in res}))
    return not res, (detalle or "sin hallazgos"), len(res)


def g_radon(archivo):
    r = correr([sys.executable, "-m", "radon", "cc", "-j", str(archivo)])
    bloques = next(iter(json.loads(r.stdout or "{}").values()), [])
    peor = max((b["rank"] for b in bloques), default="A", key=RANGOS.index)
    cc = max((b["complexity"] for b in bloques), default=0)
    return RANGOS.index(peor) <= 1, f"máximo {peor} (CC={cc})", cc


def g_secretos(archivo):
    t = archivo.read_text(encoding="utf-8")
    hallados = re.findall(r"(sk-[A-Za-z0-9]{16,}|AKIA[0-9A-Z]{16}|(?i:api[_-]?key|password)\s*=\s*['\"][^'\"]+)", t)
    return not hallados, f"{len(hallados)} posible(s) secreto(s)"

def g_arquitectura():
    r = correr([sys.executable, "-m", "importlinter.cli"])
    salida = f"{r.stdout}\n{r.stderr}"
    match = re.search(r"Contracts:\s*(\d+)\s*kept,\s*(\d+)\s*broken", salida)
    if match:
        kept, broken = int(match.group(1)), int(match.group(2))
        return broken == 0 and kept > 0, f"{kept} kept, {broken} broken"
    return r.returncode == 0, "contratos verificados"

def verificar(modulo):
    spec = importlib.util.find_spec(modulo)
    archivo = pathlib.Path(spec.origin) if spec and spec.origin else None
    if archivo is None:
        sys.exit(f"No existe el módulo {modulo}")
    etiqueta_pruebas, pruebas, cobertura = g_pruebas(modulo, archivo)
    compuertas = {
        "Dependencias aprobadas": g_dependencias(archivo),
        etiqueta_pruebas: pruebas,
        "Cobertura": cobertura,
        "Ruff (estilo y errores)": g_ruff(archivo),
        "Bandit (seguridad)": g_bandit(archivo),
        "Radon (complejidad)": g_radon(archivo),
        "Secretos en el código": g_secretos(archivo),
        "Arquitectura (.importlinter)": g_arquitectura(),
    }
    print(f"\nCompuertas de calidad · {modulo}")
    for nombre, (ok, detalle, *_) in compuertas.items():
        print(f"  [{'PASA' if ok else 'FALLA'}] {nombre:<24} {detalle}")
    aprobadas = sum(ok for ok, *_ in compuertas.values())
    print(f"  Resultado: {aprobadas}/{len(compuertas)} compuertas aprobadas")
    (RAIZ / "trazas").mkdir(parents=True, exist_ok=True)
    salida = RAIZ / "trazas" / f"calidad_{modulo.split('.')[-1]}.json"
    salida.write_text(
        json.dumps(
            {
                k: {"ok": v[0], "detalle": v[1], "valor": v[2] if len(v) > 2 else None}
                for k, v in compuertas.items()
            },
            ensure_ascii=False,
            indent=1,
        ),
        encoding="utf-8",
    )
    return aprobadas == len(compuertas)


if __name__ == "__main__":
    sys.path.insert(0, str(RAIZ))
    if len(sys.argv) < 2:
        sys.exit("Uso: python calidad/verificar.py <modulo>")
    sys.exit(0 if verificar(sys.argv[1]) else 1)
