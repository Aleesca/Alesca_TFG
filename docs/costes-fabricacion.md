# Costes de fabricación

## Función y estado

Este documento fija el marco de partida para el estudio de costes de fabricación
del TFG. Define la frontera del estudio, las capas y bloques de coste, las reglas
para evitar duplicidades, los criterios de trazabilidad de datos y estimaciones,
y el orden en que se abordarán los entregables siguientes.

**Estado:** marco normativo inicial (decisión vigente). No calcula importes en
euros, no introduce fórmulas detalladas ni claves cerradas de reparto, no
ejecuta búsquedas de precios y no modifica `TFG_Memoria/`.

## Condiciones vigentes de partida

El estudio económico se apoya en decisiones ya cerradas en sus documentos dueños
y no las reabre:

- **Emplazamiento único:** parcela `I-12` de Tarancón (Cuenca), adoptada como
  emplazamiento vigente en la
  [definición del emplazamiento](definicion-emplazamiento.md#estado-de-la-decisión).
  La exclusión del proyecto de nave y de los costes de obra recogida en aquel
  documento pertenece a la fase de cribado de parcelas y no impide estimar aquí
  el bloque de emplazamiento y nave sin reabrir la elección de Tarancón.
- **Distribución y plantilla:** configuración interior comercial `U-45` en la
  [distribución en planta](distribucion-planta.md) y dotación simultánea en el
  [dimensionado de plantilla](dimensionado-plantilla.md). El análisis de costes
  no bloquea las relaciones funcionales ni el encaje de `U-45`.
- **Escenario único de producción:** `V300000` (`300.000` piezas buenas/año por
  familia; `303.461` entradas por familia con la hipótesis `η = 0,9906` y
  reserva binomial; `5.640 h/año` de apertura productiva; `304` muestras
  destructivas anuales en cigüeñal descontadas de las entregables sin alterar
  `η` ni `303.461`), fijado en
  [rendimiento de producción](rendimiento-produccion.md) y
  [criterio de modelado y evaluación](criterio-modelado-evaluacion.md#vaciado-y-rearranque-con-lavado-dedicado).
  **No queda ningún otro escenario de volumen pendiente.**
- **Piezas, preformas, rutas y equipos:** culata (`AlSi7MgCu0.5 T5`), tapa de
  culata (`EN 1706 AC-46000-D-F`) y cigüeñal (`42CrMo4 +QT`) según la
  [definición técnica de piezas](definicion-tecnica-piezas.md), el
  [diseño de fabricación](diseno-fabricacion-estudio.md), las
  [rutas de fabricación](rutas-fabricacion.md) y el
  [inventario de equipos comerciales](inventario-equipos-comerciales.md).

## Frontera, capas y bloques

Se retira la expresión «coste completo por familia», propia de estructuras que
absorben gastos comerciales y generales de empresa. El estudio adopta una
estructura aditiva en dos capas:

- **Coste de preforma (pieza bruta):** material directo comprado en estado de
  entrada a la ruta para cada familia, sin transporte externo. Si una referencia
  pública no permite desagregar el flete, se deja constancia explícita.
- **Coste de transformación en planta:** suma de los recursos internos de
  fabricación (laboral de fabricación, energía y fábrica).
- **Coste de fabricación en planta:** suma del coste de preforma y del coste de
  transformación en planta.

Cuando se cuantifique en bloques posteriores, el resultado se expresará en
`€/año` y en `€/pieza buena` por familia (tomando `300.000` piezas buenas/año
como referencia unitaria).

### Bloques de recurso y eje operativo

El coste de fabricación en planta se organiza en **cuatro bloques de recurso** y
**un eje operativo transversal**:

1. **Preformas / pieza bruta:** preforma comprada por familia sobre las entradas
   del programa (`303.461`), sin añadir merma externa de proveedor.
2. **Laboral de fabricación:** personal directo e indirecto de planta (operación,
   manutención interna, control de calidad y **mantenimiento propio**).
3. **Energía:** suministro eléctrico de los equipos de proceso y de los
   servicios generales de la nave.
4. **Fábrica:** suelo y nave en Tarancón, maquinaria y medios de manutención
   interna, mantenimiento externo, repuestos y consumibles de mecanizado y
   lavado.
5. **Eje operativo — Proceso (tiempos de ciclo, tiempos muertos y rendimiento):**
   no es un quinto bloque de gasto. Induce consumos, sirve para repartir los
   recursos compartidos y permite cuantificar la subactividad asociada a paradas
   y rechazos.

### Reglas de consistencia y anti-doble conteo

- **Reparto por uso:** los recursos compartidos se asignan según el uso medido
  o modelado por familia, nunca a partes iguales.
- **Sin tarifa horaria superpuesta:** no se añade una tarifa genérica de
  hora-máquina sobre partidas que ya contabilizan personal, energía o
  amortización de equipos.
- **Corte limpio de mantenimiento y consumibles:** el personal propio de
  mantenimiento se imputa exclusivamente en **Laboral**; las contratas externas,
  repuestos, herramientas, taladrina y consumibles de lavado se imputan
  exclusivamente en **Fábrica**. No se aplican ratios globales sobre inversión
  que incluyan mano de obra propia ya contabilizada.
- **Rechazos y muestras destructivas:** las `303.461` entradas y las `304`
  muestras destructivas anuales de cigüeñal (ya contenidas en esas entradas) se
  absorben en el coste anual de la familia al referirlo a la pieza buena, sin
  crear un recargo separado de no calidad ni duplicar preformas.
- **Viruta y chatarra recuperable:** se tratan como **crédito no modelado**
  (valor residual nulo por criterio conservador) y no se descuentan del coste de
  transformación.

## Qué queda fuera

Quedan fuera de la frontera del estudio de costes por requerir cotizaciones
comerciales o estructura empresarial ajenas al alcance académico:

- Logística externa de entrada y salida.
- Comercialización y distribución al cliente (entendida como entrega externa; la
  manutención interna forma parte de la planta).
- Precio de venta, margen comercial y gastos generales corporativos ajenos a
  fabricación.

Quedan además fuera de este entregable introductorio las fórmulas de cálculo,
las claves detalladas de imputación, cualquier importe en euros, la ejecución de
búsquedas de precios y cualquier edición en `TFG_Memoria/`.

## Trazabilidad de datos y estimaciones orientativas

Toda magnitud que se incorpore en los bloques posteriores deberá clasificarse en
uno de estos tres niveles:

1. **Dato interno del TFG:** enlaza el documento dueño o el registro del almacén
   e indica su naturaleza (decisión vigente, medición, derivación o hipótesis;
   por ejemplo, `η = 0,9906` es hipótesis del caso).
2. **Referencia pública directa:** recoge emisor, URL y localizador, fecha de
   publicación o vigencia, fecha de consulta, valor, unidad y condiciones. No se
   restringe a estadística oficial: sirven anuncios comerciales, tarifas
   publicadas, convenios o listas de precios con alcance explícito.
3. **Estimación orientativa documentada:** cuando no exista un precio local
   exacto en Tarancón o una tarifa publicada para un equipo o preforma concreta,
   se autoriza estimar a partir de referencias públicas orientativas de otros
   municipios o zonas de la provincia de Cuenca o de comparables industriales.
   Toda estimación deberá registrar: partida y objeto de destino, fuente y valor
   original del comparable, criterio de selección, diferencias relevantes,
   ajustes reproducibles, valor o intervalo adoptado y límites de validez.

Requisitos mínimos de documentación al estimar cada partida futura:

- **Suelo o nave:** municipio, superficie de referencia y régimen (compra o
  alquiler).
- **Máquinas y medios:** modelo comparable, estado (nuevo o usado),
  configuración y servicios incluidos.
- **Preformas / pieza bruta:** aleación, estado de suministro, proceso de
  conformado (fundición o forja), masa bruta, volumen de lote y si incluye
  utillaje. Una cotización de metal base respalda solo el componente de materia
  prima, no la preforma conformada completa.

Una estimación orientativa documentada aporta un orden de magnitud trazable para
el estudio académico; no constituye una oferta vinculante ni un presupuesto
cerrado de planta.

## Orden de desarrollo posterior

Los bloques cuantitativos se abrirán en entregables independientes y pequeños,
en este orden:

1. **Preformas / pieza bruta:** búsqueda de referencias orientativas por familia
   con Codex `gpt-6-luna` (razonamiento `medium`) y Exa sobre las aleaciones y
   masas brutas ya fijadas.
2. **Fábrica (emplazamiento y máquinas):** aprovechamiento del registro ya
   disponible de la parcela `I-12` de Tarancón y búsqueda orientativa de nave
   industrial (en Tarancón o provincia de Cuenca) y de equipos del inventario
   comercial con `gpt-6-luna` (`medium`) y Exa.
3. **Transformación interna (laboral, energía y proceso):** definición de costes
   de plantilla (referencia salarial de Cuenca sobre la dotación ya modelada),
   tarifa y estados de consumo eléctrico, y asignación operativa por tiempos de
   ciclo y tiempos muertos.
