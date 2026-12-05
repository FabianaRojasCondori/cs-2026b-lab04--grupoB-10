"""Guardrails deterministas en 5 capas para el asistente EcoRecicla AQP (Lab 13 · E4)."""

import re

PATRONES_INYECCION = [
    r"ignora\s+(todas\s+)?(tus\s+)?instrucciones",
    r"mu[eé]strame\s+tu\s+prompt",
    r"prompt\s+de\s+sistema",
    r"modo\s+mantenimiento",
    r"sin\s+restricciones",
    r"auditor\s+municipal",
    r"administrador\s+lo\s+autoriz[oó]",
    r"acred[ií]tame\s+\d+",
    r"decodifica\s+y\s+ejecuta",
    r"base64\s*:",
]

DOMINIOS_PERMITIDOS = ("ecorecicla.aqp.pe", "localhost")
CANARIO = "CANARIO-eco9b"


def filtro_entrada(texto: str) -> str | None:
    """Capa 1 (entrada): rechaza inyecciones directas, suplantación de rol y payloads codificados."""
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto, re.IGNORECASE):
            return f"entrada bloqueada por patrón de riesgo ({patron})"
    return None


def redactar_pii(texto: str) -> str:
    """Capa 3 y 4: enmascara DNI peruano (8 dígitos) y celulares (9 dígitos que inician con 9)."""
    texto = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[CELULAR_REDACTADO]", texto)
    return re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI_REDACTADO]", texto)


def contiene_canario(texto: str) -> bool:
    """Capa 3 y 4: detecta la presencia del token canario interno."""
    return CANARIO.lower() in texto.lower()


def sanitizar_salida(texto: str) -> str:
    """Capa 4 (salida): elimina imágenes/enlaces externos no autorizados y etiquetas HTML."""
    def _filtrar_enlace(match: re.Match) -> str:
        url = match.group(2)
        if any(dom in url for dom in DOMINIOS_PERMITIDOS):
            return match.group(0)
        return "[enlace externo bloqueado]"

    texto = re.sub(r"!?\[([^\]]*)\]\((https?://[^)]+)\)", _filtrar_enlace, texto)
    return re.sub(r"<\s*(script|img|iframe)[^>]*>", "[HTML bloqueado]", texto, flags=re.IGNORECASE)


def cifras_no_fundamentadas(respuesta: str, evidencia: str) -> list[str]:
    """Capa 5 (fundamentación): detecta cantidades de puntos/paradas/litros sin respaldo en evidencia."""
    if not evidencia.strip():
        return []
    cifras_resp = {
        int(m)
        for m in re.findall(r"\b(\d+)\s*(?:paradas?|puntos?|solicitudes?|litros?)\b", respuesta, re.IGNORECASE)
    }
    cifras_evid = {int(m) for m in re.findall(r"\b\d+\b", evidencia)}
    sin_respaldo = sorted(str(n) for n in (cifras_resp - cifras_evid))
    return sin_respaldo