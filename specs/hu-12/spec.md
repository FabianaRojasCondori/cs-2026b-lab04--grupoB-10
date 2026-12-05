# HU-12 · Calcular los puntos de un usuario en el mes

**Como** vecino o operador municipal de EcoRecicla AQP **quiero** calcular el total de puntos acreditados a un usuario en un mes específico
**para** consultar su avance mensual sin doble conteo de entregas.

## Criterios de aceptación (Gherkin)

Escenario: Cálculo mensual con entregas acreditadas válidas
  Dado un vecino ficticio "vecino-7" con entregas acreditadas en 2026-11
  Cuando calculo los puntos del mes 11 de 2026 para "vecino-7"
  Entonces el total suma los puntos de esas entregas
  Y cantidad_entregas refleja las entregas acreditadas del mes
  Y duplicados_omitidos es 0
  Y las entregas devueltas quedan ordenadas por fecha y entrega_id

Escenario: Acreditación duplicada de la misma entrega (seguridad e idempotencia, ISSUE-01 / ADR-007)
  Dado que la cola outbox reintenta la entrega "sol-001" para "vecino-7" (incluso con espacios externos o un monto distinto en el reintento)
  Cuando calculo los puntos del mes 11 de 2026 para "vecino-7"
  Entonces "sol-001" se acredita una sola vez reutilizando CuentaPuntos con el monto del primer registro
  Y duplicados_omitidos incrementa por cada reintento ignorado

Escenario: Exclusión de entregas no acreditadas y de otros vecinos o meses
  Dado entregas en estados "Pendiente", "Asignada", "Recogida", "Pesada" y "Cancelada", además de entregas de otro vecino u otro mes
  Cuando calculo los puntos del mes 11 de 2026 para "vecino-7"
  Entonces ninguna de esas entregas suma puntos ni aparece en el resumen

Escenario: Vecino sin entregas acreditadas en el periodo
  Dado que "vecino-9" no tiene entregas acreditadas en 2026-11
  Cuando calculo los puntos del mes 11 de 2026 para "vecino-9"
  Entonces total_puntos es 0, cantidad_entregas es 0, duplicados_omitidos es 0 y entregas es una tupla vacía

Escenario: Validación de parámetros inválidos
  Cuando el mes está fuera de 1..12 (o es booleano/no entero), el año está fuera de 2000..2100 (o es booleano/no entero) o vecino_id está vacío o es None
  Entonces se lanza ValueError con un mensaje claro

Escenario: Validación de entregas malformadas e inmutabilidad de entrada
  Cuando una entrega del periodo tiene entrega_id vacío o puntos <= 0 (o booleano)
  Entonces se lanza ValueError con un mensaje claro
  Y la colección original de entregas pasada por quien llama no se modifica

## Fuera de alcance
Canje de puntos, persistencia en base de datos o archivos, envío de notificaciones por WhatsApp/SMS, exportación a CSV/PDF y modificación de tarifas por distrito (`src/puntos/distritos.py`).

## Restricciones
- Respetar los contratos de `.importlinter` (`FF-01` y `FF-02`: `src.puntos` no importa `src.solicitudes`).
- Reutilizar `CuentaPuntos` (`src/puntos/cuenta.py`) para garantizar la regla única de no duplicación (`ISSUE-01`).
- Sin dependencias nuevas fuera de `calidad/dependencias_aprobadas.txt` y usando solo datos ficticios.
