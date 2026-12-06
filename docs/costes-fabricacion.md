# Costes de fabricación

## Función y estado

Este documento fija el marco de partida para el estudio de costes de fabricación
del TFG. Define la frontera del estudio, las capas y bloques de coste, las reglas
para evitar duplicidades, los criterios de trazabilidad de datos y estimaciones,
y el orden en que se abordarán los entregables siguientes.

**Estado:** marco normativo vigente con el **Bloque 1 (preformas / pieza bruta)**
evaluado para `V300000` (referencias de metal base registradas y coste de
preforma conformada **abierto, pendiente de cotización de proveedor** por falta
de tarifas públicas equivalentes). Los bloques de Fábrica y Transformación
interna siguen pendientes y no se modifica `TFG_Memoria/`.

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

Quedan además fuera de este documento las claves detalladas de imputación de
los bloques de Fábrica y Transformación interna, cualquier oferta comercial
vinculante y cualquier edición en `TFG_Memoria/`.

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

## Bloque 1: Preformas / pieza bruta (`V300000`)

La evaluación reproducible de este bloque se genera con
[`scripts/calcular_costes_preformas.py`](../scripts/calcular_costes_preformas.py)
y se guarda en el almacén canónico SQLite en
`data/costes/fuentes/preformas-v300000.json` y
`data/costes/resultados/costes-preformas-v300000.json` (consulta pública del
`2026-12-06` realizada con Codex `gpt-6-luna`, razonamiento `medium`, y Exa,
priorizando España y Europa).

### Parámetros internos de partida (Nivel 1)

Se aplican las identidades de escala del programa `V300000`:
`€/año = €/preforma × 303.461` y `€/pieza buena = €/año ÷ 300.000`, sin añadir
merma externa de proveedor sobre las `303.461` entradas por familia, con las
`304` muestras destructivas de cigüeñal ya contenidas en esas entradas, con
crédito nulo por viruta/chatarra y con el transporte externo fuera de frontera.

| Familia | Material y proceso de suministro | Tratamiento e inspección en origen | Masa bruta nominal | Entradas/año |
| --- | --- | --- | ---: | ---: |
| Culata (`PF-CUL-J`) | `AlSi7MgCu0.5`, fundición por gravedad en coquilla con machos de arena (GDC) | `T5`; certificado `EN 10204 3.1`, dimensional, dureza HBW, LP, tracción y END interno por lote | `15,4235 kg` | `303.461` |
| Tapa de culata | `EN 1706 AC-46000-D-F` (`AlSi9Cu3(Fe)`), inyección a alta presión (HPDC) | Estado `F` (sin TT); tolerancias `ISO 8062-3` asimétricas en junta y control `PC-TAP-1` | `5,7822 kg` | `303.461` |
| Cigüeñal | `42CrMo4 (1.7225)`, forja en estampa en caliente (`UNE-EN 10243-1`) | Bonificado `+QT` en origen (inducción en planta); propiedades por sección, integridad/END y lote | `30,413 kg` | `303.461` (incl. `304` destructivas) |

### Referencias públicas de metal base nominal (no adoptables como preforma)

Las cifras siguientes multiplican referencias públicas de metal o barra por la
masa bruta nominal de cada familia. **No representan el coste de la preforma
conformada** ni constituyen cotas inferiores garantizadas, porque incluyen
flete no separable (`DAP`/`DDP`), canal minorista, desfases de fecha o diferencias
de aleación, y omiten el rendimiento metálico interno del proveedor (mazarotas,
canales o rebaba), la conversión, los utillajes, los tratamientos y los ensayos.

| Familia | Nivel | Fuente y referencia unitaria (consulta `2026-12-06`) | Flete / entrega | Ref. metal nominal (`€/preforma`) | Ref. metal nominal (`€/año`) | Ref. metal nominal (`€/pieza buena`) | Sesgos y límites principales |
| --- | :---: | --- | --- | ---: | ---: | ---: | --- |
| Culata | 3 | LME Cash (`2.997,50 USD/t`, `2026-12-04`, Westmetall) + prima Fastmarkets `MB-AL-0339` PFA Si7 (`975–1.075 USD/t`, prom. `2026-05`), al cambio informativo BCE `1 EUR = 1,0801 USD` (`2026-12-04`) → `3,68–3,77 €/kg` | `DDP` Alemania con CBAM (`flete_separable: false`) | `56,73–58,15` | `17.214.157–17.647.490` | `57,38–58,82` | Suma ilustrativa asíncrona (desfase de 7 meses); aleación PFA Si7 de ruedas sin `0,5 % Cu` (Raffmetal confirma `EN AB-45500` sin precio); sin GDC, machos, coquilla, `T5` ni `3.1`/END. |
| Tapa de culata | 2 | Fastmarkets `MB-AL-0005` lingote `DIN 226/A380` (`2.430–2.530 €/t`, `2026-01-23`) → `2,43–2,53 €/kg` | `DAP` Europa (`flete_separable: false`) | `14,05–14,63` | `4.263.853–4.439.321` | `14,21–14,80` | Lingote secundario entregado; sin rendimiento metálico HPDC, prensa, desbarbado, molde ni `PC-TAP-1`. |
| Cigüeñal | 3 | Barra redonda laminada `1.7225+QT Ø100 mm` en stock (Dobrosteel, `2,10 €/kg` sin IVA). Recargos parciales aparte: Ovako (`423,80 €/t` aleación+chatarra, `2026-01`) y Sidenor (`383 €/t` chatarra, aleantes y `89–103 €/t` energía, `2026-12`), sin precio base SBQ | Desconocido (`flete_separable: null`) | `63,87` (ref. minorista) | `19.381.235` | `64,60` | Tarifa minorista sin fecha ni flete de barra ya `+QT`, no contrato SBQ de `~9,2 kt/año` netas; sin rebaba de forja, prensa pesada, matrices, `+QT` post-forja ni END. |

### Estado del coste de preforma conformada

No se han localizado tarifas públicas europeas ni ajustes reproducibles que
respalden cerrar un valor adoptado o un intervalo defendible de preforma
conformada para `303.461` unidades/año en ninguna de las tres familias. Por
rigor metodológico, el coste adoptado del bloque queda **abierto (pendiente de
cotización industrial RFQ)** en lugar de completarse con multiplicadores sin
respaldo:

| Familia | Estado | `€/preforma` | `€/año` | `€/pieza buena` | Partidas sin respaldo público que debe cubrir la RFQ |
| --- | --- | :---: | :---: | :---: | --- |
| Culata (`PF-CUL-J`) | Pendiente de cotización | `—` | `—` | `—` | Lingote `AlSi7MgCu0.5` `EXW`, conversión GDC con machos y rendimiento metálico, amortización de coquillas/cajas de machos, `T5`, certificado `3.1` y END. |
| Tapa de culata | Pendiente de cotización | `—` | `—` | `—` | Conversión HPDC y rendimiento metálico interno, molde e insertos recurrentes a `303.461 u/año`, desbarbado/granallado, `PC-TAP-1` y desglose `EXW`. |
| Cigüeñal | Pendiente de cotización | `—` | `—` | `—` | Barra/palanquilla SBQ `42CrMo4` gran serie, forja en estampa pesada y aprovechamiento por rebaba, juegos de matrices, `+QT` post-forja, END (`UT`/`MT`) y desglose `EXW`. |
| **Total bloque preformas** | **Abierto** | `—` | `—` | `—` | El coste de fabricación en planta no puede sumarse hasta cerrar las tres familias. |

### Comparables contextuales no equivalentes y restricciones técnicas

- **Agregados sectoriales y clasificación estadística:** la European Foundry
  Federation (EFF, tablas `2024`) arroja cocientes agregados de toda la
  fundición no férrea de `7,50 €/kg` en España (`1.009 M€ / 134,6 kt`) y
  `5,56 €/kg` en el total EFF (`19.928,7 M€ / 3.580,8 kt`, cobertura incompleta);
  EUROFORGE (`2024`) publica únicamente tonelajes de forja en estampa cerrada
  (`259 kt` en España; `3.339 kt` en Europa) sin facturación; y la lista
  PRODCOM `2024` del INE (`24.53.10.10`, `25.50.12.20`, `28.15.22.30`) es solo
  clasificación de códigos heterogéneos. Ninguno constituye una tarifa por pieza.
- **Literatura técnica de proceso (no extrapolable a `V300000`):** Bonollo et al.
  (`2005`, caja GDC de `13 kg`, `2.143 u/año`), Casarotto (`2011`, HPDC
  `7.000 u/año` con `37 %` material en una oferta de `2009`), el proyecto europeo
  REFORCH (`2014`, cigüeñal de 2 cilindros en `38MnVS6`, que documenta
  aprovechamiento convencional de `60–80 %` por rebaba y peso del material de
  hasta el `50 %`), la tesis del Politecnico di Torino (`100.000–250.000` ciclos
  orientativos por molde HPDC y `50.000–100.000` por insertos) y Čada & Matěj
  (`2023`, renovación de insertos de forja tras `15.000` piezas en `C45E`)
  confirman la estructura de costes y el carácter recurrente de los utillajes a
  `303.461 u/año`, pero no aportan ajustes reproducibles para calcular `€/preforma`.
- **Restricción de capacidad en forja de cigüeñal:** Comforsa (España) publica
  capacidad de forja bruta de cigüeñales en prensa de `8.000 t` hasta `40 kg`
  (cubre los `30,413 kg`), pero con longitud máxima de **`600 mm`**, inferior a
  los **`732,7 mm`** de la preforma del caso. Cualquier RFQ de cigüeñal deberá
  confirmar expresamente capacidad dimensional y prensa adecuada (>8.000 t).
- **Gestión de fuentes:** no se han incorporado PDFs externos al gestor de
  fuentes (`scripts/fuentes.ps1`) porque ninguna cifra de esos documentos
  contextuales se adopta como precio de preforma; todas las URL, emisores, fechas
  y localizadores quedan trazados en `data/costes/fuentes/preformas-v300000.json`.

## Orden de desarrollo posterior

Los bloques cuantitativos se abren en entregables independientes y pequeños,
en este orden:

1. **Preformas / pieza bruta:** búsqueda y registro de referencias públicas
   completados (`2026-12-06`); referencias de metal base cuantificadas y coste
   de preforma conformada **abierto** a la espera de cotizaciones industriales
   equivalentes (`RFQ`).
2. **Fábrica (emplazamiento y máquinas):** aprovechamiento del registro ya
   disponible de la parcela `I-12` de Tarancón y búsqueda orientativa de nave
   industrial (en Tarancón o provincia de Cuenca) y de equipos del inventario
   comercial con `gpt-6-luna` (`medium`) y Exa.
3. **Transformación interna (laboral, energía y proceso):** definición de costes
   de plantilla (referencia salarial de Cuenca sobre la dotación ya modelada),
   tarifa y estados de consumo eléctrico, y asignación operativa por tiempos de
   ciclo y tiempos muertos.
