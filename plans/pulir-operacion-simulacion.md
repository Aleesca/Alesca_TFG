# Pulir la operación de la simulación

Se quiere que la simulación funcione como operaría la planta, para que sus
resultados sirvan para decidir sobre el proceso. Cada punto dice qué se quiere y
qué incoherencia lo motiva; cómo resolverlo se decide al abordarlo, con criterio
de ingeniería de procesos.

Los puntos salen de tres auditorías de solo lectura de la simulación y de la
documentación (2026-12-24). Las 79 máquinas no se cuestionan.

## Qué se quiere

### Una planta de referencia única

Que todos los ensayos partan de la misma planta: la configuración elegida
(reparto de personal, zonas, recorridos, preventivo, retrabajo y admisión). Hoy la
configuración por defecto no es la elegida y cada ensayo la completa a su manera;
la fiabilidad y el plazo guardados son de un reparto anterior al vigente.

### Reanudación tras avería como en planta

Que tras una avería la máquina no siga como si nada: primera pieza buena cuando
la avería afecta a geometría, receta o amarre, y retención de lo interrumpido en
inducción, revenido y lavado, como piden las rutas y el plan de emergencias.

### Regla para los centros compartidos de OP-60 y OP-110

Que el reparto de los tres centros entre dos operaciones con amarres distintos
(pistas en bruto frente a apoyos rectificados) siga una regla de planta, con su
coste de cambio y sin mezclar material bruto y rectificado. Hoy alternan gratis
en una cola común.

### Preventivo con lógica de planta

- Que el preventivo no pare la máquina a mitad de ciclo ni antes de que llegue el
  técnico.
- Que no caiga igual sobre los cuellos que sobre los puestos holgados.
- Que cada preventivo lo haga la especialidad que corresponde. Hoy los que paran
  máquina prueban primero al eléctrico, que acaba haciendo trabajo mecánico.

### Intralogística del motor al día

Que el motor use la flota adoptada y sus tiempos reales (con aceleración), que el
recorrido termine en `ALM-PT` y que circulen los portapiezas vacíos.

### Cierre de agosto sin trabajo dentro del cierre

Que la línea se vacíe antes de empezar el cierre. Hoy la última dotación vacía la
línea ya dentro de él.

### Zona térmica de cigüeñal bien atendida

Que OP-70 y OP-90 no esperen a personal por cómo están agrupadas las zonas. El
rectificado no exige la habilitación térmica.

### Tiempo máximo entre temple y revenido

Que las piezas templadas no esperen sin límite antes del revenido. Hoy no hay
límite ni se frena el temple cuando el revenido no absorbe.

### Recepción y esperas físicas

Que la recepción siga el orden de la ruta (aceptar el lote al descargar y
comprobar cada pieza al abastecer la línea) y que las esperas junto a las
máquinas tengan las plazas que caben, entre ellas la entrada de `TAP-01`.

### Reglaje con el mismo criterio en las tres familias

Que el reglaje signifique lo mismo en culata, tapa y cigüeñal. Hoy la culata
prepara cada 20 piezas y las otras dos cada 1.000.

### Retrabajo por su ruta

Que el retrabajo siga la ruta: la rugosidad recuperable va a OP-95, no a otra
pasada de OP-90, y se incluyen los relavados de `TAP-03` y OP-120.

### Apertura semanal completa

Que la apertura tras el fin de semana incluya el calentamiento y la primera pieza
por máquina.

### Trabajo manual estandarizado

Que una persona termine las fases manuales seguidas de una pieza antes de
atender otra máquina.

### Otros puntos a confirmar

- Si `TAP-01` es el cuello real, con muy poca holgura.
- Cobertura de pausas y bajas de laboratorio, manutención y coordinación, hoy
  supuestas perfectas o fuera del motor.
- Citas de cliente en días de fábrica cerrada.
- Reposición de preformas después de completar los cupos.
- Emergencias evaluadas con una política anterior (cortes de suministro y
  respaldo de `TAP-03` en `CUL-03`).
- Retraso de cada pieza seguido por su identificador.
- Traslado de muestras al laboratorio con la persona que lo hace.

## Conocimiento con fuente

### Tratamiento térmico

- No se ha encontrado un máximo publicado entre temple y revenido para 42CrMo4 ni
  para cigüeñales. CQI-9 (4.ª ed., tabla A3.11) exige que ese máximo figure en el
  plan de control y se vigile
  ([AIAG CQI-9 4.ª ed.](https://assets-global.website-files.com/5ce60004d355ee060ae09de8/643440bbf2de65968f03b30f_CQI-9%204th%20Ed%20AMP%20041023.pdf)).
  La literatura pide revenir lo antes posible por riesgo de fisuración retardada
  ([Thermal Processing](https://thermalprocessing.com/troubleshooting-and-prevention-of-cracking-in-induction-hardening-of-steels-lessons-learned-part-2/),
  [Inductoheat](https://www.inductoheat.com/wp-content/uploads/sites/11/2019/08/79.pdf)).
- Referencias con cifra, ninguna de automoción ni de 42CrMo4:
  - 60–90 min como práctica general
    ([Gear Solutions](https://gearsolutions.com/departments/hot-seat/getting-back-to-basics-with-tempering/)).
  - SAE AMS 2759/2 (aeroespacial) pide revenir antes de 2 h desde el final del
    temple y, si no puede empezar antes de 4 h, un revenido intermedio a menor
    temperatura de al menos 2 h. AMS 2759/1 y AMS-H-6875 dan las mismas 2 h.
  - Una presentación sobre temple por inducción
    ([Lindert, Sauer-Danfoss, 2008](https://foreninglet-cms-files.s3-eu-west-1.amazonaws.com/3129/CyyM25p9btgK.pdf),
    diapositiva 28) desaconseja superar 4 h.
  - DIN 17022-5:2000, apdo. 6.5, pide revenir inmediatamente tras el temple, sin
    plazo. Solo se ha consultado en una copia web, sin verificar en la edición
    oficial.
- UNE-EN ISO 683-2:2019 (ISO 683-2:2016), leída en AENORmás: la tabla 9 da para
  42CrMo4 una dureza superficial mínima de 53 HRC tras endurecimiento por
  inducción, con la nota de que se aplica tras una relajación de tensiones entre
  150 °C y 180 °C durante alrededor de 1 h. No fija plazo entre temple y
  revenido. La suscripción solo incluye normas UNE: DIN, ASTM y SAE no se han
  podido leer allí.
- CQI-9 exige un procedimiento de contención y segregación ante emergencias,
  incluido el corte eléctrico, en todas las etapas (pregunta 2.8), y que el
  reproceso siga un procedimiento aprobado con liberación autorizada por Calidad
  (pregunta 1.11). No prescribe rechazo automático ni cómo contar una meseta
  interrumpida.

### Herramienta, primera pieza y apertura

- Vida de herramienta en culatas de aluminio: casos publicados con PCD de 40.000
  culatas en AlSi9Cu1
  ([Sandvik Coromant](https://eurotec-online.com/improved-milling-performance-in-the-automotive-industry)),
  300.000 y 150.000 agujeros en AlSi10MgCu y AlSi9Mg
  ([Unimerco](https://www.senkeles.com/dimg/dosyalar/Cylinderhead_061_1082.pdf))
  y 3.000 piezas con broca de metal duro en A356
  ([Allied Machine](https://alliedmachine.cld.bz/Superion-Solid-Carbide-and-PCD-Drilling-Solutions/6/)).
  Ninguno es AlSi7Mg ni transferible directamente.
- Cambio de herramienta gastada: no se ha encontrado el tiempo completo
  publicado. Un caso de preajuste externo reduce el cambio de una barra de
  mandrinar de 15 min a menos de 1 min en husillo
  ([Next Generation Tooling](https://www.nextgentooling.com/news/category/set-up-reduction/2)).
- Primera pieza buena: IATF 16949 §8.5.1.3 exige verificar el ajuste y validar
  primeras y últimas piezas según aplique, sin fijar minutos ni método. No se ha
  encontrado un tiempo típico publicado; hay referencias parciales de CMM
  ([Renishaw](https://3dmicrosurf.ro/wp-content/uploads/2021/07/REVO_high_performance_5-axis_measurement.pdf),
  [Inspection Engineering](https://inspectionengineering.com/automotive-case-study-2/)).
  El reparto entre calibre en puesto y CMM sale del plan de control.
- Calentamiento de husillos tras el fin de semana: unos 20 min según
  [Haas](https://www.haas.co.uk/resources/better-techniques/turning-tips/looking-after-your-spindle/)
  y 30 min tras más de 48 h parado según el manual de
  [TRAK](https://www.manuallib.com/download/2023-10-28/TRAK%20TMC%20ProtoTRAK%20RMX%20CNC%20Safety%2C%20Installation%2C%20Maintenance%2C%20Service%20and%20Parts%20List.pdf).
  Rige el procedimiento del modelo instalado.

### Centro compartido OP-60/110

- Los cambiadores de palés (intercambio publicado de 6–30 s,
  [Midaco](https://www.midaco-corp.com/faq/)) y el amarre de punto cero
  ([KOSMEK](https://www.kosmek.co.jp/english/ap/zpcs/index.html)) permiten
  alternar amarres. No se ha encontrado un caso publicado con esta combinación de
  operaciones de cigüeñal.
- Hay líneas flexibles de cigüeñal con centros de mecanizado
  ([FEUER](https://feuer-pt.de/en/production/),
  [Starrag](https://star-digital.starrag.com/en-us/p/issues/issue-02-2016/market-conquered-with-flexibility-1206.html))
  y máquinas dedicadas ([Komatsu NTC](https://ntc.komatsu/en/product/crankshaft)).
- No se ha encontrado el tiempo publicado de un cambio de útil en una línea de
  cigüeñal.
- Mezclar bruto y rectificado expone los apoyos y las superficies rectificadas a
  viruta y finos
  ([Tungaloy](https://tungaloy.com/wpdata/wp-content/uploads/GC_2023-2024_US_UsersGuide.pdf#page=37),
  [Filtra Systems](https://www.filtrasystems.com/products/metal-cutting-filtration/)).

### Especialidades de mantenimiento

Dos búsquedas independientes coinciden en lo siguiente:

- **Perfil dominante:** el electromecánico polivalente de turno, para centros CNC,
  tornos, rectificadoras, hornos y auxiliares. Hay ofertas de plantas de mecanizado
  de automoción en España que lo piden
  ([VYNE HR](https://vynehr.com/candidatos/empleos/6aa41516fd588484f80e7835/),
  [Human Simbio](https://humansimbio.es/electromecanico-de-maquina-herramienta-1824/)).
  Hay también un perfil específico de técnico de AGV
  ([Adecco](https://www.adecco.com/es-es/ofertas-trabajo/tecnico-a-de-mantenimiento-y-reparacion-de-agvs-pamplona-iruna-navarra/298d0e9ac249ec6ecc5180a21f822fd3)).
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
