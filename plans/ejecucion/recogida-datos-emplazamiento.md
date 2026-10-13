# Ejecución de la recogida de datos del emplazamiento

## Orden y protección de los planes

El usuario autoriza esta ejecución el **2026-10-13** con el mensaje
«implemente recogida-datos-emplazamiento.md», enlazado al
[plan propietario](../recogida-datos-emplazamiento.md). La orden cierra ese
plan y permite ejecutar sus paquetes y consultas. El
[plan principal](../emplazamiento-planta-motorizacion.md) también permanece
íntegramente en lectura.

| Archivo | SHA-256 antes de ejecutar |
|---|---|
| `plans/recogida-datos-emplazamiento.md` | `6b1408cae40551d5c7be4138ee6c306bc2e3cacd74488b9d31f30b336f7ca1ff` |
| `plans/emplazamiento-planta-motorizacion.md` | `690464de1c9f0fe5bce897066042d31a711c7b8264ca00000b9aae55f2fd68b3` |

Estado inicial de Git: limpio. **Estado: campaña documental entregada como
adquisición parcial; adquisición completa pendiente.** No hay
autorización para contactar con terceros ni para inferir preferencias AHP.

## Asignaciones

El coordinador integra los archivos propietarios; los apoyos entregan informes
temporales y no editan el libro ni los registros simultáneamente.

| Puesto | Agente / configuración | Encargo |
|---|---|---|
| Apoyo técnico | `apoyo_tecnico`, `gpt-6-luna`, `high` | REC-01/02 y descubrimiento independiente de REC-03–05; originales compatibles, condiciones y límites. |
| Apoyo territorial | `apoyo_territorial`, `gpt-6-luna`, `high` | Originales independientes de REC-06–08; ofertas, capacidades, indicadores, tarifas y ayudas. |
| Revisor independiente | `revisor`, `gpt-6.1-sol`, `high` | Inventario por fila/clave, recálculo de magnitudes y contraste de originales. |

Se mantienen cuatro agentes activos como máximo, incluido el coordinador.

## Consultas y decisiones

Las consultas iniciales se presentan juntas en este chat. El silencio no
adopta opciones ni desbloquea las dependencias que requieren respuesta.

| ID | Pregunta / mensaje | Estado e impacto |
|---|---|---|
| Q-01 / REC-01 | ¿Hay características o fichas propias de culatas/cigüeñales, o se preparan opciones representativas del motor genérico? | Pendiente; investigar opciones no adopta material, masa, geometría ni ruta. |
| Q-02 / REC-02 | ¿Qué año usar para el calendario de producción? Opciones 2026/2027 y texto libre. | Pendiente; no fijar días/horas sin calendario local. |
| Q-03 / REC-02 | ¿Hay fechas preferidas para tres semanas de agosto, o se prepara un intervalo común? | Pendiente; preparar intervalo no lo convierte en cierre adoptado. |

El usuario envió posteriormente «continue»: autoriza continuar la ejecución;
no responde Q-01/02/03 ni adopta sus opciones. Se conservan las consultas
iniciales, sin repetirlas ni interpretar el silencio como aprobación.

El [registro del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#fichas-de-producto-y-rutas-para-revisar)
prepara culata de aluminio fundido y cigüeñal de acero forjado como tipologías
representativas, sin escoger marca. Los intervalos 3–23 de agosto de 2026 y
2–22 de agosto de 2027 están preparados para revisar en ese registro: cada uno
contiene 15 días de lunes a viernes antes de solapamientos con festivos. Ambos
continúan sin adoptar. La elección de material/preforma no resolvería por sí
sola masa, envolvente, ciclos, cobertura ni pérdidas.

## Inventario y entregables

El [inventario detallado](recogida-datos-emplazamiento-lagunas.csv) tiene
**1.699 entradas de seguimiento**. Es un desglose de esta ejecución, con
paquete, hoja/fila/clave, escenario, espacio, campos pendientes, estado,
dependencia, responsable, próxima actuación, propietario y evidencia. Incluye
observaciones parciales cuyo encaje sigue abierto; no equivale a 1.699 datos
distintos que falten ni mide el avance por número de búsquedas.

| Grupo | Entradas |
|---|---:|
| Necesidades por escenario | 56 |
| Capacidades por escenario/espacio | 336 |
| A-01–A-07 por escenario/espacio | 294 |
| Nueve indicadores directos | 378 |
| Doce conceptos de coste | 504 |
| E-01 derivado por escenario/espacio | 42 |
| Juicios | 19 |
| Escenarios | 7 |
| Anclas candidatas | 31 |
| Parámetros de revisión/calendario/cobertura | 8 |
| Soporte sin celda propia | 24 |

El soporte incluye piezas, masas/envolventes, útiles/rutas, año/fechas y
calendarios locales, cobertura, ciclos, cambios/pérdidas, automatización,
embalaje/tara/carga, stocks/retornos, nodos/rutas, zonas/auxiliares,
simultaneidad/balances, perfiles y formación, identidad inmobiliaria,
periodos/denominadores, conversión monetaria, hito de plazo, ayudas y revisión
de escalas/juicios. Las magnitudes dependientes no se fijan con ratios ajenos.

| Paquete | Entrega / resolución | Impedimento y siguiente actuación |
|---|---|---|
| REC-01 | [Fichas RC-CUL/RC-CIG](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#fichas-de-producto-y-rutas-para-revisar) y límites de originales. | Q-01 y revisión de tipología/ruta; masa, envolvente, bruto/salida y útiles siguen ND. Preparar hipótesis dimensional defendible si no hay ficha compatible; someterla a revisión antes de usarla. |
| REC-02 | [Calendario/cobertura](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#calendario-y-cobertura-de-puestos), fuente BOE 2026 y dos intervalos sin adoptar. | Q-02/03, fiestas locales, municipio de LE-3.6, convenio/actividad y cobertura de puestos. Recopilar originales del año elegido y unir fechas sin doble descuento. |
| REC-03 | Condiciones de CD-05 y [contraste de equipos](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#contraste-independiente-de-equipos-y-límites); sin OEE arbitrario. | REC-01/02 y configuración: ciclos, cambios, atención y pérdidas no transferibles. Preparar recursos/paralelismo cuando se pueda calcular carga y salida buena. |
| REC-04 | Campos de embalaje, flujos, stocks y red identificados; búsqueda sin carga compatible validada. | REC-01 y REC-02/03 para cuantificar. Presentar contenedores/cargas y red hipotética común cuando se conozcan pieza/ruta; revisar stocks/nodos antes de viajes. |
| REC-05 | Ocho necesidades × siete escenarios, con motivo por magnitud; inventario de auxiliares y balances abiertos. | REC-01–04: sin dotación instalada/rutas y flujos no hay rango global defendible. Integrar áreas disjuntas, cargas, agua/efluentes/residuos, perfiles y tráfico. |
| REC-06 | [Fichas contrastadas](../../TFG_Memoria/docs/emplazamiento-ahp-regiones.md#contraste-de-la-recogida-de-datos-2026-10-13), 19 observaciones nuevas en `Hechos`; 294 comprobaciones inconclusas con motivo específico. | Disponibilidad, geometría útil, compatibilidad y condiciones individuales de servicios; falta REC-05. Mantener seis identidades; buscar reemplazos por requisitos comprobados cuando proceda. No se acredita excepción ni mínimo comparable. |
| REC-07 | [Diez indicadores y dependencias](../../TFG_Memoria/docs/emplazamiento-ahp-regiones.md#suficiencia-por-requisito-e-indicador), incluidos E-01 derivado y denominadores. | No hay nueva medición completa comparable. O-01 sin cobertura horaria publicada suficiente; L-02 sin servicio apto acreditado. Completar periodos, flujos, operadores, perfiles y programas oficiales. |
| REC-08 | [Tarifas y ayuda candidata](../../TFG_Memoria/docs/emplazamiento-ahp-regiones.md#tarifas-y-ayudas-evidencia-parcial); motivos por doce conceptos; tres precios de suelo conservados. | Cantidades, contratos/bases, aplicabilidad y vigencia; RT-01 no es recibo de agua. Programas Aragón/Galicia y contraste adicional pendientes. No crear escenario monetario ni descontar candidatas sin respaldo. |
| REC-09 | [Estado de matriz/escalas](../../TFG_Memoria/docs/emplazamiento-ahp-criterios.md#estado-tras-la-recogida-de-datos-del-2026-10-13) y siete escenarios conservados. | REC-05–08 no permiten fijar entradas; revisión explícita todavía pendiente. No activar preferencias solo por presentar fichas parciales. |
| REC-10 | Las 19 parejas originales siguen vacías. | REC-09: no se consulta dirección/intensidad antes de revisión suficiente. Posteriormente transcribir y diagnosticar CR sin corregir respuestas por el usuario. |

Los agentes hicieron 16 consultas iniciales Exa y solicitaron 129 resultados
entre los dos apoyos; se reutilizaron originales previos. La evidencia y sus
límites se enlazan desde el [registro de fuentes](../../TFG_Memoria/docs/plan_fuentes.md#recogida-de-entradas-del-emplazamiento-2026-10-13).
El coordinador realizó seis fetches adicionales para contrastar anuncios,
ficha de PLATEA, producto, tarifa y convocatoria. No hubo contacto externo.

## Incidencias y verificaciones

No se ha identificado un hallazgo que exija cambiar alcance, estrategia,
secuencia, dependencias, entregables o aceptación. Se conservan ambos planes y
la SPEC-001 íntegros. Las incidencias de datos no se acomodan alterando requisitos.

| Incidencia | Evidencia e impacto | Resolución / estado |
|---|---|---|
| Atribución previa de 142 W a MiSTAR. | Revisor comprobó PC-05, página 5, texto y gráfica; el coordinador revisó imagen. 142 W corresponde a CRT-AV574, 276 W a MiSTAR Series. | Corregido en el caso; no había demanda global incorporada al libro ni resultado que recalcular por ese dato. La huella de 1,49 m² se conserva. |
| Oficinas de GTI: 282 frente a 282,16 m². | Dos bloques del mismo anuncio; el desglose con 282 suma 9.520,59 m². | Ambas observaciones se conservan con límite. Diferencia de 0,16 m² pendiente de aclaración; no se fija superficie útil. |
| Originales inaccesibles a parte de los apoyos. | Dos fetches de ICECYL fallan; descarga independiente de RC-01 devuelve 403. | Reutilizar EF-01/02 previos sin nueva confirmación. RC-01 comprobado por extracción original del coordinador, con contraste independiente sin completar. |
| Ampliaciones de apoyos interrumpidas. | Los tres puestos notificaron límite de uso tras sus entregas iniciales y/o avances de revisión. | Se integran únicamente entregas efectivas y evidencia comprobada. Ampliaciones pendientes, sin reintentos indefinidos. No implica que la información no exista. |
| Cambio concurrente ajeno a esta tarea. | Durante la ejecución apareció una eliminación en `.agents/skills/nlm-skill/SKILL.md`, que estaba limpio al inicio. | Conservado sin modificarlo; queda fuera de esta entrega. |
| Enlaces históricos de figuras. | El control de 63 enlaces locales encuentra en `plan_fuentes.md` destinos ausentes para FIG-002, FIG-003 y FIG-009 bajo `Figuras/diagramas/`. Los tres enlaces ya estaban en HEAD antes de esta campaña. | Cero incidencias en enlaces nuevos; registrar las tres previas sin reorganizar documentación fuera del alcance. |

La comprobación del libro exportado comparó todas las celdas con el original
y los cambios previstos: **4.355 celdas con cambios**, todas previstas,
**cero valores ajenos a la edición**, **cero estilos previos alterados**.
Se conservaron 13 hojas, validaciones, paneles, dimensiones previas y juicios.
Las filas nuevas prolongan el estilo de `Hechos`; fechas y cantidades son
valores tipados. La revisión visual cubrió las nuevas observaciones y los
motivos en las cinco hojas afectadas. Los datos numéricos que alimentan la
evaluación no cambiaron; `Hechos` añade evidencia sin sustituir capacidades.

Se sincronizó el entorno con `bash scripts/uv.sh sync --locked` y se ejecutó:

```bash
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py \
  data/emplazamiento/entradas-ahp.xlsx \
  --salida results/emplazamiento/2026-10-13-recogida-datos
bash scripts/uv.sh run --locked python \
  results/emplazamiento/2026-10-13-recogida-datos/verificar_adquisicion.py
```

La [instantánea de entradas](../../results/emplazamiento/2026-10-13-recogida-datos/entradas.json)
y el [diagnóstico](../../results/emplazamiento/2026-10-13-recogida-datos/resultados.json)
conservan huellas del libro, programa y lock y la revisión Git. Hay seis
espacios, siete escenarios y 21 sensibilidades/horizontes inconclusos; no hay
selección ni pesos inferidos. Las
[comprobaciones reproducibles](../../results/emplazamiento/2026-10-13-recogida-datos/comprobaciones.json)
verifican claves, cobertura del inventario, procedencia, juicios, ND, planes,
huellas y las cuentas del anuncio/calendarios; el
[control de conservación](../../results/emplazamiento/2026-10-13-recogida-datos/conservacion-libro.json)
recoge la comparación de la edición con el libro inicial. No se añadieron
pruebas de implementación: cambian entradas y registros, con programa intacto.
No se alteró contenido compilado de la memoria.

## Integridad y cierre de campaña

Las huellas finales coinciden exactamente con la tabla inicial:

| Archivo | SHA-256 final | Comprobación |
|---|---|---|
| `plans/recogida-datos-emplazamiento.md` | `6b1408cae40551d5c7be4138ee6c306bc2e3cacd74488b9d31f30b336f7ca1ff` | Íntegro. |
| `plans/emplazamiento-planta-motorizacion.md` | `690464de1c9f0fe5bce897066042d31a711c7b8264ca00000b9aae55f2fd68b3` | Íntegro. |

**Entrega: adquisición parcial**, conforme a la salida prevista en el plan
cuando falten respuestas o evidencia crítica. Se conservan las observaciones,
fichas revisables y pendientes con su impacto; no se afirma adquisición
completa, predimensionado suficiente, revisión cerrada ni comparación robusta.
Q-01/02/03 son las próximas decisiones del usuario; la adquisición técnica y
territorial restante sigue a cargo del equipo y no se traslada al usuario la
obligación de investigar cifras o certificar inmuebles. Tras sus respuestas se
puede continuar este mismo recorrido autorizado, conservando esta ejecución y
añadiendo sus avances. Un cambio del plan exigiría reapertura explícita según
AGENTS.md; los pendientes actuales están previstos y no requieren esa reapertura.

## Contraste de las respuestas del usuario: 2026-10-13

El usuario cuestiona la prioridad de distinguir piezas mayores o menores en
REC-01 y pide contrastar su pertinencia; propone «2025–2026» para el calendario
y delega valorar qué periodo tiene más lógica; indica inicio de vacaciones
el **1 de agosto** y autoriza presentar preguntas adicionales.

| Entrada | Contraste / interpretación | Estado |
|---|---|---|
| Q-01 / REC-01 | La obtención de una ficha dimensional exacta recibió demasiado énfasis en la primera entrega. El plan permite representaciones y rangos preliminares: no requiere escoger marca/modelo, planos de piezas ni variantes de motor. Mantener un producto común controla diferencias entre alternativas, pero tamaño/carga todavía pueden condicionar equipos, almacenamiento y transporte. Se priorizan ruta y clase de equipos; los rangos se necesitan para las magnitudes que dependan de ellos. | No se elimina REC-01 ni se declara resuelta la compatibilidad física sin evidencia. La opinión está contrastada; no constituye adopción de nuevos materiales o dimensiones. Este ajuste de precisión respeta el predimensionado preliminar ya previsto. |
| Q-02 / REC-02 | Se recomienda año natural **2025**, último terminado a fecha de esta respuesta y coherente con el calendario laboral anual oficial. «2025–2026» también podría significar un periodo de doce meses de septiembre a agosto; no se presume que el curso académico determine el año industrial. La planta es hipotética: un año cerrado fija una referencia temporal, sin convertir el calendario en producción observada. | Consulta opcional presentada: 2025 natural o septiembre 2025–agosto 2026. No se cambia aún el libro. Los euros constantes de 2026 son una referencia monetaria distinta y permanecen vigentes. |
| Q-03 / REC-02 | El día **1 de agosto** procede del usuario y sustituye los inicios propuestos de 3/2 de agosto como preferencia de fecha. Si se refiere al cierre completo BASE de tres semanas, el intervalo será 1–21 de agosto, ambos incluidos. | Consulta presentada para distinguir cierre de planta y vacaciones con relevos. Sin respuesta, no se atribuye una parada colectiva a una fecha de vacaciones personales. La indicación pertenece al calendario REC-02; REC-03 cuantifica capacidad/pérdidas. |

El coordinador releyó los originales PC-04 y CD-06 para contrastar el efecto
de la geometría/carga. El catálogo EcoCflex limita piezas a 500 × 400 × 300 mm
y 45 kg; PM 2 declara hasta 500 mm y 30 kg. Son ejemplos de compatibilidad,
no dimensiones elegidas ni equipos adoptados. Muestran por qué una cota exacta
no es necesaria para esta discusión, pero tampoco puede suponerse indiferente
cualquier orden de magnitud.

Para el año propuesto se localizó y leyó la
[Resolución BOE-A-2024-21316](https://www.boe.es/diario_boe/txt.php?id=BOE-A-2024-21316),
publicada el 2024-10-18, con el anexo nacional/autonómico de 2025 y el requisito
de completar fiestas locales. Se hizo una consulta Exa dirigida, cinco resultados
solicitados y tres lecturas de originales; sin repetir la campaña amplia.
No se calculan días anuales antes de fijar periodo, cierre y fiestas locales.
El 15 de agosto queda dentro del intervalo propuesto y no debe restarse
otra vez como festivo exterior al cierre.

Esta continuación registra contraste y consultas, sin nueva instantánea del
libro o resultados ni cambios de planes. Las huellas de ambos planes siguen
coincidiendo con las iniciales. El diagnóstico anterior conserva su fecha y
sus entradas; no representa un calendario 2025 ya adoptado.

## Continuación: año confirmado y práctica industrial de vacaciones

**Orden y decisiones:** el usuario responde el 2026-10-13 «si año natural
2025» a la recomendación de REC-02 y pide investigar qué organización de
vacaciones es habitual antes de elegirla. Se continúa la implementación
autorizada; no se reabre ni modifica el plan. Su preferencia de inicio el
1 de agosto y las tres semanas BASE permanecen como referencias del caso.

Q-02 queda resuelta: año natural 2025, con referencia monetaria en euros
constantes de 2026. El registro del caso y `Parametros!B15` incorporan esa
confirmación. La fila «año calendario» del inventario pasa a
`confirmado_usuario`, conservando su identidad y el total de 1.699 entradas.
El resto de REC-02 continúa pendiente: fechas locales, atribución municipal
de LE-3.6, organización de los servicios y cobertura de puestos.

Q-03 recibe el
[contraste industrial y la propuesta concreta](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#año-2025-confirmado-y-contraste-de-la-parada-estival).
El usuario recibe una consulta con parada productiva del 1 al 21 de agosto
y mantenimiento/servicios necesarios como recomendación. No se adopta por
silencio ni se declara determinada la práctica predominante a partir de dos
referentes. La alternativa de producción continuada con vacaciones escalonadas
alteraría el cierre previsto en el plan; si el usuario la escoge, debe
registrarse su impacto y aplicarse la invariante de separación antes de seguir
implementando. No ha sido elegida en esta continuación.

### Verificaciones de esta continuación

- Edición mediante Artifact Tool y revisión visual de `Parametros!A12:B16`:
  [conservación del libro](../../results/emplazamiento/2026-10-13-calendario-2025/conservacion-libro.json)
  confirma un cambio de valor en B15, sin cambios en las otras celdas, estilos,
  dimensiones, validaciones, paneles, combinaciones, tablas o anotaciones.
- [Nueva ejecución](../../results/emplazamiento/2026-10-13-calendario-2025/resultados.json)
  y [comprobaciones](../../results/emplazamiento/2026-10-13-calendario-2025/comprobaciones.json):
  la instantánea difiere únicamente en `calendario_estado`; BASE y las 21
  sensibilidades coinciden con las de la campaña anterior. Selección `None`,
  con datos críticos y juicios pendientes. Días/horas y OEE siguen vacíos.
- Libro actual SHA-256:
  `c5ffec11b4ed14c1d9ae4a640f656c6f79ecf31d89e07c8e7cfb2c0dd2b9eb0a`.
  Inventario actual:
  `f6627bd147d89783e345e5dadf0dddc57cec5b5a4a6942cb3eff9ed217e19562`.
  Las huellas del programa y `uv.lock` coinciden con la ejecución anterior.
- Los dos planes conservan sus SHA-256 iniciales, registrados al comienzo.
  La ejecución anterior conserva sus archivos y sus huellas como evidencia
  histórica. Su verificador enlaza el libro vivo y solo debe ejecutarse contra
  la entrada de aquella campaña; no valida el libro posterior a esta decisión.
  La comprobación nueva compara ambas instantáneas sin sobrescribirlas.

**Estado entregado:** confirmación de año incorporada y contraste de vacaciones
terminado, con elección de Q-03 pendiente. La adquisición general sigue
parcial y no se cierra la evaluación de emplazamientos.

## Continuación hasta agotar las cuestiones previstas

El usuario autoriza «Vale me parece bien continuemos hasta el final con las
cuestiones que faltan», solicita reactivar los subagentes y mantener el trabajo
hasta documentar la ejecución del plan. Se acepta Q-03: parada productiva
1–21 de agosto de 2025, ambos incluidos, con mantenimiento y servicios
necesarios activos. Esta elección está prevista en REC-02 y no modifica
ninguno de los dos planes cerrados.

La consulta del estado real de los apoyos confirmó que los tres habían
terminado con error de límite de uso. Se reactivaron los puestos técnico y
territorial; un hijo técnico ocupó momentáneamente el cuarto puesto, por lo
que se interrumpió ese encargo y se reactivó el revisor. Los encargos se
mantienen separados de la integración y no autorizan ediciones simultáneas
en los propietarios ni en el libro.

El usuario aporta como referencia exacta de piezas los STEP ya versionados
en `data/cad/`, y pide materiales utilizados actualmente en BMW y Toyota.
La representación genérica de GM no queda adoptada por esa respuesta. El
equipo revisa los metadatos y las fuentes materiales sin rediseñar los CAD ni
presumir que sus atributos sean materiales validados. La elección de materiales
y estado de preforma continúa dentro de la consulta prevista en REC-01.
Se presenta además Q-04: nodos/restricciones propios o preparación de una
red hipotética común para revisión. Preparar esa red no adopta sus flujos.

### Decisiones y evidencia incorporadas en la continuación

El usuario responde a las consultas posteriores: los STEP representan las
piezas finales y se estudian sus cuerpos; acepta pausas escalonadas y relevos
en los puestos atendidos; acepta mecanizado del cuerpo de culata sin instalar
válvulas, levas, tapa o colector y la secuencia de cigüeñal con rectificado,
equilibrado, lavado y control. Tratamientos térmicos y rolado quedan por
justificar antes de atribuirlos al proveedor o al recinto. La política de
cobertura no resuelve la plantilla ni las horas productivas.

El usuario decide posteriormente «optar ya por el acero forjado» para el
cigüeñal; se resuelve la clase de ese cuerpo sin elegir grado o tratamiento.
La propuesta de aluminio fundido para culata sigue pendiente de respuesta.
La aportación «fijarse en BMW y Toyota» requiere contraste, no
constituye adopción de grado o densidad. La revisión OEM se conserva en el
[propietario del caso](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#cad-de-referencia-y-contraste-de-materiales-bmwtoyota).
Toyota respalda culata de aluminio; su cigüeñal no quedó documentado en los
originales examinados. No se etiqueta como Toyota el material BMW ni se
sustituye el metadato «Acero» de los STEP. Una consulta dirigida adicional
del coordinador (cinco resultados solicitados y lectura del original) aporta
RC-19, comunicado BMW del M4 CS modelo 2025: confirma S58 y forja sin
especificar grado/tratamiento. No cambia los recuentos de los apoyos.

Se añadió mediante uv la dependencia opcional `cadquery-ocp-novtk`
8.0.1.0.0, sin VTK, y se registró en `pyproject.toml`/`uv.lock`. El apoyo
inicial no tenía lector geométrico; esta extracción posterior supera esa
limitación del entorno. No cambia el contrato AHP ni modifica geometrías.
El lector identifica por nombre un sólido y rechaza el ensamblaje de culata.
La comprobación estándar de la culata falla en dos caras cónicas; el
cigüeñal la supera. La comprobación exacta adicional falla en ambos y se
registra separadamente. La regla conservadora deja `volumen_mm3`/`masa_kg`
vacíos, conservando la integración como diagnóstico. No se propone reparar
CAD dentro de la ejecución autorizada.

Los [calendarios versionados](../../data/emplazamiento/calendario-2025.json)
se calculan por municipio y cierre mediante unión de fechas. La investigación
verifica Magaz, Teruel y Vigo; Miranda/Zaragoza conservan impedimentos
nominales y LE-3.6 dos ramas municipales, con una jornada de diferencia.
Los [resultados](../../results/emplazamiento/2026-10-13-recogida-continuacion/calendarios.json)
no se transfieren a un calendario global ni a tiempo productivo.

El libro incorpora 34 hechos: 28 días/horas nominales de las 14 ramas y
seis cotas XYZ de cuerpos finales. Cambian tres textos de `Parametros`
para cierre, calendario y cobertura. Se conservan 93 hechos en total,
seis espacios, siete escenarios, 19 juicios vacíos y los campos numéricos
críticos sin respaldo. El
[inventario de lagunas](recogida-datos-emplazamiento-lagunas.csv) pasa de
1.699 a 1.701 entradas al separar representación final confirmada e
incidencia geométrica; también conserva los impedimentos de bruto/masa.
No son 1.701 magnitudes distintas ni todas permanecen sin resolver.

### Estado de los paquetes tras la integración

| Paquete | Resolución o avance | Impedimento y efecto que permanece |
|---|---|---|
| REC-01 | Cuerpos finales y frontera confirmados; acero forjado del cigüeñal decidido; geometría medida; contraste BMW/Toyota documentado. | Material de culata por responder, grado/estado de bruto, sobrematerial, datums, tolerancias y calidad BREP. Impiden masa y configuración de proceso completa. |
| REC-02 | Año/cierre y política de relevos aceptados; calendarios municipales calculados con estados explícitos. | Actos locales Miranda/Zaragoza, municipio LE-3.6, convenio aplicable y atención por puesto. Impiden un calendario completamente acreditado y dotación personal. |
| REC-03 | Demanda por hora nominal derivada; casos externos separados sin transferir ciclos. | No hay ciclo CAD–operación–útil, cargas/descargas, cambios o pérdidas comparables. No se certifican recursos, capacidad u OEE. |
| REC-04 | Red hipotética y tres referencias de embalaje preparadas en el registro del caso. | Elección de nodos pendiente; proveedor/producto y compra externa no acreditados, tara/rating/cotas de rack incompletos, lotes/cobertura/retornos sin fijar. Impiden M-01, viajes y área logística. |
| REC-05 | Cribado descarta PM2, EcoCflex y MWX300 para la longitud del cigüeñal; MWX400/BUPI permanecen opciones condicionadas. | Ruta/configuración y número de recursos no establecidos. Las fichas aisladas no integran áreas, auxiliares, potencia activa, agua, efluentes, residuos, personal o tráfico. |
| REC-06 | Seis identidades y hechos inmobiliarios conservados; las necesidades sin respaldo no se sustituyen por área bruta publicada. | Oferta/identidad completa, documentos urbanísticos, conexiones, capacidades y encaje pendientes. No hay seis alternativas admisibles o comparables acreditadas ni excepción territorial. |
| REC-07 | Se mantienen diez indicadores y dependencias; O-01 precisa contrato/pliego/ficha de cobertura. | Sin flujos, operadores, demandas, perfiles, formación, periodos o prestaciones individuales no hay mediciones comparables. Ausencia de fuente no es cero. |
| REC-08 | RT-01 art. 21 y ayudas Aragón/Galicia añadidos al registro territorial, con plazos 2026 cerrados. | Puntos, contratos, cantidades, elegibilidad y concesión pendientes. No se calcula coste total ni se descuenta ayuda candidata en BASE. |
| REC-09 | Siete escenarios y anclas candidatas conservados; matriz y fichas tienen motivos de inconclusión. | REC-05–08 no permiten fijar el paquete previo. No se presenta una revisión de suficiencia como superada ni se adaptan anclas a datos faltantes. |
| REC-10 | 19 parejas conservadas sin respuestas inferidas. | Revisión explícita suficiente de REC-09 anterior a consulta/transcripción/CR. No se adelantan preferencias. |

El [registro de fuentes](../../TFG_Memoria/docs/plan_fuentes.md#continuación-cuerpos-cad-calendario-municipal-y-logística)
distingue originales, límites y recuentos acumulados de los apoyos: 150
resultados técnicos, 365 territoriales y 30 logísticos solicitados. El informe
logístico inicial indicó 20; el autor auditó seis llamadas de cinco resultados
y corrigió el total a 30 antes de integrar. PC-05 conserva huella 1,49 m² y
unidad principal 276 W: se corrige el localizador de huella a página 10,
frente al anterior 5–6. Los antecedentes permanecen visibles en este registro.

### Verificaciones de la continuación

- El revisor regeneró los cálculos de calendario mediante un recorrido diario
  independiente y ambas medidas CAD. Contrastó 14 ramas, unión de fiestas y
  cierre, selección de cuerpos, rechazo de ensamblaje, unidades y huellas.
  No detectó errores materiales. El
  [verificador](../../results/emplazamiento/2026-10-13-recogida-continuacion/verificar_calendario_cad.py)
  conserva el recálculo; el
  [diagnóstico estándar](../../results/emplazamiento/2026-10-13-recogida-continuacion/cad-diagnostico-estandar.json)
  describe las caras y tolerancias sin reparar geometría.
- La conservación del libro se comprobó celda por celda frente a la copia
  previa: 337 cambios de valor previstos, 34 hechos nuevos, estilos, paneles,
  dimensiones anteriores, validaciones, comentarios, enlaces y objetos
  conservados. Las cadenas vacías exportadas como celda vacía se normalizan
  solo en el comparador. El
  [informe](../../results/emplazamiento/2026-10-13-recogida-continuacion/conservacion-libro.json)
  registra el resultado; inspección y render no detectan errores de fórmula.
- La [evaluación nueva](../../results/emplazamiento/2026-10-13-recogida-continuacion/evaluacion/resultados.json)
  se ejecutó con `run --locked` en subdirectorio nuevo, sin sobrescribir las
  campañas anteriores: seis alternativas inconclusas, 21 sensibilidades
  inconclusas, ninguna seleccionada. El programa AHP conserva su huella.
- La [auditoría](../../results/emplazamiento/2026-10-13-recogida-continuacion/verificar_adquisicion.py)
  verifica claves, 93 hechos, 19 juicios vacíos, estados y trazabilidad;
  [comprobaciones](../../results/emplazamiento/2026-10-13-recogida-continuacion/comprobaciones.json)
  conserva SHA-256 de libro, CSV, lock, códigos, entrada de calendario, CAD y
  ambos planes. Sus huellas coinciden con las registradas antes de implementar.
- Ruff de los dos scripts auxiliares y la auditoría termina conforme. No se
  alteró el comportamiento de SPEC-001 ni se añadieron pruebas que repitan
  el cálculo existente. La modificación concurrente de
  `.agents/skills/nlm-skill/SKILL.md` queda fuera de esta tarea y se conserva.
- El control de enlaces comprueba 102 destinos locales sin incidencias nuevas;
  conserva tres referencias históricas a FIG-002/003/009 ausentes. El diff
  termina sin errores de espacios. No se corrigen esos antecedentes ajenos a
  esta recogida ni se modifica el plan cerrado para registrar el avance.

**Estado de continuación:** adquisición parcial documentada, con consultas de
materiales y red aún pendientes y requisitos críticos sin evidencia suficiente.
No se declara adquisición completa, revisión de REC-09 terminada ni cierre
de preferencias. La recogida sigue abierta para incorporar respuestas y
continuar las cuestiones dependientes, sin repetir elecciones ya aceptadas.

### Contraste de aceptación del plan en esta continuación

| Criterio | Estado de evidencia | Resultado y límite |
|---|---|---|
| 1. Lagunas identificadas con propietario y actuación. | Comprobado en el inventario y la tabla REC-01–10. | Los campos de cálculo y soporte mantienen resolución o impedimento. Las nuevas incidencias CAD y decisiones están separadas; no se usa el número de búsquedas para cerrar. |
| 2. Trazabilidad y contraste crítico. | Parcial. | Calendarios y CAD recalculados independientemente; libro, CSV, fuentes y huellas enlazados. La discrepancia geométrica permanece explícita, sin certificar masa; no hay contraste suficiente de ciclos ni capacidades del inmueble. |
| 3. Caso/calendario/cobertura y necesidades, o explicación de imposibilidad. | Explicación documentada; cuantificación incompleta. | Se distingue apertura nominal y jornada personal. La tabla REC-01–05 identifica los datos que impiden dotación, pérdidas y balances. No se sustituye esa explicación por un OEE arbitrario. |
| 4. Siete requisitos y diez indicadores con estados por espacio. | Estados/motivos conservados; suficiencia no acreditada. | El programa mantiene inconclusión por clave. Seis identidades no equivalen a seis candidaturas admisibles; sin necesidades no se justifica un reemplazo por encaje ni excepción de cobertura. |
| 5. Costes/red/escenarios y anclas comparables antes de preferencias. | Pendiente. | Contratos, cantidades, red y denominadores no fijados. Se conservan siete escenarios y anclas candidatas, con costes incompletos y ayudas fuera de BASE. |
| 6. Revisión previa y 19 juicios con CR. | Pendiente. | REC-09 no tiene paquete suficiente ni revisión concluida; las 19 respuestas siguen vacías y el diagnóstico no permite afirmar consistencia aceptable. |
| 7. Integridad, claves, unidades, ejecución y diff. | Comprobado para las entradas actuales. | Auditoría y recálculo conformes, cero claves duplicadas, ningún cambio de plan/CAD ni errores nuevos de enlaces. Los límites de datos permanecen en la salida. |

Este contraste permite entregar los avances sin declarar adquisición completa.
Las respuestas de material de culata y red se incorporarán a sus propietarios;
no autorizan por sí solas a inventar ciclos, masas o capacidades no acreditadas.

## Reanudación por la orden «continue. Recuerde el flujo de los subagentes»

Se conservan las decisiones, entradas y resultados anteriores. La última
revisión documental se interrumpió por límite de uso; no afecta a la
verificación independiente de calendarios y CAD que sí terminó conforme.
La orden de continuación permite reutilizar los tres puestos existentes,
sin crear una cadena adicional de agentes ni editar los planes cerrados.

| Puesto reutilizado | Encargo de esta reanudación | Límite y entrega |
|---|---|---|
| Apoyo técnico, Luna/high | REC-01–05: secuencia y clases de automatización/atención para revisión; viabilidad de ciclos/hipótesis transferibles. | Reutilizar originales; como máximo una consulta dirigida y contraste para una laguna nominal. No inventar ciclos/OEE o seleccionar máquina. Entrega al coordinador, sin editar propietarios. |
| Apoyo territorial, Luna/high | REC-06–08: propuesta de hito común E-02 y denominadores/periodos de I-02/P-01/P-02. | Sin repetir búsquedas municipales o de candidatos; sin contacto externo. Separar propuesta de datos no obtenidos. |
| Revisor, Sol/high | Coherencia documental actual, decisiones y recuentos con pruebas existentes. | Sin recalcular geometría ya contrastada ni nuevas búsquedas; distinguir antecedentes históricos y estado vigente. |

El revisor confirma recuentos y huellas de la continuación, sin cierre
indebido de REC-09/10. Detecta una contradicción editorial en el objeto del
registro territorial: describía en presente la antigua frontera con montaje
y ensayo del motor. Se identifica explícitamente como antecedente del
2026-10-08 y se enlaza la frontera vigente de cuerpos. No cambia alcance ni
se reabre planificación; corrige la presentación de decisiones ya adoptadas.
El coordinador integra esta corrección; los apoyos no editan libro o registros.
La [evidencia de revisión](../../results/emplazamiento/2026-10-13-recogida-continuacion/revision-documental.md)
conserva el hallazgo, su resolución y el alcance del contraste.

### Entregas integradas y decisiones de configuración

El apoyo técnico entrega secuencias por familia, clases de CNC/transferencia
y atención, con cinco originales reutilizados y cero búsquedas Exa nuevas.
El coordinador integra la
[configuración por operación](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#propuesta-de-configuración-y-atención-por-operación),
sin trasladar ciclos de Wang ni cantidades de equipos de otras líneas.
Se calcula aparte el intervalo nominal requerido entre piezas buenas:
42 observaciones de las 14 ramas y tres volúmenes, a partir de las ventanas
ya conservadas. El revisor recalcula desde `calendarios.json`, sin usar el
código nuevo: BASE 300.000 piezas, 67,68–68,256 s; agosto completo,
65,952–66,528 s. Son objetivos de salida por familia, no ciclos de estación.
El redondeo a dos decimales del extremo BASE es 68,26, corrigiendo 68,25
del informe técnico sin alterar entradas.

El usuario responde explícitamente **«Carga y transferencia automatizadas»**:
queda adoptada esa configuración BASE con preparación, herramientas,
control e incidencias atendidos por operadores. Número de máquinas,
operadores y relación equipos/persona permanecen pendientes de tiempos,
atención, desplazamiento y simultaneidad. No se crea un escenario adicional
ni se cambia el alcance del plan.

El coordinador relee PC-04 y el revisor contrasta texto/página 3 del original:
60 s/ciclo corresponde a un proceso de referencia de limpieza/desbarbado de
culata. No indica piezas por ciclo ni valida nuestro cuerpo/carga. Los
30 kWh carecen de base temporal suficiente para anualizar; no se traducen a
kW activos. La nueva arquitectura no certifica capacidad de 300.000 piezas.

El apoyo territorial entrega hitos y denominadores sin búsquedas o fetches
nuevos. Se integran las
[reglas de aplicación propuestas](../../TFG_Memoria/docs/emplazamiento-ahp-criterios.md#reglas-de-periodo-y-denominador-preparadas-en-la-reanudación),
con valores territoriales todavía ND. El contraste independiente corrige
las propuestas antes de aplicarlas: servicios necesarios durante el cierre
no demuestran exposición anual 24/7; P-01 conserva pares perfil×turno, sin
cambiar a ponderación por plantilla; E-02 no se amplía a construcción o
apertura productiva; 306 kW de demanda histórica PLISAN siguen en `Hechos`,
sin capacidad acreditada; se requieren perfiles/cantidades por turno, no un
organigrama completo. El coordinador no adopta esos supuestos erróneos.

Se actualizan cuatro actuaciones de soporte en el CSV y la decisión de
automatización, conservando 1.701 entradas. Libro, programa y evaluación
siguen iguales: los nuevos objetivos se conservan en
[cadencia_objetivo.json](../../results/emplazamiento/2026-10-13-recogida-continuacion/cadencia_objetivo.json)
y su [código](../../results/emplazamiento/2026-10-13-recogida-continuacion/calcular_cadencia_objetivo.py),
con huellas de entrada/código y comprobación positiva de horas y volumen.
La auditoría añade sus huellas sin sobrescribir las campañas previas.

El puesto territorial se reutiliza para REC-07: competencias/programas
oficiales pertinentes a las clases de perfil de la configuración elegida.
Es una búsqueda dirigida de una laguna nueva, con contraste de originales;
no vuelve a buscar todos los centros, rutas o personas de las regiones.
Los títulos no acreditarán contratación, plazas locales o los indicadores.
Las clases materiales de culata y nodos continúan en consulta, sin adoptar
respuestas por silencio ni adelantar REC-10.

### Respuestas posteriores y cierre de la regla de calendario

El usuario acepta **aluminio fundido para el cuerpo de culata**, junto al
acero forjado ya decidido para cigüeñal. Acepta también **la red geográfica
hipotética común**: zonas Ourense/País Vasco, HORSE Valladolid BASE y BMW
Steyr para la sensibilidad europea prevista. Se incorporan ambas respuestas
al propietario del caso y al CSV, separadas de grado, tratamientos, bruto,
compatibilidad de proveedor, contratos, demanda, puntos precisos y viajes.
No se vuelven a consultar esas clases o zonas.

El apoyo territorial prepara la correspondencia de competencias RP-01–04,
con dos consultas dirigidas Exa de diez resultados y cuatro páginas oficiales
leídas. El coordinador relee las cuatro. No se trata como oferta local,
contratación, plantilla o valores P-01/P-02. Una pasada posterior obtiene
el localizador corporativo de Fagor con cinco resultados solicitados y siete
originales leídos/reutilizados; ese domicilio no se acredita como muelle.
Las dos pasadas añaden 25 resultados solicitados al acumulado territorial
anterior de 365: 390, sin equipararlos a originales únicos o suficiencia.

El apoyo técnico prepara opciones de periodicidad logística y soportes, sin
búsquedas nuevas. El contraste independiente detecta una fila de 236 días
mal calculada y corrige la interpretación de tránsito/inventario físico.
No se trasladan las cifras erróneas al libro ni se adopta una periodicidad.
Los informes son propuestas de logística, sin cambiar el calendario de planta.

El usuario cuestiona la generación de casos de días y aclara que la regla
de trabajo/vacaciones ya decidida debe darse por cerrada. Se confirma:
**2025, producción L–V, tres turnos de ocho horas y parada 1–21 agosto**.
No se prepararán más variantes vacacionales ni consultas sobre esta regla.
Los festivos municipales son datos del emplazamiento que se aplican a la
misma regla; no representan una elección distinta de vacaciones.

Se distingue el mínimo legal de 30 días naturales de vacaciones personales
(Estatuto, art. 38, reconsultado en BOE) y los 21 días naturales de parada
colectiva. El resto de vacaciones personales se organiza con los relevos
aceptados, cuya dotación aún depende de atención y jornada aplicable.
Los resultados anteriores y la sensibilidad de agosto completo ya registrada
se conservan como antecedentes, sin borrar archivos ni modificar el plan
cerrado. Los próximos cálculos necesarios partirán de BASE, sin crear
variantes de duración por exploración innecesaria.

La cuestión siguiente se limita a REC-04: propuesta de reposición/expedición
durante cada jornada abierta, con envíos suspendidos en la parada de producción.
Es una frecuencia logística, no otra regla de vacaciones; no se adopta hasta
recibir respuesta ni determina vehículos, reservas o área de almacén.
Se conserva el periodo de producción ya elegido y no se crean alternativas
adicionales de calendario.

La auditoría de las entradas actuales y el diff vuelven a resultar conformes
tras actualizar las respuestas y actuaciones del CSV. El control revisa 114
enlaces locales sin incidencias nuevas; conserva las tres referencias
históricas FIG-002/003/009. Las huellas de planes, STEP, libro y programa
permanecen iguales a las de la continuación. No se vuelve a ejecutar la
evaluación o los calendarios sin cambios que lo justifiquen.

### Delegación y adopción de la frecuencia logística

El usuario responde a la consulta REC-04: «vale si me confirma que es la
práctica correcta, una vez comprobado y confirmado como user acepto lo que
me digas». Se interpreta como autorización para elegir una hipótesis
justificada tras contrastarla, sin solicitar otra confirmación.

Se reutilizan los dos apoyos y el revisor. El técnico contrasta entradas
con 10 resultados solicitados en dos consultas; el territorial contrasta
salidas con 20 en dos consultas. El coordinador lee ZF SL10 D.2/D.3/F.4.1,
Toyota TPS y Toyota European Supply Chain. El revisor verifica en el PDF
ZF la modalidad diaria, la separación de lote mínimo y los factores de
circulación de embalajes. Confirma que la delegación permite adoptar una
hipótesis informada, sin afirmar frecuencia predominante u óptima ni
un contrato o cadencia observada de HORSE.

Se incorpora la [frecuencia logística BASE](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#frecuencia-logística-base-adoptada)
y se actualiza únicamente la entrada de stocks/lotes/retornos del CSV.
El registro especializado conserva los hechos, la elección y los límites
de RL-10–12; la [cobertura de fuentes](../../TFG_Memoria/docs/plan_fuentes.md#rec-04-contraste-de-periodicidad-logística)
registra el contraste y sus recuentos. Se corrige la propuesta previa de
suspensión automática de envíos durante el cierre: las necesidades logísticas
se programan independientemente del consumo fabril. Es una concreción local
de REC-04 prevista en el plan, sin cambiar su alcance o aceptación.

La consulta de periodicidad queda resuelta; lotes, existencias, reservas,
retornos y vehículos continúan pendientes. No se modifica el libro, el
calendario, el código ni los planes cerrados. La implementación global
continúa abierta y no se presenta REC-04 como completado.

La auditoría de adquisición vuelve a pasar: 1.701 entradas, sin duplicados,
93 hechos y seis alternativas inconclusas, sin selección. El CSV tiene
SHA-256 `c35e36eb2accb7a8ed3f48b85852d059412e6165781a7ba461d8dedb70e1bc2d`.
Los tres enlaces locales nuevos y las referencias RL-10–12 son conformes;
`git diff --check` pasa. Las huellas de ambos planes coinciden con las
iniciales y el libro conserva su huella anterior. No se generan resultados
numéricos nuevos de calendario o evaluación para esta decisión documental.

### Continuación: bastidores, balances y ruta metalúrgica

El usuario pide identificar lo pendiente y seguir trabajando. Se continúa
desde el estado registrado: rutas/ciclos, balances de necesidades, contraste
de activos y economía todavía abiertos; REC-09/10 no están habilitados.
Se mantienen año, vacaciones, clases materiales, automatización y periodicidad.

Se reutilizan los dos apoyos y el revisor, dentro del máximo de cuatro.
El técnico contrasta tratamientos y después la laguna distinta de grado;
el territorial precisa accesos de los nodos y dos inmuebles ya investigados.
El revisor comprueba balances y la integración de frontera metalúrgica,
anclas y bastidores. Los apoyos no editan el libro ni los registros.

El usuario acepta expresamente «Sí, bastidores retornables por familia».
Se incorpora la [decisión de embalaje](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#bastidores-retornables-por-familia)
con su ficha de condiciones y balances, dejando abiertos capacidades,
masas y circuito. El contraste de recepción impide cancelar rendimientos
de cohortes incompatibles o asumir inventarios constantes. No se genera
un stock/área a partir de la palabra «diario».

Se incorporan las direcciones corporativas y referencias de puertas BMW,
sin asignar muelle, así como la distinción entre condición del bruto y
tratamientos de superficies. Se descarta la solución de presumir todos los
tratamientos finales aplicados antes del mecanizado. Las fuentes se
mantienen en el propietario del caso y su
[registro de cobertura](../../TFG_Memoria/docs/plan_fuentes.md#continuación-embalaje-condición-del-bruto-y-accesos).

Se prepara y presenta la consulta de grado 42CrMo4 forjado, +QT por proveedor
antes del mecanizado, como hipótesis nominal BASE. AUSA/Ovako permiten
justificar una propuesta industrial, sin validarla para solicitaciones
funcionales no definidas. No se crea la sensibilidad adicional sugerida
por el apoyo, ni se asigna el acero BMW modificado por equivalencia.
La consulta permanece pendiente hasta respuesta explícita.

El CSV conserva sus 1.701 entradas: se actualizan cuatro actuaciones de
soporte (material/estado, embalaje, stocks y nodos). La revisión independiente
de los bloques integrados resulta conforme. El libro y los resultados
numéricos previos permanecen intactos; el avance documental no cierra
el predimensionado, REC-04 o la adquisición completa.

El usuario responde después «Sí, 42CrMo4 forjado y bonificado a la entrada».
Se incorpora el [grado BASE y condición de entrada](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#grado-de-acero-base-y-condición-de-entrada)
como hipótesis nominal aceptada. El revisor lee AUSA/Ovako por separado y
confirma su adecuación para modelización preliminar, distinguiéndola de
validación industrial. +QT se atribuye al proveedor antes del mecanizado;
tratamientos superficiales/rolado no se dan por realizados ni innecesarios.
No se modifica el STEP ni se incorpora una densidad o masa automáticamente.
Se reutiliza el apoyo técnico para el grado/condición de la culata, laguna
distinta aún abierta.

El apoyo localiza después el grado/condición de la culata BMW B58TU,
con 10 resultados solicitados en dos consultas y cuatro originales
recuperados. El coordinador lee el original técnico BMW, §2.1.1, p. 5,
con estado julio de 2018, y prepara la
[consulta de aleación](../../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md#aleación-de-culata-preparada-para-revisión):
AlSi7MgCu0.5 T5 por gravedad, preforma recibida en esa condición desde
proveedor. La elección queda pendiente de respuesta; la evidencia no se
presenta como declaración de grado vigente de todas las culatas en 2026.

El revisor contrasta por separado el original BMW: confirma grado/condición
y método de colada; recibir la preforma ya T5 corresponde a la frontera
propuesta del TFG. La revisión no transforma esa propuesta en decisión
antes de que llegue la respuesta del usuario.

La auditoría vuelve a pasar con 1.701 entradas y cero duplicados; conserva
93 hechos, seis alternativas inconclusas y ninguna selección. El CSV tiene
huella `5887d9a1a09d6a2a722999a2537f9bd9f48bf6e04fc8620278970bdbd773534b`.
El control revisa 124 enlaces locales y las cuatro referencias propietarias
actualizadas del CSV, sin incidencias nuevas. Las tres fichas FIG históricas
ausentes permanecen identificadas. `git diff --check` pasa; planes, STEP,
libro y resultados numéricos conservan sus huellas. El siguiente paso de
REC-01/03 requiere concretar bruto, características de mecanizado y criterios
de acabado antes de calcular recursos; no se habilita REC-10 por estas
decisiones parciales.
