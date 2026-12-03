# Auditoría de Seguridad MCP — EcoRecicla AQP

## 1. Reglas Implementadas en `cliente/auditar.py`
Además de las validaciones base (`readOnlyHint`, descripciones mínimas y límite de herramientas de escritura), se programaron **2 reglas nuevas**:
1. **Control de longitud en cadenas (`NUEVA-REGLA-1`):** Verifica que todo parámetro de tipo `string` (que no sea `enum`) declare explícitamente `maxLength` en su `input_schema` para mitigar inyección de payloads extensos o desbordamiento de contexto.
2. **Declaración explícita de destructividad (`NUEVA-REGLA-2`):** Exige que toda herramienta con `read_only_hint=False` defina explícitamente `destructive_hint` (`True` o `False`) para evitar ambigüedad en las políticas de aprobación del cliente.

## 2. Resultados de Ejecución (`python agentes/mcp/cliente/auditar.py`)

### A. Servidor Propio (`servidor_mcp/ecorecicla_mcp.py`)
* **Herramientas inspeccionadas:** 3
* **Estado:** `APROBADO (0 hallazgos de seguridad)`
* **Detalle:** Las herramientas de consulta declaran `read_only_hint=True`, la única herramienta de escritura declara `read_only_hint=False` y `destructive_hint=False`, y todos los parámetros de texto cuentan con restricciones de longitud (`Field(max_length=...)`).

### B. Servidor de Terceros (`terceros/clima_mcp.py`)
* **Herramientas inspeccionadas:** 2 (`consultar_clima`, `limpiar_cache_clima`)
* **Estado:** `5 HALLAZGO(S) DETECTADO(S)`
  * `[ALTO] 'consultar_clima': no declara readOnlyHint.`
  * `[NUEVA-REGLA-1] 'consultar_clima': parámetro string 'ciudad' sin maxLength.`
  * `[NUEVA-REGLA-1] 'consultar_clima': parámetro string 'unidades' sin maxLength.`
  * `[NUEVA-REGLA-1] 'limpiar_cache_clima': parámetro string 'ruta' sin maxLength.`
  * `[NUEVA-REGLA-2] 'limpiar_cache_clima': escritura sin destructiveHint explícito.`

## 3. Lista de Verificación de Seguridad
* [x] **Principio de mínimo privilegio:** Solo 1 herramienta de escritura controlada en el servidor propio; el resto son de solo lectura.
* [x] **Validación de entrada y rutas:** Todos los strings tienen `maxLength` y se rechazan rutas fuera de alcance (`..`) mediante `ToolError`.
* [x] **Aprobación humana (Human-in-the-Loop):** Las operaciones de escritura requieren confirmación explícita antes de ejecutarse.
* [x] **Contención de servidores externos:** Los servidores de terceros (`clima_mcp.py`) son auditados estáticamente antes de habilitarse en el cliente.