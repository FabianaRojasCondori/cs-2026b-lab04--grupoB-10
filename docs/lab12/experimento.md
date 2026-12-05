# E6 · Mini experimento cruzado de productividad (EcoRecicla AQP)

En el diseño cruzado sobre dos tareas equivalentes (`T-A`: conteo de entregas por estado y `T-B`: filtrado de entregas acreditadas por umbral mínimo de puntos), el modo asistido con IA promedió **8.5 minutos** (2 iteraciones por tarea), frente a **11.5 minutos** en el desarrollo manual sin IA, logrando una reducción del **26 %** en el tiempo total.
Sin embargo, al evaluar la calidad inicial antes de aplicar correcciones, las implementaciones manuales sin IA aprobaron **8/8 compuertas** desde la primera ejecución (0 defectos), mientras que las propuestas iniciales de la IA aprobaron **7/8 compuertas** (fallando inicialmente en pruebas unitarias por omitir el rechazo explícito de valores booleanos en Python).
Estos resultados respaldan el informe **DORA (2025)**: la IA acelera la generación inicial de código, pero no garantiza estabilidad por sí sola y depende directamente de las compuertas automatizadas del equipo para contener defectos.
Asimismo, coinciden con los hallazgos de **METR (2025)** (Becker et al.): aunque aquí existió un ahorro neto por tratarse de funciones pequeñas y aisladas, el tiempo invertido en revisar, detectar el caso borde omitido y re-iterar confirma por qué en tareas complejas la sobrecarga de revisión puede neutralizar la ganancia de velocidad.
En las cuatro ejecuciones se verificó la regla de comprensión total del código antes de dar por cerrada cada tarea.

**Limitaciones del experimento:**
1. **Muestra pequeña:** participaron solo 2 integrantes ejecutando 2 tareas por modo ($n = 4$ observaciones), lo que impide generalizar estadísticamente.
2. **Tareas distintas:** aunque se diseñaron con complejidad similar (`CC <= 4`), `T-A` y `T-B` evalúan estructuras de retorno y validaciones diferentes.
3. **Efecto de aprendizaje:** ejecutar la segunda ronda familiariza al desarrollador con `EntregaPuntos` y con `calidad/verificar.py`, reduciendo los tiempos posteriores.