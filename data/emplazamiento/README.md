# Entradas de emplazamiento

La fase actual es la definición del emplazamiento. Aquí se preparan las
necesidades, las propuestas y las evidencias para compararlas y justificar
la elección. La redacción e integración en la memoria quedan para después.
La [definición en desarrollo](../../docs/definicion-emplazamiento.md) reúne
el programa espacial común, los inmuebles y la comparación activa de los
[quince criterios originales](criterios-usuario.json). La evidencia y sus
notas están en [comparacion-criterios.json](comparacion-criterios.json), y el
[balance por intervalos](../../results/emplazamiento/balance-criterios.json)
conserva todos los pesos sin convertir lagunas en notas cero.

Todo el almacenamiento debe quedar dentro del emplazamiento. Los auxiliares
de almacenamiento, geometría y producción aportan comprobaciones parciales;
las huellas de máquinas y los ejemplos de capacidad no dimensionan la planta
ni son requisitos para iniciar la comparación.

[Entradas AHP](entradas-ahp.xlsx) y [su programa](../../src/emplazamiento_ahp.py)
permiten reproducir el modelo anterior de diez indicadores. Su contrato está
en la [especificación](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md),
separado del balance vigente de quince criterios.

El [contraste de formación y ayudas](empleo-formacion-ayudas.json) recoge
ofertas oficiales, direcciones, rutas indicativas de 60 minutos y convocatorias
con fecha y condiciones. Un ciclo cuenta una oferta diferenciada; los módulos
ordinarios no multiplican familias. La base laboral cuantificada y la
elegibilidad de las ayudas conservan incertidumbre.

## Estado de las entradas

La [identificación vigente](identificacion-inmuebles.json) complementa el libro
de preparación con las correspondencias catastrales verificadas. ALI-30
(`ESP-ARA-03`) sustituye a la nave GTI 505503 (`ESP-ARA-02`); sus 33.773 m²
proceden exclusivamente del Catastro. El cálculo actualiza el inmueble y
limpia las prestaciones del anterior antes de aplicar esa capacidad bruta.
No se transfieren renta, área de nave, potencia ni admisibilidad. Ircio 14.14
queda asociado a su referencia y superficie catastrales. PLATEA conserva
separadas la unidad catastral mayor y el lote comercial. PLISAN LE-3.6
corresponde a 36050A07101428, de 8.744 m², en Salvaterra de Miño. Magaz M2-12
corresponde a 9590312UM7499S, calle Quiñones 2, de 7.538 m². A Reigosa P-08
(`ESP-GAL-03`), referencia 4747153NG3944N y 21.470 m² catastrales, sustituye
a la nave de Valladares (`ESP-GAL-02`), cuya dirección era insuficiente.
El nuevo activo es una parcela en compra; no hereda prestaciones de la nave.
Este registro
es material de definición del emplazamiento, sin dar por validada su
integración en la memoria.

La comparación vigente conserva los quince criterios independientes en
[criterios-usuario.json](criterios-usuario.json), con los nombres y prioridades
de [mis_valoraciones.md](mis_valoraciones.md). Cada peso es su prioridad
dividida por diez; no se reparte entre otros indicadores ni se elimina el
peso ambiental. Las rúbricas fijas de 0–100 son convenciones académicas
propuestas por el agente, con notas parciales e intervalos respaldados;
no son preferencias adicionales confirmadas del usuario.
Los impedimentos físicos o legales se comprueban aparte y no se compensan
con una buena nota.

La [matriz activa](comparacion-criterios.json) conserva evidencia, medidas,
notas e incertidumbre por inmueble. El
[evaluador de quince criterios](../../scripts/evaluar_comparacion_emplazamientos.py)
genera el [balance](../../results/emplazamiento/balance-criterios.json): suma
cotas ponderadas sin renormalizar pesos ni imputar puntos medios. Sus
intervalos son posibilidades analíticas, no confianza estadística ni
clasificación por cotas inferiores. El resultado mantiene la elección vacía.

Los [indicadores de carreteras y clima](../../results/emplazamiento/indicadores-emplazamiento.json),
el [ecosistema publicado](ecosistema-industrial.json), las
[infraestructuras](infraestructuras-inmuebles.json), los
[precios](precios-suelo.json) y las [tablas salariales](coste-laboral.json)
alimentan las evaluaciones documentadas. Clima es exposición ERA5 en rejilla;
logística conserva arcos y sensibilidad de destino/pesos; salario es un
benchmark de Oficial Primera publicado, no coste empresarial o categoría
CNC legal. La síntesis y los pendientes prioritarios están en
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#comparación-activa-de-los-quince-criterios).
No se exige diseño de máquinas, CAM o proyecto de nave para completar el
cribado de ubicación.

La [fiscalidad municipal](carga-impositiva-municipios.json) conserva fuentes y
escenarios: IBI sobre 1.000.000 € convencionales, más IAE de tarifa 1.000 €
por ponderación estatal y situación municipal cuando no está exento. Los
intervalos anuales son Miranda 5.500–14.132 €, Teruel 4.440–7.086 €,
Zaragoza 4.000–9.062,50 € y Salvaterra 4.000–7.442,50 €. Magaz, con dato
2025, y Ponte Caldelas, con tipo industrial pendiente, mantienen nota
desconocida; sus cálculos condicionados no cierran el benchmark vigente.
Zaragoza usa la base exacta de un millón, sin aplicar el umbral industrial
estrictamente superior. No se presuponen exención o bonificaciones del caso;
el recargo provincial está separado y desconocido, no a cero. Es un índice
municipal de comparación, no una liquidación ni coste tributario completo.
La [síntesis fiscal](../../docs/definicion-emplazamiento.md#comparación-activa-de-los-quince-criterios)
relaciona los importes con las notas y sus límites.

El [benchmark de agua](coste-agua.json) separa suministro, saneamiento y acceso
inicial. Ircio tiene nota proxy **50**, robusta entre dos lecturas del tramo
ambiguo de la tarifa general: **20.855–22.554,12 €/año sin IVA** para
10.000 m³/año. Teruel conserva **9.489,64–9.629,49 €/año** entre todas las
clases Q3, incluido el cargo obligatorio de inversión del suministro; su
nota municipal 100 no se atribuye a PLATEA sin identificar el régimen del
parque. Zaragoza y los demás activos mantienen sus condiciones pendientes.
No se exige un contrato para usar una tarifa pública como proxy.

Para Reigosa se conserva el comunicado interadministrativo de junio de 2025
que reclamaba regularización del convenio: es una condición fechada por
aclarar, no evidencia de corte actual o inexistencia de suministro. La
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#comparación-activa-de-los-quince-criterios)
explica las cotas, la atribución de tarifas y su separación de la aptitud.

```powershell
.\scripts\uv.ps1 run --locked python scripts/evaluar_comparacion_emplazamientos.py
```

El auxiliar heredado agrupa esos quince factores en diez indicadores mediante
una correspondencia propuesta por el agente. Sus
[pesos](../../results/emplazamiento/ponderaciones-directas.json) y la
[comparación](../../results/emplazamiento/comparacion-directa.json) se conservan
como diagnóstico del modelo anterior, no como ponderación vigente ni elección.
Se reproducen sin modificar el libro mediante el comando indicado a
continuación.

Los [precios de suelo contrastados](precios-suelo.json) distinguen importes
publicados, superficies comerciales de referencia, IVA, bonificaciones y
vigencia. Las áreas comerciales sirven para interpretar esas ofertas; las
comprobaciones físicas usan las superficies y perímetros del registro vigente.
Un precio ausente no se sustituye por cero ni por el de otra parcela.

El alcance actual de las [intenciones](../../docs/intenciones-emplazamiento.md)
excluye el proyecto de nave y el estudio de costes de construcción,
edificación o adecuación y plazos de obra. El E-01 de coste total heredado y
su actualización por el auxiliar aún no están adaptados a ese alcance:
no imponen recabar costes de obras ni introducir ceros para esconder su
exclusión. Las salidas con notas ND y sin clasificación son diagnósticos,
no una selección conforme al caso actual. El contrato general de `Costes`
descrito más abajo se conserva para reproducir los cálculos anteriores;
no sustituye el criterio de precio del suelo del usuario ni autoriza cambios
de jerarquía o ponderación.

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_ponderaciones_emplazamiento.py data/emplazamiento/mis_valoraciones.md --salida results/emplazamiento/ponderaciones-directas.json --libro data/emplazamiento/entradas-ahp.xlsx --inmuebles data/emplazamiento/identificacion-inmuebles.json --comparacion results/emplazamiento/comparacion-directa.json
```

El evaluador heredado también admite `--pesos-directos` al usar su interfaz habitual.
La salida directa no contiene matrices ni un CR ficticio. Las lagunas de
admisibilidad y medición siguen impidiendo una selección global; la falta de
juicios pareados ya no la bloquea. Los resultados AHP anteriores corresponden
a la preparación del libro y se conservan para reproducción.

El desarrollo sigue las [intenciones de selección](../../docs/intenciones-emplazamiento.md).
La [base común de necesidades](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#base-común-de-necesidades-para-comparar-espacios)
ordena el predimensionado y los datos mínimos pendientes. No se exige completar
preformas, CAM y ciclos detallados antes de comparar espacios; se profundiza
solo cuando una operación pueda cambiar la admisibilidad o la comparación.

Las [entregas hipotéticas al cliente](entregas-cliente-2025.json) separan su
calendario del productivo. El [resultado de reserva y protección](../../results/emplazamiento/reserva-cierre.json)
compara continuidad/suspensión durante agosto y una/dos reposiciones perdidas,
con la misma demanda anual. La reserva de cierre por entregas continuadas
ocupa 3.374,4 m² de huella de bastidores finales sin apilado; no es superficie
de almacén ni requisito A-02 completo. Los límites y la práctica de inventario
contrastada están en el [caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#inventario-y-reserva-de-agosto-comparación-vigente).
Se reproduce con:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida results/emplazamiento/reserva-cierre.json
```

El caso fija 300.000 culatas y 300.000 cigüeñales/año, excluidos montaje y
ensayo del motor, con tres turnos nominales de ocho horas. La apertura nominal
BASE se calcula con el año 2025, semana de lunes a viernes y cierre productivo
del 1 al 21 de agosto. Los recuentos municipales y sus condiciones están en
los [objetivos BASE](../../results/emplazamiento/cadencia-objetivo.json).
Las pérdidas productivas permanecen pendientes; no se reutilizan las 3.500
horas ni las áreas históricas.
El mínimo legal de vacaciones se registra como 30 días naturales por persona,
con duración convencional y cobertura aún por concretar. No se convierte en
30 días de cierre. Los factores de OEE y sus valores de diseño siguen vacíos;
el usuario pide prácticas equilibradas y sostenidas, sin adoptar el 75 %.
Las fuentes y el tratamiento del calendario/pérdidas están en el
[registro del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#calendario-recibido-y-vacaciones).

`Parametros.calendario_estado` confirma el año natural 2025. La parada
productiva mantiene mantenimiento y servicios necesarios; la cobertura de
puestos sigue pendiente. Miranda y Zaragoza conservan fuentes locales
provisionales. PLISAN queda atribuido a Salvaterra de Miño; A Reigosa, a
Ponte Caldelas, con sus festivos locales del DOG de 2025. El
[contraste industrial](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#año-2025-confirmado-y-contraste-de-la-parada-estival)
conserva las fuentes y sus límites.

La [regla de calendario BASE queda cerrada](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#regla-de-calendario-base-cerrada)
por la aclaración posterior del usuario. No se preparan más variantes de
vacaciones. Las diferencias municipales son recuentos del mismo calendario;
el mínimo de vacaciones personales y la parada colectiva se mantienen
separados. Los antecedentes se consultan en Git; los cálculos auxiliares
vigentes se centran en BASE.

`Parques` conserva el nombre de hoja para compatibilidad, pero ahora identifica
seis espacios físicos preliminares. `espacio_id`, `referencia_fisica`,
`tipo_activo`, `modalidad` y `parque_id` separan identidad, activo, contrato y
contexto territorial. Una nave con compra y alquiler puede tener dos filas de
variante con IDs diferentes y el mismo `espacio_id`; cuenta una sola vez para
la cobertura. Repetir una modalidad del mismo espacio o su referencia bajo
otro ID físico produce un error. Las identidades anunciadas con dirección
incompleta conservan esa laguna y no se declaran disponibles.

`Necesidades` contiene rangos explícitos por escenario/requisito/magnitud;
`Capacidades`, valores atribuibles al espacio y escenario con unidades iguales.
La suficiencia numérica compara con ambos extremos: inferior al mínimo supone
incumplimiento, entre extremos mantiene inconclusión, igual o superior al
máximo supera solo la comprobación numérica. Las restantes condiciones
documentales permanecen necesarias. En A-02 se exige además
`encaje_geometrico=comprobado` y `fuente_geometria`, junto con evidencia del
requisito. Datos ausentes y rangos no respaldados no permiten cumplimiento.
El inventario global del caso mantiene ND; las áreas brutas publicadas no
acreditan superficie útil de producción.

El formato 2 usa `unidad_volumen=motores_equivalentes_anuales`, con una pieza
de cada familia por equivalente; el programa informa ambos flujos sin deducir
horas o cadencias. Hay siete escenarios con entradas propias, incluidos los
volúmenes 240.000/300.000/360.000 y el cierre de agosto completo. Se preservan
`Criterios`, `Escalas` y los 19 juicios vacíos. Las escalas siguen candidatas,
especialmente la económica. Las instantáneas históricas de formato 1 continúan
legibles y reproducibles.

La preparación histórica del 2026-10-08 conserva los seis parques
investigados como antecedentes. `Hechos` mantiene aquellas observaciones y
las de los espacios actuales con ámbito y vigencia; no las transforma en
coste total ni en admisibilidad. `Costes` incorpora el precio parcial de compra
del suelo publicado en 2026 para Magaz, Ircio y PLISAN, sin IVA y con anual cero
por tratarse de adquisición; fiscalidad y los demás conceptos siguen ND. Las
rentas sin fecha editorial y el precio de Valladares de 2024 permanecen en
`Hechos`, sin presentarlos como importes convertidos. Los valores vacíos de
`Datos`, `Costes` y `Admisibilidad` siguen pendientes. `Juicios` no contiene
preferencias del usuario.

`Parametros` conserva `revision_entradas=pendientes` y
`cobertura_territorial=inconclusa`. Solo se cambiarán estos estados cuando
su evidencia o la decisión prevista los resuelva. No se utilizan para suplir
los controles de datos, consistencia o admisibilidad.

## Evidencia y pendientes

El [caso de datos](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md)
recoge adquisición parcial. `Hechos` incorpora observaciones
de áreas, dimensiones y parámetros de ficha de PLATEA, PLAZA GTI 505503 y PTL
Valladares; conserva fechas, fuentes y condición comercial. No sustituyen área
útil, disponibilidad ni encaje. `Necesidades`, `Capacidades`, `Admisibilidad`,
`Datos` y `Costes` precisan sus motivos pendientes por magnitud o clave.

Los seis espacios, siete escenarios, anclas y 19 juicios se conservan.
No se fijan días/horas, OEE, recursos, redes ni costes desconocidos. El
[inventario de lagunas](recogida-datos-emplazamiento-lagunas.csv)
incluye las dependencias y el soporte sin celda. El diagnóstico se reproduce en
[la evaluación conservada](../../results/emplazamiento/resultados.json).
La tarifa pública de agua y la ayuda candidata permanecen en el
[registro territorial](../../TFG_Memoria/docs/emplazamiento-ahp-regiones.md#tarifas-y-ayudas-evidencia-parcial)
hasta comprobar cantidades/aplicabilidad; no completan E-01 ni se descuentan
ayudas en BASE.

## Reproducción

El predimensionado vigente utiliza las
[envolventes de los cuerpos finales](../cad/envolventes-productos.json), la
[masa nominal del cigüeñal](../../results/emplazamiento/componentes/masa-ciguenal-nominal-revisada.json)
y seis [objetivos de cadencia BASE](../../results/emplazamiento/cadencia-objetivo.json).
Los embalajes de [cigüeñal](../../results/emplazamiento/componentes/propuesta-embalaje-ciguenal.json)
y [culata](../../results/emplazamiento/componentes/propuesta-embalaje-culata.json)
recogen doce piezas por bastidor de cada familia: tres niveles de cuatro
para cigüeñal y cuatro de tres para culata. Incluyen medias por jornada
productiva; carga admisible, tara, parque y programa de transporte
siguen pendientes. Las decisiones de control y lavado están en el
[caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#control-en-línea-y-laboratorio-organización-base).

Desde PowerShell, las salidas auxiliares vigentes se recalculan con:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_cadencia_objetivo.py data/emplazamiento/calendario-2025.json --salida results/emplazamiento/cadencia-objetivo.json
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/derivar_masa_culata.py
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/estimar_lavado_lotes.py
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/estimar_embalaje_ciguenal.py
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/estimar_embalaje_culata.py
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/cribar_equipos_auxiliares.py
.\scripts\uv.ps1 run --locked python results/emplazamiento/componentes/verificar_continuacion.py
```

Estos comandos actualizan sus salidas funcionales. La verificación contrasta
las cifras BASE con la medición anterior conservada en Git y comprueba la
trazabilidad, los balances anuales y que el libro conserva su huella. No
acredita la capacidad de los equipos ni la validación de los bastidores.

El libro contiene 93 observaciones en `Hechos`, incluidos los recuentos
nominales y las cotas de cuerpos CAD. Las cotas no son dimensiones de bruto,
útil o embalaje. El cigüeñal dispone de una estimación nominal de masa y
la culata de una [aproximación preliminar de 14,20 kg](../../results/emplazamiento/componentes/masa-culata-nominal.json),
con el volumen de Fusion y una densidad de referencia aceptada para
predimensionado. Las masas de las preformas siguen pendientes.

La [evaluación conservada](../../results/emplazamiento/resultados.json)
mantiene seis alternativas inconclusas y ningún emplazamiento seleccionado.
Su instantánea de entradas está en `results/emplazamiento/entradas.json`;
no incorpora automáticamente las decisiones posteriores del caso. Las
instantáneas anteriores se consultan en Git.

Desde la raíz, con una carpeta de salida nueva:

```bash
bash scripts/uv.sh sync --locked
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py \
  data/emplazamiento/entradas-ahp.xlsx \
  --salida results/emplazamiento/nueva-ejecucion
```

La salida conserva `entradas.json`, `resultados.json`, `resultados.csv` y
`sensibilidad.csv`. Incluye huellas del libro, programa y lock, revisión Git y
condición del árbol de trabajo. Una carpeta existente no se sobrescribe.
Los identificadores y las filas se conservan en la instantánea, incluidas las
observaciones de `Hechos`. La selección puede quedar inconclusa y sus motivos
se muestran explícitamente. Los resultados numéricos artificiales solo están
en las pruebas separadas, nunca en este libro territorial.

Para recalcular los hechos auxiliares en rutas de salida nuevas:

```bash
bash scripts/uv.sh run --locked python scripts/calcular_calendario_emplazamiento.py \
  data/emplazamiento/calendario-2025.json --salida results/calendario-nuevo.json
bash scripts/uv.sh run --locked --extra cad python scripts/medir_cad_emplazamiento.py \
  data/cad/Culata.step --producto Culata --salida results/culata-nueva.json
bash scripts/uv.sh run --locked --extra cad python scripts/medir_cad_emplazamiento.py \
  data/cad/Ciguenal.step --producto 'Ciguenal v1' --salida results/ciguenal-nuevo.json
```

La dependencia opcional `cad` se instala desde `uv.lock` al solicitarla. El
lector conserva el archivo de entrada y rechaza el ensamblaje completo;
registra ambas validaciones geométricas y separa volumen diagnóstico y válido.

## Contrato del libro

Las hojas tabulares utilizan una cabecera única en la primera fila. Se admiten
filas adicionales, pero no claves duplicadas ni fórmulas en las entradas de
cálculo: los valores deben ser explícitos. El libro no calcula la clasificación;
las ediciones requieren volver a ejecutar el programa. Se conservan unidades,
fuente, consulta y condición de cada dato. La hoja `Guia` explica el uso.

En `Costes`, todos los conceptos requeridos deben tener importes iniciales y
anuales respaldados, incluidos ceros justificados cuando no corresponda un
desembolso. Los importes se convierten previamente a euros constantes de 2026,
identificando la fuente y conversión en sus notas. Una fila opcional `ayudas`
se descuenta en BASE solo si se identifica como concedida (`concedida=si`);
las ayudas candidatas se reservan a un escenario distinto y respaldado.

Los escenarios de volumen, superficie y red necesitan sus propias filas de
datos y admisibilidad; no heredan silenciosamente los de BASE. La herramienta
calcula los horizontes de 5/10/15 años con cada desglose disponible. El
diagnóstico de una sensibilidad sin datos indica inconclusión, no estabilidad.

Los pesos utilizan la serie RI de Saaty (2008), tabla 5, identificada en cada
salida. Los empates numéricos admiten una tolerancia de `1e-8` puntos sobre la
escala 0–100; no expresa una diferencia práctica o estadística de los parques.

## Verificación del cálculo

```bash
bash scripts/uv.sh run --locked pytest -q
bash scripts/uv.sh run --locked ruff check src tests
```

Las comprobaciones incluyen pesos conocidos, inconsistencia cíclica,
reciprocidad, composición jerárquica, interpolación, datos desconocidos,
empates, independencia respecto a alternativas y sensibilidad de pesos/costes.
