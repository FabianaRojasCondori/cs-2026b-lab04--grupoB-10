# Lista de verificación para revisar código asistido por IA (EcoRecicla AQP)
- [ ] El cambio implementa SOLO la tarea pedida y coincide con `spec.md` (criterios de aceptación).
- [ ] Las pruebas se escribieron antes y fallaban; ninguna prueba existente fue modificada.
- [ ] Reutiliza funciones y entidades del proyecto (por ejemplo, `CuentaPuntos`, `fabrica_estandar`, `planificar_ruta`) en lugar de duplicar reglas de negocio.
- [ ] Respeta las fronteras de `.importlinter` (`FF-01` y `FF-02`).
- [ ] Ninguna dependencia nueva fuera de `calidad/dependencias_aprobadas.txt` (¿existe realmente el paquete?).
- [ ] Sin `shell=True`, `eval`, `exec`, rutas o SQL armados con datos externos, ni secretos o datos personales reales.
- [ ] El equipo entiende y puede explicar cada línea (si no, no se fusiona).
- [ ] Compuertas de calidad (`calidad/verificar.py`, `lint-imports`, `pytest`) en verde en la integración continua.
- [ ] El commit o PR indica la asistencia de IA (por ejemplo, línea `Asistencia-IA:` o `Co-authored-by`).
