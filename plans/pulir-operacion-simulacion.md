# Pulir la operación de la simulación

Plan de conocimiento, no de ejecución. Recoge las incoherencias de proceso entre la
simulación y la operación real de la planta, con las fuentes encontradas, para
aplicarlas después con criterio de ingeniería de procesos. **Por decisión del
usuario (2026-12-24), la simulación no se cambia todavía.**

Las incoherencias salen de tres auditorías de solo lectura sobre el motor C++,
`src/simulador/planta.py` y `docs/`, y las marcadas con ✔ se han comprobado en el
código. Las cifras de resultados están en el almacén SQLite y no se repiten aquí.

## Regla para aplicarlo

Cada corrección se plantea primero como regla de operación (cómo lo haría la
planta) y se revisa contra sus efectos cruzados antes de tocar código. El orden
de la última sección evita gastar el mismo margen de tiempo varias veces.

## Incoherencias de proceso

### A. No hay una única planta de referencia ✔

`planta.entradas()` sin argumentos no es la configuración elegida: la dotación
sale de `cobertura-turno` (culata y cigüeñal agrupados), mientras
[`reparto.py`](../scripts/plantilla/reparto.py) fija el reparto vigente con el
cigüeñal en cuatro zonas. Cada script de `scripts/simulacion/` superpone sus
propios ajustes (reparto, recorridos, preventivo, retrabajo, admisión), y la
fiabilidad y el plazo guardados son de un reparto anterior al 4+3.

- **Regla:** una ficha estándar de planta; todo lo demás se ensaya como variación.
- **Efectos cruzados:** cambia la semilla crítica, la reserva de cliente, los
  niveles de `ALM-ENT` y las emergencias.

### B. Tras una avería la pieza se reanuda sin más ✔

`reanudar()` en [`averias.cpp`](../src/simulador/nucleo/averias.cpp) retoma el
tiempo restante. No hay primera pieza buena, que
[rutas-fabricacion.md](../docs/rutas-fabricacion.md) exige tras cada avería salvo
las auxiliares, ni retención de lo interrumpido en inducción, horno y lavadoras,
que el plan de emergencias de
[criterio-modelado-evaluacion.md](../docs/criterio-modelado-evaluacion.md) pide.

- **Regla:** clasificar averías con y sin efecto geométrico; receta de
  interrupción por equipo térmico y de lavado (ver fuentes en «Tratamiento
  térmico»).
- **Efectos cruzados:** CMM y técnico de `SUP-03`, recintos `Q-*`, metalografía
  y cupo del cigüeñal. Consume primero la holgura de `TAP-01`.

### C. OP-60 y OP-110 comparten centros sin regla ✔

Cola única por orden de llegada, cambio gratuito entre programas
([`maquinas.cpp`](../src/simulador/nucleo/maquinas.cpp)) y plazas comunes, con
amarres y datums distintos (pistas en bruto frente a apoyos rectificados). El
tiempo de `OP-110` supera el takt, así que un centro dedicado no basta y al
menos uno alterna.

- **Regla:** útil doble o cambiador de palés, o campañas en el centro que alterna;
  entradas y salidas separadas para bruto y rectificado.
- **Efectos cruzados:** `WIP-CIG-3`, OP-70, OP-100, personal de la zona y
  primera pieza tras cada cambio.

### D. El preventivo no sigue la lógica de planta

Para la máquina a hora fija, a mitad de ciclo y aunque no haya llegado el técnico,
y se reparte por igual entre cuellos y puestos holgados.

- **Regla:** al terminar ciclo o cesta y con técnico presente; en los cuellos,
  cuando no producen.
- **Efectos cruzados:** carga de técnicos polivalentes que respaldan averías.

### E. Intralogística del motor desfasada

Flota y trayectos salen de `contrastar_manutencion_comercial_iu.py`, sin la flota
adoptada ni la aceleración; las cadenas terminan en el puesto final y no en
`ALM-PT`, y no hay circuito de portapiezas vacíos. Ya consta como pendiente en
[intralogistica-automatizada.md](../docs/intralogistica-automatizada.md).

### F. El vaciado previo a agosto ocurre dentro del cierre ✔

Las llegadas se cortan al empezar la pausa y la última dotación vacía la línea
ya dentro de ella ([`calendario.cpp`](../src/simulador/nucleo/calendario.cpp)).
Las horas se descuentan, pero físicamente se trabaja en el cierre.

- **Regla:** hora fija de última admisión por familia antes del cierre.
- **Efectos cruzados:** hornos, laboratorio, última recogida, existencias de
  reapertura y cuadrante.

### G. Zona térmica de cigüeñal

Dos personas atienden OP-70, OP-80 y OP-90 con recorridos largos, y OP-70 y
OP-90 esperan a personal. El rectificado no exige habilitación térmica.

- **Regla:** sacar OP-90 de la zona térmica sin añadir plantilla.
- **Efectos cruzados:** reparto 4+3, habilitación térmica, relevistas y mandos.

### H. Sin tiempo máximo entre temple y revenido

No hay límite de espera entre OP-70 y OP-80 ni bloqueo de OP-70 cuando OP-80 no
absorbe (ver «Tratamiento térmico»).

### I. Recepción y esperas sin tope

El motor hace `CUL-R`/`TAP-R`/`OP-10` → `ALM-ENT` → línea, al revés que la ruta
de recepción, y varias esperas no tienen tope (entre ellas la entrada de
`TAP-01`).

- **Efectos cruzados:** AGV, retráctiles, `Q-REC-AL`, recepción y recuento de
  bastidores. Acotar esperas sin separar OP-60 de OP-110 crea bloqueos
  artificiales.

### J. Reglaje desigual entre familias

La culata prepara cada 20 piezas y tapa y cigüeñal cada 1.000: pesimista en
culata (sobre todo `CUL-03`) y optimista en las otras.

- **Regla:** mismo criterio en las tres: cambio de herramienta más primera pieza.
  Si se quita sin sustituirlo junto con B, se cuenta dos veces o ninguna.

### K. Retrabajo mal encaminado

La sensibilidad de retrabajo repite OP-90, cuando la ruta manda la rugosidad
recuperable a OP-95; faltan los relavados de `TAP-03` y OP-120.

### L. La cota de paradas semanales no cubre la apertura

No incluye calentamiento ni primera pieza por máquina (ver «Herramienta, primera
pieza y apertura»).

### M. Fases manuales seguidas interrumpidas ✔

Al acabar una fase manual, [`personal.cpp`](../src/simulador/nucleo/personal.cpp)
atiende antes otras peticiones en cola que la siguiente fase de la misma pieza.
Va contra el trabajo estandarizado y altera qué puestos parecen cuello.

- **Regla:** completar las fases contiguas de una pieza; subzonas en culata.

### Otros puntos detectados por una sola auditoría

- `TAP-01` puede ser el cuello real con muy poca holgura, y la documentación vigila
  OP-60/110.
- Cobertura de pausas supuesta perfecta y bajas de laboratorio, manutención y
  coordinación fuera del motor.
- Citas de cliente en días de fábrica cerrada.
- La reposición sigue consumiendo preformas tras completar los cupos.
- Emergencias evaluadas con una política anterior (cortes de suministro, respaldo
  `TAP-03` → `CUL-03` sin ocupar `CUL-03`).
- Retraso por pieza emparejado por orden de admisión y no por identificador.
- Muestras trasladadas al laboratorio sin ocupar a nadie.
- Preventivo sin distinguir especialidades de mantenimiento.

## Conocimiento con fuente

### Tratamiento térmico (B, H)

- No se ha encontrado un máximo publicado entre temple y revenido para 42CrMo4 ni
  para cigüeñales. CQI-9 (4.ª ed., tabla A3.11) exige que ese máximo figure en el
  plan de control y se vigile. Se cita 60–90 min como práctica general, no
  específica de este acero
  ([Gear Solutions](https://gearsolutions.com/departments/hot-seat/getting-back-to-basics-with-tempering/));
  la literatura pide revenir lo antes posible por riesgo de fisuración retardada
  ([Thermal Processing](https://thermalprocessing.com/troubleshooting-and-prevention-of-cracking-in-induction-hardening-of-steels-lessons-learned-part-2/)).
- CQI-9 exige un procedimiento de contención y segregación ante emergencias,
  incluido el corte eléctrico, en todas las etapas (pregunta 2.8), y que el
  reproceso siga un procedimiento aprobado con liberación autorizada por Calidad
  (pregunta 1.11). No prescribe rechazo automático ni cómo contar una meseta
  interrumpida
  ([AIAG CQI-9 4.ª ed.](https://assets-global.website-files.com/5ce60004d355ee060ae09de8/643440bbf2de65968f03b30f_CQI-9%204th%20Ed%20AMP%20041023.pdf)).
- UNE-EN ISO 683-2:2019 (ISO 683-2:2016), leída en AENORmás: la tabla 9 da para
  42CrMo4 una dureza superficial mínima de 53 HRC tras endurecimiento por
  inducción, con la nota de que se aplica tras una relajación de tensiones entre
  150 °C y 180 °C durante alrededor de 1 h. Ni esa tabla ni la tabla 11 fijan
  plazo entre temple y revenido. La suscripción solo incluye normas UNE: DIN, ASTM
  y SAE no se han podido leer allí.
- Referencias con cifra, ninguna de automoción ni de 42CrMo4:
  - SAE AMS 2759/2 (aeroespacial) pide revenir antes de 2 h desde el final del
    temple y, si no puede empezar antes de 4 h, un revenido intermedio a menor
    temperatura (*snap temper*) de al menos 2 h. AMS 2759/1 y AMS-H-6875 dan las
    mismas 2 h.
  - Una presentación sobre temple por inducción
    ([Lindert, Sauer-Danfoss, 2008](https://foreninglet-cms-files.s3-eu-west-1.amazonaws.com/3129/CyyM25p9btgK.pdf),
    diapositiva 28) desaconseja superar 4 h.
  - DIN 17022-5:2000, apdo. 6.5, pide revenir inmediatamente tras el temple, sin
    plazo; se ha consultado solo en una copia web, sin verificar en la edición
    oficial.
  - [Inductoheat](https://www.inductoheat.com/wp-content/uploads/sites/11/2019/08/79.pdf)
    pide reducir al mínimo el tiempo entre temple y revenido, sin cifra.
- **Consecuencia para el modelo:** la cesta o pieza interrumpida queda retenida
  para evaluación. El límite temple-revenido es un dato del plan de control: hay
  que declararlo como hipótesis, con 2–4 h solo como orden de magnitud de otros
  sectores.

### Herramienta, primera pieza y apertura (B, J, L)

- Vida de herramienta en culatas de aluminio: casos publicados con PCD de 40.000
  culatas en AlSi9Cu1
  ([Sandvik Coromant](https://eurotec-online.com/improved-milling-performance-in-the-automotive-industry)),
  300.000 y 150.000 agujeros en AlSi10MgCu y AlSi9Mg
  ([Unimerco](https://www.senkeles.com/dimg/dosyalar/Cylinderhead_061_1082.pdf))
  y 3.000 piezas con broca de metal duro en A356
  ([Allied Machine](https://alliedmachine.cld.bz/Superion-Solid-Carbide-and-PCD-Drilling-Solutions/6/)).
  Ninguno es AlSi7Mg ni transferible directamente.
- Cambio de herramienta gastada: sin tiempo completo publicado; un caso de
  preajuste externo reduce el cambio de una barra de mandrinar de 15 min a menos
  de 1 min en husillo
  ([Next Generation Tooling](https://www.nextgentooling.com/news/category/set-up-reduction/2)).
- Primera pieza buena: IATF 16949 §8.5.1.3 exige verificar el ajuste y validar
  primeras y últimas piezas según aplique, sin fijar minutos ni método. Sin tiempo
  típico publicado; referencias parciales de CMM
  ([Renishaw](https://3dmicrosurf.ro/wp-content/uploads/2021/07/REVO_high_performance_5-axis_measurement.pdf),
  [Inspection Engineering](https://inspectionengineering.com/automotive-case-study-2/)).
  El reparto entre calibre en puesto y CMM sale del plan de control.
- Calentamiento de husillos tras el fin de semana: unos 20 min según
  [Haas](https://www.haas.co.uk/resources/better-techniques/turning-tips/looking-after-your-spindle/)
  y 30 min tras más de 48 h parado según el manual de
  [TRAK](https://www.manuallib.com/download/2023-10-28/TRAK%20TMC%20ProtoTRAK%20RMX%20CNC%20Safety%2C%20Installation%2C%20Maintenance%2C%20Service%20and%20Parts%20List.pdf).
  Rige el procedimiento del modelo instalado.

### Centro compartido OP-60/110 (C)

- Cambiadores de palés (intercambio publicado de 6–30 s,
  [Midaco](https://www.midaco-corp.com/faq/)) y amarre de punto cero
  ([KOSMEK](https://www.kosmek.co.jp/english/ap/zpcs/index.html)) permiten
  alternar amarres, pero no se ha encontrado un caso publicado con esta
  combinación de operaciones de cigüeñal. Hay líneas flexibles de cigüeñal con
  centros de mecanizado ([FEUER](https://feuer-pt.de/en/production/),
  [Starrag](https://star-digital.starrag.com/en-us/p/issues/issue-02-2016/market-conquered-with-flexibility-1206.html))
  y máquinas dedicadas ([Komatsu NTC](https://ntc.komatsu/en/product/crankshaft)).
- Sin tiempo publicado de cambio de útil en línea de cigüeñal.
- Riesgo de mezclar bruto y rectificado: viruta y finos sobre apoyos y superficies
  rectificadas
  ([Tungaloy](https://tungaloy.com/wpdata/wp-content/uploads/GC_2023-2024_US_UsersGuide.pdf#page=37),
  [Filtra Systems](https://www.filtrasystems.com/products/metal-cutting-filtration/)).
  Pide útiles protegidos, limpieza de apoyos y refrigerante filtrado.

### Especialidades de mantenimiento (D y otros)

El modelo actual (`cov4`) tiene, por turno, un mecánico/hidráulico, un
eléctrico/CNC-PLC y dos polivalentes, con escalado al fabricante y mantenimiento
autónomo del operario. Dos búsquedas independientes coinciden en lo siguiente:

- **Perfil dominante:** el electromecánico polivalente de turno, para centros CNC,
  tornos, rectificadoras, hornos y auxiliares. Hay ofertas de plantas de mecanizado
  de automoción en España que lo piden
  ([VYNE HR](https://vynehr.com/candidatos/empleos/6aa41516fd588484f80e7835/),
  [Human Simbio](https://humansimbio.es/electromecanico-de-maquina-herramienta-1824/)).
  Hay también un perfil específico de técnico de AGV
  ([Adecco](https://www.adecco.com/es-es/ofertas-trabajo/tecnico-a-de-mantenimiento-y-reparacion-de-agvs-pamplona-iruna-navarra/298d0e9ac249ec6ecc5180a21f822fd3)).
  Un TFM de la UPV sobre una planta de mecanizado distingue mecánico ajustador,
  electricista, electrónico, hidraulista, planificador y analista de averías, y
  externaliza el electrónico por su poca carga
  ([Ruano Pérez](https://riunet.upv.es/bitstream/10251/11370/1/TFM-Jos%c3%a9%20Luis%20Ruano%20P%c3%a9rez.pdf)).
- **Fabricante o contrata:** se encarga de la electrónica de potencia y del
  preventivo anual de la inducción
  ([GH Induction](https://ghinduction.com/es-es/productos-y-servicios/servicios/servicios-soporte/),
  [SMS Elotherm](https://www.sms-elotherm.com/es/servicio/inspeccion-y-mantenimiento)),
  de la calibración acreditada de la CMM
  ([Hexagon](https://hexagon.com/es/support-success/manufacturing-intelligence/metrology-support/system-maintenance/calibration-and-certification),
  [ZEISS](https://zeiss.co.uk/metrology/services/metrology-care.html)), de los
  termopares y la calibración de hornos
  ([SECO/WARWICK](https://www.secowarwick.com/en/professional-technical-services/maintenance)),
  de la geometría y los husillos de rectificadoras
  ([STUDER](https://www.studer.com/en/customer-care/services/prevention/)) y del
  software y la navegación de los AGV
  ([AGVs Autocar](https://agvsautocar.com/servicios/)). La planta hace la rutina,
  la primera intervención y la consignación. El reparto exacto en una Tier-1
  española no está publicado: es inferencia.
- **Organización:** un caso publicado separa técnicos de turno para el correctivo
  y un equipo de jornada para el trabajo planificado
  ([Reliable Plant](http://www.reliableplant.com/Read/32684/the-right-schedule-makes-a-difference),
  no es automoción). La plantilla se dimensiona por carga de trabajo y no hay ratio
  publicado de técnicos por máquina. Los ratios orientativos de planificador y
  supervisor son genéricos
  ([Reliable](https://reliamag.com/topics/guides/maintenance-staffing-ratios)).
  IATF 16949 §8.5.1.5 exige TPM con preventivo y predictivo, sin fijar plantilla.
- **Habilitaciones en España:**
  - [RD 614/2001](https://www.boe.es/buscar/act.php?id=BOE-A-2001-11881) distingue
    trabajador autorizado y cualificado ante el riesgo eléctrico.
  - [RD 1215/1997](https://www.boe.es/buscar/doc.php?id=BOE-A-1997-17824) exige
    personal capacitado para el mantenimiento con riesgo y formación específica
    para carretillas, sin carné oficial.
  - La consignación sigue la
    [NTP 1117](https://www.insst.es/documentacion/colecciones-tecnicas/ntp-notas-tecnicas-de-prevencion/32-serie-ntp-numeros-1101-a-1135-ano-2018/ntp-1.117-consignacion-de-maquinas).
  - Las modificaciones de la instalación eléctrica las hace una empresa
    instaladora ([REBT](https://www.boe.es/buscar/act.php?id=BOE-A-2002-18099)).
  - Los circuitos con gases fluorados exigen personal certificado
    ([RD 115/2017](https://www.boe.es/buscar/act.php?id=BOE-A-2017-1679),
    sustituido por el
    [RD 1066/2026](https://www.boe.es/buscar/act.php?id=BOE-A-2026-24928) desde el
    2027-01-02).
  - La FP de referencia es Mecatrónica Industrial y Automatización y Robótica
    Industrial ([TodoFP](https://todofp.es/que-estudiar/familias-profesionales/instalacion-mantenimiento/mecatronica-industrial.html)).
    Ninguna norma exige un título concreto: es requisito de empresa.
- **Consecuencia para el modelo:** el reparto de `cov4` encaja con las fuentes. Lo
  que falta es separar en el preventivo las tareas que corresponden a cada
  especialidad o al fabricante, y que el eléctrico no absorba por defecto
  preventivos mecánicos (`ORDEN_TECNICOS` en
  [`motor.py`](../src/simulador/motor.py)).

## Orden para aplicarlo

1. **Referencia (A).** Sin ella, cada corrección se mide contra una planta distinta.
2. **Tiempo por puesto:** una sola tabla por puesto con reglaje, herramienta,
   primera pieza, apertura y preventivo (B, D, J, L), junto con OP-60/110 (C),
   `TAP-01`, fases manuales (M), zona térmica (G) y retrabajo (K). Después se
   revisa el reparto 4+3.
3. **Térmico y calidad (B térmico, H, laboratorio, retenciones).**
4. **Flujo físico (I, E, `ALM-PT`, vacíos)**, con cadencia y colas ya corregidas.
5. **Calendario y servicio:** cierre de agosto (F), expediciones, reposición,
   emergencias y relevistas.

Las 79 máquinas no se cuestionan: ninguna auditoría encuentra motivo.
