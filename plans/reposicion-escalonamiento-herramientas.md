# Intenciones de estudio: reposición de herramientas y escalonamiento de cambios

Plan independiente sobre la gestión de desgaste, reposición de herramientas y escalonamiento de cambios en el motor DES (`src/simulador/` y `scripts/simulacion/sensibilidades_motor_des.py`). Parte de la base cerrada en la PR #94 (`a9ae06b6`) y se retirará al incorporar el estudio en el motor, los registros de SQLite y la documentación dueña (`docs/rutas-fabricacion.md` y `docs/criterio-modelado-evaluacion.md`).

## Punto de partida y problema

En la sensibilidad de desgaste actual (`diagnostico-reglaje-anual.json#/casos`, escenarios `taladrado` y `mecanizado`), el motor aplica tres simplificaciones deliberadamente severas:

1. **Arranque sincronizado sin escalonamiento:** todas las máquinas de cada banco arrancan con contador `0`, provocando paradas simultáneas (*batch tool wear trap*) y picos de espera de operario y cola.
2. **Vida uniforme de `100` piezas en todos los husillos:** trata por igual una broca profunda de acero (`OP-60`) que un disco de fresado `GPM320`, una muela `CBN` o herramientas de aluminio en centros con cargador de `30` puestos.
3. **Verificación manual completa en cada reposición:** dispara `verificacion_s` en todos los cambios por desgaste, sin distinguir entre una herramienta gemela preajustada en ATC y un cambio mayor manual en husillo.

Con esas hipótesis, el desgaste desplaza el cuello de planta a `OP-60/110`, recorta el margen anual por debajo del turno de seguridad sobre la reserva semanal y prolonga el vaciado dentro del cierre de agosto.

## Base industrial de partida (alcance y límites)

La investigación previa sobre prácticas europeas y documentación de fabricantes establece hechos verificables y límites claros que deben guiar el modelado sin inventar vidas medidas:

- **Herramienta gemela (*sister tooling*) y TLM:** los controles CNC comerciales ([Siemens SINUMERIK](https://cache.industry.siemens.com/dl/files/087/109988087/att_1325685/v2/ONE_tool_manage_fct_man_0325_en-US.pdf), [Fanuc TLM](http://www.cncmanuals.com/fanuc/330/fanuc-series-30i-31i-32i-model-a-tool-life-management-specifications-additional-manual), Heidenhain `RT`/`M101`) conmutan automáticamente a una herramienta gemela dentro del ciclo del ATC (`0,7–4 s`, ya absorbido en el tiempo de ciclo). El preajuste externo en sala (`SUP-04`, tipo ZOLLER) reduce la medición a `20–30 s` fuera de máquina frente a `≥ 3 min` en husillo ([AIM/UNINOVE](https://www.europe-aim.eu/wp-content/uploads/2012/07/Human-influence-over-the-setup-presetting-operations-in-CNC-machines.pdf#page=20)), dejando en máquina solo la recarga del cargador (`2–5 min` cuando no existe estación de carga en tiempo enmascarado).
- **Escalonamiento en bancos paralelos:** no existe una norma europea (ISO/VDI) que fije una regla única para bancos de `3–6` máquinas idénticas; en planta se evita el desgaste simultáneo desfasando vidas iniciales entre máquinas paralelas y desacoplando la recarga del almacén mediante avisos previos y herramientas gemelas.
- **Órdenes de magnitud por familia y proceso (casos publicados, no vidas garantizadas para esta planta):**
  - `OP-60` (galerías `Ø5 mm`, `42CrMo4+QT`): orden de `100–150` piezas/broca ([Dalian 42CrMo](https://en.cnki.com.cn/Article_en/CJFDTOTAL-ZJYC201112052.htm) y referencia previa de `97` piezas en `42CrMoS4`); en automoción de alto volumen existen taladradoras profundas con ATC o almacén de brocas largas ([TBT MultiCrank CX](https://www.tbt.de/produktives-tiefbohren-von-kleinen-kurbelwellen/), [TBT BW](https://www.tbt.de/en/deep-hole-drilling-machines-bw-series/), [Etxe-Tar US 6,203,478](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6203478), [Mollart FMC](https://www.aeroexpo.online/prod/mollart-engineering-limited/product-171955-19634.html)).
  - `OP-110` (brida `10×Ø10 mm`, `42CrMo4+QT`): sin cifra exacta en bonificado; menos severo que el taladrado `28×D` de `OP-60` (referencia orientativa de `330–500` ciclos con ATC en [JKIIE 2014](https://doi.org/10.7232/jkiie.2014.40.5.481)).
  - `OP-30/40/50` (`Komatsu GPM320`): fresado de apoyos/muñequillas en acero forjado del orden de `1.200–5.000+` cigüeñales por juego ([Seco](https://www.secotools.com/article/case_studies__crankshaft), [Sandvik](https://www.toolingandproduction.com/enews/Sample/feature-1.aspx)); cambio de disco/cuerpo completo preajustado con pluma (confirmada por [Komatsu](https://www.komatsu.com/en-us/products/equipment/machine-tools/crankshaft-processing-machines/gpm150) en GPM240/320) e indexado de plaquitas *offline* en `SUP-04`.
  - `OP-90` (rectificado CBN): el diamantado (*dressing*) ocurre en ciclo (`15–500` piezas según exigencia; [Norton](https://www.nortonabrasives.com/sites/mac3-acs-norton/files/2024-08/Auto%20Catalog_2022%20%281%29.pdf), [Chalmers](https://research.chalmers.se/publication/534077/file/534077_Fulltext.pdf)) y la sustitución de muela CBN cada varios miles de piezas (`4.200–5.900` cigüeñales en [Tyrolit GENIS](http://www.tosuga.com/pdf/abrasivos/Tyrolit/low_genis_keram_cbn_gb_2009.pdf); cambio de muela ~`20 min` en [Junker QUICKPOINT](https://www.junker-group.com/fileadmin/user_upload/Prospekte/JUNKER_QUICKPOINT_en.pdf)).
  - `CUL-01` y `TAP-01` (`AlSi7Mg` / `AlSi7MgCu0.5 T5`, ATC de `30` puestos): vidas uno o dos órdenes de magnitud superiores al ensayo de `100` piezas (planeado PCD `30.000–45.000` piezas en [Sandvik M5B90/M5C90](https://www.sandvik.coromant.com); mandrinado `100–500` en metal duro frente a `3.000–10.000+` en PCD; taladrado `2.000–5.000+` agujeros; perfilado metal duro de cientos a `1.500+` piezas).
- **Verificación tras cambio de herramienta:** [IATF 16949:2016](https://gicvn.vn/uploads/files/Service/IATF_16949_2016.pdf#page=43) (`8.5.1.1`, `8.5.1.3`, `8.5.1.6`, `8.6.2`) exige un programa de cambio de consumibles y verificación de puestas a punto cuando aplique, pero no impone inspección dimensional completa tras cada salto a herramienta gemela cualificada con preajuste externo y control en máquina (láser/palpador).

## Frontera que se mantiene fuera del DES

- La cola interna y la carga detallada del banco de preajuste en `SUP-04`, el reafilado externo de brocas y la gestión de existencias de almacén de herramientas siguen fuera del DES.
- No se fijan vidas de herramienta definitivas ni certificadas: todos los escenarios se tratan como bandas paramétricas de sensibilidad y requisitos de compra a validar con el proveedor de máquina y utillaje.

## Intenciones a abordar (por orden)

### 1. Escalonamiento de cambios en bancos paralelos (`staggering`)
- **Intención:** permitir en el motor DES desfasar los contadores iniciales de desgaste entre máquinas paralelas de un mismo banco (reparto uniforme `L/N`) frente al arranque sincronizado actual.
- **Comprobación:** comparar en piloto y en diagnóstico anual sincronizado frente a escalonado (mismas vidas y tiempos), midiendo efecto en colas máximas, espera de operario, margen anual y vaciado de agosto.

### 2. Modelo diferenciado por arquitectura de máquina y familia
- **Intención:** sustituir el barrido uniforme de `100` piezas por bandas paramétricas diferenciadas según arquitectura real del parque:
  - **Bancos con ATC/torreta y herramienta gemela (`CUL-01`, `TAP-01`, `OP-20`, `OP-100` y variante `OP-60/110` con ATC):** conmutación en ciclo y recarga periódica agrupada del cargador (parada breve sin duplicar cambios por cada filo).
  - **Bancos sin cargador interno (`OP-30/40/50` `GPM320`, `OP-90` cambio de muela CBN y variante `OP-60/110` manual):** parada en máquina con cambio asistido y vidas en bandas acordes a los órdenes de magnitud publicados.
- **Comprobación:** contrastar la variante de `OP-60/110` manual frente a `OP-60/110` con ATC/gemela y medir el impacto conjunto de `GPM320`, `OP-90` y aluminio sobre `TAP-01` y `OP-60/110`.

### 3. Regla de verificación post-reposición según tipo de cambio
- **Intención:** permitir en la configuración de reposición distinguir qué cambios disparan verificación completa de primera pieza en puesto (cambios mayores sin ATC/gemela, cambio de disco `GPM320`, cambio de muela `CBN` o cambio de amarre) y cuáles se cubren con preajuste externo + control en máquina (recarga de gemelas en ATC), sin duplicar verificaciones cuando coinciden causas.
- **Comprobación:** pruebas de regresión en `tests/simulador/` y `tests/simulacion/` que acrediten ambas modalidades y la no duplicidad.

### 4. Requisitos de compra cuantificados y cierre documental
- **Intención:** determinar los límites admisibles (tiempo máximo de cambio y requisito de ATC/gemela en `OP-60/110`, tiempo de cambio de disco en `GPM320` y recarga en aluminio) que conservan el turno de seguridad (`≥ 8 h` netas sobre la reserva semanal) y el vaciado antes del cierre de agosto, validando el escenario resultante en la campaña anual correspondiente si procede.
- **Criterio de cierre:** actualizar `docs/rutas-fabricacion.md` y `docs/criterio-modelado-evaluacion.md` con las reglas adoptadas, los límites de compra y las fuentes industriales, verificar integridad de SQLite y retirar este archivo de `plans/`.
