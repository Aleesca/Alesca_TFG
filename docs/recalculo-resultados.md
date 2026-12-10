# Propuesta para evitar recálculos en U-45

Git conserva el código y las versiones de la copia portable. SQLite conserva los resultados publicados. La decisión de repetir una simulación depende de los valores que recibe y del comportamiento del modelo que los procesa.

## Qué ocurre hoy

- [`verificar`](../scripts/infra/gestionar_datos.py#L52) comprueba la integridad del almacén, las huellas y la equivalencia de los documentos reconstruidos. Esa comprobación sigue siendo necesaria para recuperar y validar la copia portable.
- [`vigencia`](../scripts/infra/gestionar_datos.py#L311) informa de diferencias en las dependencias declaradas. La consulta global comprueba referencias directas. La consulta de un documento también sigue los derivados que declaran huellas. Ambos modos terminan sin ejecutar productores. `--solo-datos` excluye las discrepancias de código y las rutas ausentes.
- Los productores de [intralogística](../scripts/simulacion/dimensionar_intralogistica_u45.py#L1456) y [muelles](../scripts/simulacion/dimensionar_muelles_des_u45.py#L217) incluyen en el documento de salida las huellas completas de sus entradas. Si se regenera solo para actualizar una huella, la salida cambia incluso cuando conserva los mismos valores técnicos. El siguiente consumidor puede entonces pedir otra revisión por el mismo cambio editorial.
- El test de [reproducibilidad de intralogística](../tests/simulacion/test_intralogistica_automatizada_u45.py#L174) ejecuta el cálculo completo y compara el documento entero. Desde `e81b9ac`, ese test y el equivalente de cobertura de turno están marcados como `slow`. Las [pruebas rápidas](../tests/README.md#cómo-ejecutar) excluyen esas campañas, pero la [prueba del resultado publicado de muelles](../tests/simulacion/test_dimensionar_muelles_des_u45.py#L191) todavía compara un bloque con huellas completas.

## Cuándo ejecutar

| Cambio | Trabajo necesario |
| --- | --- |
| Prosa, formato o una métrica que el consumidor no lee | Conservar el cálculo de ese consumidor. Revisar la presentación o el esquema si se editaron. |
| Valor, unidad, ID, orden o condición que el consumidor utiliza y que cambia su entrada efectiva | Ejecutar el cálculo afectado. Revisar en cada consumidor directo qué valores publicados cambiaron antes de ejecutar el siguiente. |
| Modelo, motor importado, muestreo, parámetros, semilla, número de réplicas, horizonte o dependencia de ejecución que puede alterar el resultado | Ejecutar la campaña afectada con su configuración de publicación y comprobar sus resultados. Una refactorización de efecto incierto requiere la regresión del cálculo afectado. |
| Falta un resultado o una entrada, cambió el esquema de una entrada o no se puede acreditar la equivalencia | Revisar primero la entrada o el resultado intermedio. Ejecutar el productor afectado si el resultado falta o la equivalencia no puede verificarse con el registro disponible. |
| Cambio exclusivo de un campo publicado que no interviene en la simulación | Actualizar ese campo, sus validaciones y los consumidores que lo usan. Conservar la campaña si las entradas efectivas siguen siendo las mismas. |

Un cambio de commit sirve para localizar código y datos que conviene revisar. Git versiona el `.sqlite.gz` como un binario completo y puede haber cambios locales antes del commit. Para comprobar un dato hay que comparar el valor de la copia de referencia con el de la copia de trabajo. Una coincidencia de huellas declaradas tampoco cubre código o dependencias que el productor nunca registró.

Por ejemplo, intralogística usa `MotorManutencion` y construye una referencia determinista para el contraste del núcleo. Esta referencia también consulta los tiempos de ruta y el recuento de puestos. Revisar esas entradas antes de reutilizar el contraste. [Contraste del núcleo](../scripts/simulacion/dimensionar_intralogistica_u45.py#L775) · [Referencia determinista](../scripts/simulacion/simulacion_determinista/simulacion_determinista.py#L22)

Si una entrada se obtiene de otro cálculo, hay que resolver primero los cambios efectivos de ese productor. Comparar un resultado intermedio todavía sin actualizar con el resultado anterior puede dar una coincidencia engañosa. Una vez actualizado o revisado, se detiene la propagación en cada consumidor que sigue recibiendo los mismos valores.

## Piloto propuesto

Empezar por el [DES de muelles](../scripts/simulacion/dimensionar_muelles_des_u45.py#L129). Su lectura de entradas ya está separada de `ejecutar_campana`. Reutilizar esa preparación para comparar directamente los argumentos efectivos con los de la publicación en SQLite (`entradas_repositorio`, `horizonte_simulacion` y `semilla`). Revisar aparte las entradas que solo completan el informe. Para el piloto basta una comprobación local previa que indique qué cambió y una ejecución explícita cuando corresponda.

- **Intralogística → muelles.** El motor recibe los minutos por lote de `S-01` y `S-02`, los minutos diarios de carga auxiliar y los lotes auxiliares diarios. El lector los prepara a partir de horas, jornadas y citas. Comparar los argumentos tal como llegan al motor, con la conversión y el redondeo que ya aplica el lector. La geometría de la playa y los campos de decisión publicados siguen teniendo sus propias comprobaciones. [Lector](../scripts/simulacion/dimensionar_muelles_des_u45.py#L129) · [Llamada al motor](../scripts/simulacion/dimensionar_muelles_des_u45.py#L801)
- **Intralogística → cobertura de turno.** Cobertura usa la dotación residual, el resumen del parque y cifras por subflota. Un cambio de la dotación puede exigir actualizar cobertura aunque la carga que recibe el DES de muelles siga igual. [Conciliación de cobertura](../scripts/plantilla/simular_cobertura_turno_u45.py#L789)
- **Cobertura de turno → muelles.** La dotación conciliada se copia al informe de muelles. El número de operarios que utiliza el motor se define en cada escenario. Si cambia la dotación de cobertura, revisar la coherencia entre el informe y el modelo antes de actualizar la publicación. [Escenarios](../scripts/simulacion/dimensionar_muelles_des_u45.py#L80) · [Dotación publicada](../scripts/simulacion/dimensionar_muelles_des_u45.py#L1130)
- **Muelles → coste de nave.** El coste lee, entre otros campos, el número y desglose de muelles, el estado de la decisión y las plazas de espera. Revisar todos esos campos antes de reutilizar el cálculo de coste. [Lector de costes](../scripts/fabricacion/calcular_costes_emplazamiento_nave.py#L152)

Para el primer piloto, revisar con Git el productor, los módulos de citas y maniobras, el muestreo y las estadísticas desde la publicación de referencia, incluidos los cambios locales. Comprobar también las versiones efectivas de Python y NumPy. La configuración de la campaña incluye `--dias`, `--replicas`, calentamiento, escenarios y semilla. El comando admite publicar una corrida abreviada, de modo que conviene verificar la configuración antes de aceptar un resultado como referencia. Si faltan entradas históricas suficientes para respaldar la comparación, la primera campaña completa establece la referencia. Las huellas de procedencia siguen describiendo lo que se usó al calcular y se conservan cuando se reutiliza el resultado.

## Cómo comprobar que se evita trabajo

Al ejecutar el lector actual con una copia en memoria del documento de intralogística, vaciar `fuentes_sha256` dejó iguales los cuatro argumentos de carga. Aumentar una hora anual en `S-01` sí cambió el tiempo por lote que recibe el motor. La comprobación usó el lector real y terminó sin ejecutar la campaña. El piloto aún debe demostrar cuándo se omite la ejecución desde el comando de producción.

1. Repetir la verificación con una edición editorial o con un cambio limitado a `fuentes_sha256` del resultado de intralogística. Debe haber cero llamadas a la campaña de muelles y cero reescrituras de su resultado si tampoco cambió ningún campo publicado de muelles.
2. Cambiar una carga que llegue al motor, por ejemplo `S-01` lo suficiente para alterar sus minutos por lote. La comprobación debe pedir exactamente una campaña de muelles. Si después se mantienen los valores que toma el lector de costes, el cálculo de costes se conserva.
3. Cambiar la semilla o el código de muestreo y comprobar que se pide una campaña aunque los documentos de entrada sean iguales. Una entrada obligatoria ausente o un resultado intermedio pendiente de revisión deben impedir reutilizar el resultado.
4. Mantener las comprobaciones rápidas del resultado publicado. La prueba de muelles actual cubre invariantes de la publicación y casos cortos del motor. El piloto necesita además un contraste deliberado de la campaña completa con el resultado publicado cuando cambie el modelo. Verificar los resultados técnicos, el contrato de salida y la procedencia histórica con comprobaciones propias. Registrar el número de campañas y escrituras antes y después en estos mismos casos.

Esta propuesta se limita al piloto. Si el mismo patrón resulta útil en más productores, se puede decidir con esas mediciones qué comprobación merece compartirse.
