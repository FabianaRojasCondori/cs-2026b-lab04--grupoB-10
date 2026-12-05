# Tareas · HU-12 (una tarea = un commit pequeño y verificable)

- [x] T1. Escribir las pruebas de los 6 escenarios de HU-12 en `tests/test_puntos_mes.py` y verificar que FALLAN (ROJO).
- [x] T2. Crear `src/puntos/mensual.py` con `EntregaPuntos`, `ResumenMensualPuntos` y `_validar_parametros` hasta pasar las pruebas de validación de parámetros.
- [x] T3. Implementar `_es_entrega_del_periodo`, `_validar_entrega` y `calcular_puntos_mes` reutilizando `CuentaPuntos.acreditar()` hasta pasar toda la suite (VERDE).
- [ ] T4. Ejecutar `python calidad/verificar.py src.puntos.mensual`, actualizar `.github/workflows/calidad.yml` y documentar la sesión en `docs/lab12/sesion-ia.md`.
- [ ] T5. Abrir el Pull Request, comparar revisión de IA y revisión humana con `calidad/revision_pr.md` y fusionar con CI en verde (Parte B / E4).
