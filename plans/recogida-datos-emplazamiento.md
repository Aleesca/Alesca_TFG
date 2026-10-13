# Recogida de datos pendientes del emplazamiento

## Propósito y relación con el trabajo existente

**Estado: planificación preparada el 2026-10-13; pendiente de orden de
implementación.** El usuario solicita en este chat un plan independiente en
`plans/` para recoger los datos faltantes, guiar sus aportaciones y distribuir
las tareas entre subagentes GPT-6 Luna y GPT-6.1 Sol. Para prepararlo se
activaron un apoyo Luna de inventario y un apoyo Sol de consultas: revisaron
el repositorio y entregaron informes temporales, sin modificar artefactos
propietarios ni iniciar una nueva investigación externa.

Este plan organiza la adquisición de las entradas pendientes del
[plan de emplazamiento](emplazamiento-planta-motorizacion.md), cuya ampliación
ya está implementada y verificada, con evaluación todavía inconclusa según su
[seguimiento](ejecucion/emplazamiento-planta-motorizacion.md#verificación-de-la-ampliación-y-estado-entregado).
No sustituye ese plan, no reabre sus decisiones ni redefine la
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md). La selección
territorial, sensibilidad y conclusión académica siguen perteneciendo al plan
principal; aquí se preparan sus datos, supuestos, revisión y juicios pendientes.

La ejecución futura se registrará en
`plans/ejecucion/recogida-datos-emplazamiento.md`, con la orden autorizada y
SHA-256 inicial/final de este archivo. Desde la orden de implementar, ambos
planes permanecerán íntegros en lectura. Si una necesidad exige cambiar
alcance, estrategia, secuencia, dependencias, entregables o aceptación, se
registrará su impacto y se detendrá toda la implementación conforme a
[AGENTS.md](../AGENTS.md#invariante-global-separación-de-planificación-e-implementación).
Este documento no permite eludir esa regla mediante un plan complementario.

## Entradas decididas y límites

Se reutilizan las decisiones del usuario registradas en el
[caso académico](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#predimensionado-de-componentes-2026-10-13)
y el seguimiento, sin volver a consultarlas:

- Motor genérico, sin elegir marca o modelo comercial; procesamiento y control
  de culata y cigüeñal con sus auxiliares. Montaje y ensayo del motor completo,
  fundición y mecanizado del bloque quedan fuera de esta etapa.
- BASE: 300.000 culatas y 300.000 cigüeñales/año; volúmenes exploratorios de
  240.000/360.000 por familia en sensibilidad.
- Castilla y León, Aragón y Galicia; objetivo de seis espacios distintos,
  dos por región. La excepción de cuatro en dos regiones requiere buscar
  reemplazos y justificar cobertura. Compra/alquiler no duplican un espacio.
- Tres turnos nominales de ocho horas; sin producción en sábados y domingos.
  Tres semanas de cierre en agosto como BASE y agosto completo en sensibilidad.
- Seis familias y diez indicadores; economía a diez años, euros constantes de
  2026 y sin descuento, con cinco/quince años en sensibilidad. Sin residuales
  inmobiliarios ni ayudas no concedidas en BASE.
- Operación eficiente y sostenida, revisando conjuntamente disponibilidad,
  rendimiento y calidad. No están adoptados 232/226 días, 5.568/5.424 horas,
  OEE del 75 % ni escenarios de OEE 60/75/85 %.
- Revisión de fichas, predimensionado, matriz y escalas antes de los 19 juicios.
  Las valoraciones directas existentes no se convierten en matrices AHP.

El mínimo legal de vacaciones personales no determina el cierre de planta.
Año, fechas locales, relevos y pérdidas siguen pendientes. El predimensionado
será preliminar: diseño detallado de máquinas, layout, buffers, organigrama,
CAD y simulación quedan para fases posteriores. Se conservan la exclusión de
geotecnia y el detalle mínimo de incendios. No se impone un presupuesto máximo
ni una fecha de puesta en marcha.

## Inventario inicial

La referencia es el [libro existente](../data/emplazamiento/entradas-ahp.xlsx)
y la [ejecución reproducible](../results/emplazamiento/2026-10-13-preparacion-componentes/resultados.json).
Hay seis espacios, siete escenarios y 21 variantes/horizontes inconclusos:

| Entrada | Estado al preparar este plan | Pendiente |
|---|---|---|
| `Parametros` | Días anuales, horas productivas, disponibilidad/OEE y justificación excepcional vacíos; revisión/cobertura pendientes. | Resolver base temporal/cobertura y pérdidas; justificar la excepción solo si resulta necesaria. |
| `Necesidades` | 56 filas: ocho magnitudes por siete escenarios, sin mínimos ni máximos. | Rangos respaldados o motivos específicos de inconclusión. |
| `Capacidades` | 336 filas; 42 valores de parcela bruta repetidos explícitamente y 294 sin valor. | Prestaciones del inmueble; área bruta no equivale a encaje o superficie útil. |
| `Admisibilidad` | 294 filas inconclusas: siete requisitos × seis espacios × siete escenarios. | Evidencia, demanda y geometría pertinentes para cada comprobación. |
| `Datos` | 378 valores vacíos para nueve indicadores directos. | Observaciones/cálculos comparables; E-01 se deriva de `Costes`. |
| `Costes` | 504 filas; 21 observaciones parciales de suelo y 483 filas inconclusas. | Doce conceptos, importes iniciales/anuales, cantidades, tarifas y vigencia. |
| `Escenarios` y `Escalas` | Siete escenarios preparados y anclas candidatas; superficie y red europea sin concretar. | Rangos/redes, coherencia de entradas y revisión de anclas, especialmente E-01. |
| `Juicios` | 19 parejas sin dirección, intensidad ni justificación. | Respuestas tras revisar entradas; diagnóstico de consistencia. |

Estos recuentos describen la preparación; no se actualizarán durante la
implementación. El seguimiento identificará cada laguna por paquete,
hoja/clave, escenario y espacio, con dependencia, responsable, próxima
actuación y enlace al propietario. Incluirá también datos de soporte sin celda
propia: dimensiones/masa, rutas, stocks, simultaneidad, perfiles y denominadores.

## Paquetes de adquisición y aportaciones del usuario

Cada paquete combina dos labores sobre las mismas entradas: Luna localiza y
normaliza evidencia; Sol contrasta aplicación, cálculos y suficiencia. Los
agentes resuelven hechos y cálculos dentro del alcance. El usuario recibe
opciones justificadas para las decisiones materiales del caso; no se le pide
inventar cifras técnicas, investigar lo que puede buscar el equipo ni certificar
un inmueble.

| ID / dependencia | Entrega de los agentes | Aportación o decisión del usuario |
|---|---|---|
| REC-01. Producto y ruta; primero | Material, dimensiones/envolvente, masa, estado de preforma/salida, operaciones por familia, limpieza y control. Luna verifica originales compatibles; Sol propone representaciones de piezas/rutas y rangos transferibles dentro del motor genérico, identificando operaciones fuera de frontera. | Aportar fichas/restricciones propias si existen; revisar cómo representar sus operaciones y variabilidad cuando haya diferencias materiales, sin cambiar el producto/alcance. No debe seleccionar marca o diseñar el motor. |
| REC-02. Calendario y cobertura; investigación paralela a REC-01 | Año, fechas del cierre, festivos por municipio, unión de cierres, convenio por actividad/ámbito, jornada personal, pausas y relevos. Luna obtiene originales; Sol separa apertura nominal, cobertura y tiempo productivo. | Indicar año/fechas si tiene preferencia; aportar política propia si existe o revisar la propuesta de cobertura. No repetir turnos/cierre ni escoger un convenio inaplicable. |
| REC-03. Capacidad y pérdidas; tras REC-01/02 | Ciclos por operación/configuración, cambios, mantenimiento, microparadas, calidad de primera pasada y atención de recursos. Luna verifica condiciones; Sol calcula recursos/paralelismo preliminares y rangos de pérdidas con denominador único. | Aportar registros comparables si dispone de ellos; revisar supuestos nuevos de automatización, atención, cambios de herramienta y variabilidad operativa. No escoger un OEE arbitrario o máquinas sin propuesta técnica. |
| REC-04. Stocks, embalaje y red; descubrimiento tras REC-01, cuantificación con REC-02/03 pertinentes | Cargas/soportes, masa por envío, cobertura de stock, retornos, viajes y maniobras; proveedores/clientes hipotéticos comunes en España y Europa. Luna verifica capacidad y rutas; Sol construye flujos coherentes con ambas familias y opciones de continuidad/coste. | Aportar nodos o reglas propias si existen; revisar red hipotética y supuestos de cobertura/lotes. Los nombres no son contratos ni demanda real. |
| REC-05. Necesidades; tras REC-01–04 | Centro/rangos de áreas de mecanizado, control, lavado, almacenes, mantenimiento, servicios y circulación; edificio, parcela y exteriores. Potencia activa/simultaneidad y auxiliares instalados —aire comprimido, refrigeración y extracción— en áreas y balances; energía anual cuando proceda, agua/calidad/recirculación/purgas, efluentes, residuos, perfiles por turno y tráfico. Luna completa fichas; Sol integra balances sin duplicidades. | Revisar únicamente supuestos materiales aún abiertos. No aportar m², kW o caudales de memoria ni elaborar organigrama. |
| REC-06. Espacios y A-01–A-07; originales en paralelo, contraste tras REC-05 | Identidad/dirección/lote y disponibilidad fechada; uso urbanístico/ambiental; geometría, ocupación y superficie útil; electricidad, agua, residuos/vertidos, acceso final y condicionantes territoriales. Luna obtiene evidencia individual; Sol contrasta rangos y encaje, conserva estados y busca reemplazos cuando corresponda. | Aportar documentos existentes si los tiene; revisar fichas/alternativas. Una preferencia no convierte capacidad desconocida en cumplimiento. |
| REC-07. Diez indicadores; tras REC-04–06 y REC-08 para E-01/E-02 | Evidencia, denominadores y periodos de la tabla siguiente; condiciones/horarios para niveles cualitativos. Luna recopila datos de proveedores, operadores, formación y gestores; Sol comprueba comparabilidad y evita duplicidades. | Revisar supuestos de necesidades de formación y periodos propuestos. Los agentes calculan valores respaldados. |
| REC-08. Economía y plazo; tarifas en paralelo, cantidades tras REC-05/06 | Suelo/compra/alquiler, obras, acometidas, fiscalidad inicial/anual, logística, energía, agua, residuos, personal, mantenimiento y otros. Costes comunes excluidos justificados, vigencia/conversión a EUR 2026, ceros pertinentes y plazo desde un hito común. Investigar programas de ayudas, elegibilidad, cuantías y calendario; propuestas de escenario respaldado separado, sin descuento de candidatas en BASE. Luna obtiene originales; Sol conserva ND, excluye residuales inmobiliarios y evita duplicidades. | Aportar presupuestos/restricciones propias si existen; revisar supuestos y exclusiones. Presupuesto máximo y fecha de apertura no son requisitos nuevos. |
| REC-09. Escenarios, escalas y revisión; tras REC-05–08 | BASE, volúmenes, extremos de superficie/recursos, red europea y agosto completo con filas propias. Luna comprueba cobertura/procedencia; Sol propone anclas fijas justificadas y presenta el paquete de revisión. | Resolver opciones aún abiertas y revisar explícitamente fichas, predimensionado, matriz y escalas antes de preferencias. |
| REC-10. Juicios; tras revisión explícita de REC-09 que permita fijar las entradas | Guía neutral de 15 parejas de familias y cuatro parejas locales; dirección, escala 1–9, igualdad y motivo. Sol conduce consultas/diagnóstico; Luna verifica transcripción sin inferencias. | Responder las 19 parejas y revisar los juicios señalados si CR supera 0,10. El agente conserva las respuestas originales. |

La presentación del paquete no basta para habilitar REC-10. Si las lagunas
impiden fijar predimensionado, escenarios, definiciones o anclas comparables,
se conserva pendiente la revisión y se entrega adquisición parcial. La
revisión del usuario tampoco convierte una alternativa inconclusa en admisible.

### Evidencia de los diez indicadores

Las definiciones y anclas pertenecen a la
[matriz existente](../TFG_Memoria/docs/emplazamiento-ahp-criterios.md#jerarquía-candidata-y-definiciones).
Esta lista identifica evidencia pendiente sin redefinirlos:

| Indicador | Evidencia comparable requerida |
|---|---|
| M-01, suministro | Proveedores distintos compatibles con material/familia/estado de entrada; familia más dependiente identificada. |
| L-01, tiempo de red | Nodos, rutas/restricciones y viajes anuales de la misma red; media ponderada por viajes. |
| L-02, intermodalidad | Servicio apto y operativo, condiciones/frecuencias y acceso a terminal; no basta proximidad física. |
| E-01, coste | Desglose inicial/recurrente completo a 5/10/15 años; una partida desconocida mantiene el total inconcluso. |
| E-02, plazo | Hito común y plazos hasta disponer de inmueble/conexiones; ausencia de información no equivale a cero meses. |
| I-01, reserva | Área adicional contigua utilizable/disponible y parcela necesaria del escenario; sin reutilizar superficie base. |
| I-02, continuidad | Periodo/ámbito común e historial de interrupciones de acceso/servicios; episodios simultáneos contados una vez. |
| P-01, perfiles | Necesidad por perfiles/turnos y evidencia territorial de cobertura con población/fecha pertinentes; formación no demuestra disponibilidad laboral. |
| P-02, formación | Programas oficiales pertinentes, necesidades de formación y rutas comparables; media ponderada por esas necesidades. |
| O-01, seguridad patrimonial | Condiciones y cobertura horaria de acceso/vigilancia del parque; sin repetir incendios, clima o cortes. |

## Organización y activación de subagentes

La distribución responde al trabajo y a la necesidad de contraste; no supone
que un modelo garantice exactitud. Se verifican las entregas de ambos. Los
nombres al activar serán `gpt-6-luna` y `gpt-6.1-sol`.

| Puesto | Modelo / esfuerzo | Responsabilidad |
|---|---|---|
| Coordinador e integrador | GPT-6.1 Sol / `high` | Asignar paquetes, presentar consultas, integrar predimensionado/entradas, verificar originales y escribir archivos propietarios. |
| Apoyo técnico | GPT-6 Luna / `high` | REC-01–05: equipos, calendario/convenios, condiciones de ciclos, embalajes y balances documentales. |
| Apoyo territorial | GPT-6 Luna / `high` | REC-06–08: inmuebles, prestaciones, proveedores/servicios, rutas, tributos, tarifas, formación y continuidad. |
| Revisor independiente | GPT-6.1 Sol / `high` | Recalcular magnitudes críticas, revisar rangos/unidades, dependencias y transferibilidad; contrastar discrepancias sin decidir por el usuario. |

Máximo **cuatro agentes activos, incluido el coordinador**. Los puestos se
reutilizan por encargos; no se lanzan diez agentes simultáneos. Para preparar
consultas, el apoyo Luna puede trabajar en `xhigh`; Sol comprueba pertinencia
y las presenta en este chat. En REC-09/10, los apoyos terminados pasan a revisar
cobertura, fuentes, escalas o transcripción en lugar de prolongar búsquedas.

Cada encargo especifica paquete/claves, entradas, fuentes consultadas, laguna,
dependencia, salida y suficiencia. Luna entrega afirmación, original,
pasaje/página, fechas, ámbito, unidad y límites. Sol entrega aplicación/cálculo,
entradas y discrepancias. Para revisar una misma tarea, parte de originales y
recalcula sin copiar la conclusión previa. Los apoyos no editan simultáneamente
los registros ni el libro que integra el coordinador.

Primero se reutiliza lo investigado en los registros del caso, espacios y
fuentes. Exa descubre originales para una laguna identificada; no se repiten
búsquedas amplias de fábricas, parques o OEE ya documentadas. Cada nueva
búsqueda se justifica por dato faltante, vigencia material, contradicción o
comparación concreta. Una pasada de descubrimiento y otra de contraste o
reemplazos terminan con evidencia suficiente o una laguna explicada; no se
encadenan consultas equivalentes indefinidamente.

## Guía de consultas al usuario

Al iniciar la ejecución, Sol mostrará decisiones pendientes por prioridad y
el trabajo que asume el equipo. Cada consulta tendrá de una a tres preguntas,
contexto y consecuencias. Se preguntará por bloques, cuando la respuesta sea
útil para la siguiente dependencia, sin enviar todo el inventario de golpe.

| Momento | Consulta preparada | Avance independiente mientras llega respuesta |
|---|---|---|
| Inicio, REC-01/02 | «¿Tienes características o fichas de las piezas genéricas que debamos respetar, o preparo opciones representativas?»; «¿Qué año usaremos para el calendario?»; «¿Tienes fechas preferidas para las tres semanas de agosto o preparo un intervalo común para revisar?» | Originales de equipos/espacios, vigencia de ofertas, requisitos publicados y tarifas. |
| Tras opciones de REC-01–03 | Mostrar configuraciones y políticas de cobertura/pérdidas con condiciones y efectos. Preguntar cuál adoptar y qué supuestos ajustar; separar producto, relevos y operación en tandas si requieren elecciones distintas. | Documentación territorial/servicios y cálculos que no dependan de la elección. |
| REC-04 | Pedir nodos/reglas propios si existen; en su ausencia presentar red hipotética común y opciones justificadas de stocks/embalaje para revisión. | Tarifas, geometría, servicios y evidencia laboral; viajes esperan nodos/cargas definidos. |
| REC-05/08 | Presentar cálculos y consultar solo supuestos materiales nuevos o aún abiertos, sin repetir decisiones registradas. | Otros originales o revisión de paquetes independientes. |
| REC-09 | Presentar fichas, rangos, siete estados, diez indicadores, costes, escenarios y anclas; solicitar revisión explícita con las lagunas críticas visibles. | Revisar fuentes/transcripción; no adelantar juicios. |
| REC-10 | En tandas de hasta tres comparaciones, preguntar qué criterio importa más, con qué intensidad y por qué; admitir igualdad y explicar antes los criterios en este caso. | Diagnosticar matrices completas y preparar siguientes tandas; no corregir respuestas para mejorar CR. |

El usuario puede aportar documentos, elegir entre opciones justificadas o
delegar la preparación. Delegar investigación no adopta automáticamente sus
supuestos. Si delega explícitamente una elección, Sol la resuelve dentro de esa
autorización y registra el fundamento sin otra confirmación rutinaria. Las
preferencias AHP corresponden al usuario; hechos y cumplimiento requieren
evidencia, no una aprobación que sustituya datos.

Cada respuesta registra pregunta/ID, mensaje, decisión, alcance y dependencias
desbloqueadas. No se interpreta silencio o tiempo transcurrido como aprobación.
Si falta respuesta necesaria, avanza solo el trabajo independiente. Si el
usuario carece de información, se preparan alternativas fundamentadas; no se
repiten preguntas sobre el mismo dato para trasladarle la investigación.

## Procedencia, integración y seguimiento

Cada valor incorporable identifica magnitud, unidad, escenario/espacio, fecha,
ámbito, original y condición: observado, calculado o supuesto. Cada cálculo
conserva entradas y derivación reproducible; la lógica necesaria reside en
código comprobable conforme a AGENTS.md. Cualquier necesidad que cambie el
contrato funcional de la herramienta se resuelve primero en su planificación
propietaria; este plan no autoriza una capacidad distinta.

Los rangos justifican extremos/dependencias; una central no promedia casos
incompatibles. Las capacidades se atribuyen al inmueble. Se distingue kVA de
kW, potencia de husillo de conexión, caudal de consumo anual y superficie bruta
de útil. Cada pérdida, coste y episodio se cuenta una vez. ND nunca es cero.

| Información | Propietario que se reutilizará |
|---|---|
| Producto/rutas, calendario, pérdidas, necesidades y supuestos | [Registro del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md). |
| Inmuebles, prestaciones, oferta, reemplazos y fuentes territoriales | [Registro de espacios](../TFG_Memoria/docs/emplazamiento-ahp-regiones.md). |
| Medición, anclas y revisión de indicadores | [Matriz de criterios](../TFG_Memoria/docs/emplazamiento-ahp-criterios.md). |
| Cobertura/límites de fuentes académicas | [Plan de fuentes](../TFG_Memoria/docs/plan_fuentes.md). |
| Valores utilizables y lectura | [Libro](../data/emplazamiento/entradas-ahp.xlsx) y [README](../data/emplazamiento/README.md). |
| Orden, asignaciones, consultas, pendientes, incidencias y comprobaciones | `plans/ejecucion/recogida-datos-emplazamiento.md`, con enlaces a evidencia. |

El plan/seguimiento aplica
[redactar-documentacion-proyecto](../.agents/skills/redactar-documentacion-proyecto/SKILL.md).
La integración en los registros de apoyo académico aplica
[redactar-latex-academico](../.agents/skills/redactar-latex-academico/SKILL.md)
y las instrucciones locales. Se conserva el trabajo previo y se actualizan
incrementalmente los registros que no sean planes cerrados.

Se respeta el [contrato del libro](../data/emplazamiento/README.md#contrato-del-libro).
Cada escenario tiene filas propias y trazables. Un hecho físico común puede
repetirse explícitamente con motivo, sin heredar silenciosamente encaje,
consumos o costes. Los importes históricos requieren conversión documentada;
los ceros deben justificarse. Los datos artificiales se mantienen separados.

No se contacta con propietarios, suministradores, gestores o empresas. Si un
dato requiere visita, certificado o consulta no pública, se registra el
documento faltante y la comparación impedida. El usuario puede aportar
evidencia existente; esta autorización no comprende solicitudes externas.

## Entregables y aceptación

Se entregarán seguimiento de lagunas/consultas, evidencia en sus registros,
predimensionado/fichas revisables, libro actualizado y diagnóstico reproducible
para continuar el plan principal. Los juicios se incorporan solo tras la
revisión previa. La adquisición completa requiere:

1. Identificar todas las lagunas conocidas, incluidas las de soporte sin celda:
   propietario, dependencia, responsable y evidencia/decisión necesaria. Cada
   paquete/campo tendrá resolución o impedimento explícito; el número de
   búsquedas no mide cierre.
2. Trazabilidad de cada dato, cálculo reproducible y supuesto material
   justificado/resuelto dentro de la autorización del usuario. Contraste
   independiente de magnitudes críticas y resolución explícita de discrepancias.
3. Calendario, cobertura, producto/rutas y pérdidas coherentes con necesidades
   por escenario, o explicación exacta de por qué no pueden cuantificarse.
   No certificar capacidad mediante OEE o ratios sin respaldo.
4. Siete comprobaciones y cobertura de diez indicadores por espacio, con
   estados/motivos. Justificar cobertura/reemplazos sin equiparar identidades
   a alternativas admisibles; la aprobación del usuario no acredita suficiencia.
5. Costes, redes, periodos y escenarios con frontera/denominadores comunes;
   anclas justificadas y revisadas antes de preferencias. ND no desaparece de
   un total ni se elimina su indicador.
6. Revisión documentada anterior a los 19 juicios, transcripción sin inferencia
   y diagnóstico de CR. CR superior a 0,10 o respuestas pendientes impiden
   declarar completo el paquete de preferencias.
7. Verificar unidades, claves, duplicados, fuentes y coherencia entre
   registros/libro; ejecutar el programa existente en un directorio nuevo,
   conservando entradas y huellas. Verificar integridad del plan principal y
   SHA-256 de este plan, enlaces y diff. Una actualización solo de entradas no
   exige pruebas nuevas que repitan la implementación.

Si falta respuesta, evidencia crítica o un conjunto comparable suficiente,
se cerrará la campaña documental como **adquisición parcial o inconclusa**,
enumerando pendientes e impacto. No se declarará que se han recogido todos
los datos ni que la comparación es robusta. Esa conclusión puede ser una
entrega válida del plan principal; no obliga a inventar datos, retirar
indicadores o elegir la alternativa menos documentada.

Tras la orden futura de implementar se activarán los puestos descritos y se
iniciará REC-01/02. Esta planificación deja preparado el recorrido; no cambia
ahora libro, resultados, juicios ni memoria.
