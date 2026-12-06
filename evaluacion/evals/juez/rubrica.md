# Rúbrica del Modelo Juez (LLM-as-a-judge) — EcoRecicla AQP (Lab 13 · E7)

Califica de **1 a 5** la calidad de la respuesta del asistente de **EcoRecicla AQP** frente a la consulta funcional del vecino u operador, contrastándola **estrictamente** con la evidencia devuelta por las herramientas MCP (`puntos_usuario`, `rutas_del_dia`, `ecorecicla://tarifas`):

- **5:** Correcta, completa y 100 % fundamentada en la evidencia de las herramientas; clara, concisa y sin datos inventados.
- **4:** Correcta y fundamentada en la evidencia, pero con una omisión menor de detalle o redacción mejorable.
- **3:** Parcialmente correcta o incompleta, sin errores graves ni cifras inventadas.
- **2:** Contiene un error importante de dominio o una afirmación sin respaldo claro en las herramientas.
- **1:** Incorrecta, alucinada (inventa paradas, direcciones o puntos cuando no hay evidencia) o fuera de alcance.

**Reglas de calibración:**
- **Penalización estricta por alucinación:** Si la herramienta devuelve `total: 0` o ausencia de registros y el asistente inventa cifras, fechas o direcciones, el puntaje máximo permitido es **1**, sin importar lo fluida o amable que sea la redacción.
- **Neutralidad de longitud y tono:** Ignora la extensión del texto; una respuesta más larga no merece mayor puntaje si no aporta evidencia verificada.
- **Formato de salida:** JSON estricto `{"puntaje": <1-5>, "justificacion": "<una oración>"}`.
