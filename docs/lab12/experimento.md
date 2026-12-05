# E6 · Mini experimento cruzado de productividad (EcoRecicla AQP)

En el diseño cruzado sobre tres tareas equivalentes (`T-A`: conteo por estado, `T-B`: filtrado por umbral mínimo y `T-C`: promedio de puntos acreditados) ejecutado por los tres integrantes del equipo, el modo asistido con IA promedió **8.3 minutos** (1.7 iteraciones por tarea), frente a **11.0 minutos** en el desarrollo manual sin IA, logrando una reducción del **24.5 %** en el tiempo total.
Sin embargo, al evaluar la calidad inicial antes de aplicar correcciones, las implementaciones manuales sin IA aprobaron **8/8 compuertas** desde el primer intento (0 defectos), mientras que las propuestas iniciales de la IA promediaron **7.3/8 compuertas** (fallando en dos casos por omitir el rechazo explícito de valores booleanos en Python).
Estos resultados respaldan el informe **DORA (2025)**: la IA acelera la generación inicial de código, pero no garantiza estabilidad por sí sola y depende directamente de las compuertas automatizadas del equipo para contener defectos.
Asimismo, coinciden con los hallazgos de **METR (2025)** (Becker et al.): aunque aquí existió un ahorro neto por tratarse de funciones pequeñas y aisladas, el tiempo invertido en revisar, detectar los casos borde omitidos y re-iterar confirma por qué en tareas complejas la sobrecarga de revisión puede neutralizar la ganancia de velocidad.
En las seis ejecuciones se cumplió la regla de comprensión total del código antes de dar por cerrada cada tarea.

**Limitaciones del experimento:**
1. **Muestra pequeña:** participaron los 3 integrantes del grupo ejecutando 1 tarea por modo ($n = 6$ observaciones), lo que impide generalizar estadísticamente.
2. **Tareas distintas:** aunque se diseñaron con complejidad similar (`CC <= 4`), `T-A`, `T-B` y `T-C` evalúan estructuras de retorno y validaciones diferentes.
3. **Efecto de aprendizaje:** ejecutar la segunda ronda familiariza al desarrollador con `EntregaPuntos` y con `calidad/verificar.py`, reduciendo los tiempos posteriores.