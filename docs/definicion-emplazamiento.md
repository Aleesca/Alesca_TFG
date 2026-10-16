# Definición del emplazamiento

Este documento sirve para decidir el emplazamiento según las
[intenciones acordadas](intenciones-emplazamiento.md). La redacción de la
memoria queda para después. Las hipótesis de estudio no son prestaciones
verificadas ni decisiones del usuario.

## Red hipotética común

Se conserva la red geográfica acordada: referencias de suministro en Ourense
y País Vasco, destino español en Valladolid y sensibilidad europea en Steyr.
Los centros empresariales ayudan a localizar esos nodos, sin acreditar
compatibilidad, contratos ni demanda de compra externa.

HORSE es una referencia de localización del nodo de Valladolid. El calendario
de entregas, el volumen y la política de agosto son hipótesis de nuestra
fábrica; no proceden de requisitos de esa empresa. La ponderación debe usar
las prioridades recibidas y el mismo escenario para todos los inmuebles.
Se comprobará después el cambio de destino, sin convertir una proximidad a
esa planta en argumento suficiente para elegir.

## Definiciones confirmadas de los criterios

La [matriz de quince criterios](../data/emplazamiento/criterios-usuario.json)
conserva los nombres, prioridades y pesos del usuario. Este confirma que
**Demanda local** significa posibles compradores cercanos, sin suponer compras
ni contratos. Se comprobará la pertinencia de su actividad para las piezas
del caso dentro de un mismo ámbito; el destino hipotético de la red no
acredita por sí solo un comprador.

**Acceso a distribuidores** significa facilidad y proximidad para obtener
materias primas, repuestos, herramientas especializadas y otros materiales
esenciales, mediante una red de proveedores que permita continuidad y
respuesta urgente. No se limita a las preformas. La comparación distinguirá
oferta pertinente, disponibilidad y servicio de los tiempos y distancias de
transporte ya tratados en Integración Logística, sin volver a sumar estos
últimos. La proximidad ayuda a delimitar el ámbito de servicio, pero no
demuestra por sí sola disponibilidad o respuesta urgente.

Para **Competencia**, el usuario valora favorablemente un ecosistema de
empresas afines que permita cooperación: apoyo ante escasez o exceso de
demanda y posibles proyectos conjuntos. La definición operativa considera
capacidades pertinentes, complementarias o potencialmente intercambiables.
Es una intención confirmada, sin dar por demostradas las relaciones causales,
los acuerdos, la compatibilidad de las piezas o la disponibilidad para
subcontratar.

La regla de evaluación propuesta distinguirá pertinencia, diversidad y
proximidad de esas capacidades, junto con riesgos de rivalidad cuando haya
evidencia. Una mayor cantidad de competidores no implica por sí sola una
mejor nota. Los argumentos del usuario sobre personal y consorcios ayudan a
explicar su intención; no se volverán a puntuar aquí la disponibilidad de
mano de obra ni el acceso a subvenciones, que tienen criterios propios.
Tampoco se duplicará el acceso a suministros de Acceso a distribuidores.

Estas interpretaciones están confirmadas. Las unidades y rúbricas fijas de
0–100 son convenciones académicas propuestas por el agente; no son nuevas
preferencias confirmadas del usuario. Ya se aplican a evidencia pública
mediante notas parciales e intervalos, sin cambiar los quince pesos.

La [evidencia inicial del ecosistema](../data/emplazamiento/ecosistema-industrial.json)
identifica oferta publicada de Vallcal, Ztooling, Torres y Sáez y Sanvicor;
Vibral publica capacidades afines. HORSE Valladolid es un actor pertinente,
sin acreditar compras externas de nuestras piezas. La vinculación a cada
parcela exige todavía un ámbito común, rutas y pertinencia; compartir región
no acredita proximidad y no encontrar una empresa en Teruel no supone cero.
El ecosistema puede facilitar contactos con socios, pero la
[regla general de REA](https://rea.ec.europa.eu/horizon-europe-who-should-apply_en)
para consorcios internacionales no concede elegibilidad ni financiación por
vecindad. Talento y ayudas se valorarán en sus propios criterios.

## Comparación activa de los quince criterios

La [matriz de evidencia y notas](../data/emplazamiento/comparacion-criterios.json)
aplica las [rúbricas comunes](../data/emplazamiento/criterios-usuario.json).
El [evaluador](../scripts/evaluar_comparacion_emplazamientos.py) calcula el
[balance por intervalos](../results/emplazamiento/balance-criterios.json) con
los quince pesos originales: prioridad dividida por diez, sin eliminar el
factor ambiental ni renormalizar los criterios disponibles. Una nota ausente
conserva posibilidades de 0–100; no es una nota cero ni una imputación media.

| Parcela | Días/año de exposición climática | Logística BASE, nota de referencia | Distribuidores, intervalo | Benchmark salarial anual |
|---|---:|---:|---:|---:|
| Magaz | 38,13 | 75 | 60–100 | Pendiente |
| Ircio | 22,10 | 56,25 | 60–100 | 28.691,55 € |
| PLATEA | 48,37 | 18,75 | 0–100 | Pendiente |
| ALI-30 | 47,57 | 37,50 | 40–100 | 22.443,49 € |
| PLISAN | 5,40 | 37,50 | 80–100 | 26.045,19 € |
| Reigosa | 11,97 | 37,50 | 80–100 | 26.045,19 € |

Los [indicadores reproducibles](../results/emplazamiento/indicadores-emplazamiento.json)
conservan fuentes, ajustes a red y coordenadas de rejilla. El clima cuenta
la unión diaria de calor, helada y lluvia intensa en ERA5, 1991–2020; no es
estación en parcela ni días de parada. Logística aplica las anclas a cada
arco y combina sus notas con 0,25/0,25/0,50 para Ourense, Aretxabaleta y
Valladolid. Es un índice analítico por piezas buenas equivalentes, no coste,
tráfico o preferencias adicionales del usuario. Se conservan los pesos de
destino 0,25/0,50/0,75 y la variante Steyr, sin afirmar estabilidad global.

El [benchmark salarial](../data/emplazamiento/coste-laboral.json) compara la
columna anual publicada de Oficial Primera de oficio/taller, sin asignación
legal CNC, cargas empresariales o complementos condicionados supuestos.
Distribuidores mide categorías publicadas dentro del ámbito común; un
censo incompleto produce intervalos, no ausencia. Las redes publicadas y
las capacidades afines también tienen notas preliminares en la matriz;
no demuestran acometidas suficientes o acuerdos de cooperación.

El [contraste de formación y ayudas](../data/emplazamiento/empleo-formacion-ayudas.json)
identifica una oferta diferenciada pertinente accesible en cada alternativa:

| Parcela | Centro y oferta contrastada | Máximo indicativo entre ida y vuelta |
|---|---|---:|
| Magaz | IES Trinidad Arroyo, Mecanizado | 12,4 min |
| Ircio | Instituto Técnico Industrial de Miranda, Mecanizado | 12,8 min |
| PLATEA | IES Segundo de Chomón, Automatización y Robótica Industrial | 11,1 min |
| ALI-30 | CPIFP Corona de Aragón, Mecanizado | 16,0 min |
| PLISAN | IES Politécnico de Vigo, Mecanizado | 38,7 min |
| Reigosa | IES Politécnico de Vigo, Mecanizado | 33,3 min |

Son rutas OSRM `driving` entre referencias del recinto o dirección y la
parcela, sin tráfico real ni servicio de transporte colectivo. Se comprueban
ambos sentidos frente al mismo umbral de 60 minutos. Una oferta acredita
25 puntos de formación; los módulos ordinarios del mismo ciclo no se cuentan
como familias independientes. Con base laboral industrial y censo adicional
pendientes, Acceso a mano de obra cualificada conserva **25–100** en las seis
alternativas. No equivale a disponibilidad de personas para contratar.

En ayudas se han contrastado programas regionales y una convocatoria
territorial de I+D para Palencia. Las condiciones empresariales y tecnológicas
pendientes conservan intervalos; las convocatorias cerradas y los préstamos
no aportan puntos positivos como subvenciones activas. No encontrar otro
programa tampoco acredita ausencia. Por ello, este bloque todavía no
distingue las parcelas con una nota cerrada ni supone ingresos para el caso.

El [benchmark fiscal municipal](../data/emplazamiento/carga-impositiva-municipios.json)
usa una base convencional de IBI de 1.000.000 € y una cuota de tarifa de IAE
de 1.000 €. En el escenario gravado, esta última se multiplica por la
ponderación estatal de 1,29–1,35 y el coeficiente municipal de situación;
el escenario exento conserva solo el IBI. No se aplican bonificaciones.

| Parcela / municipio | Intervalo del benchmark municipal anual | Nota fiscal |
|---|---:|---:|
| Magaz de Pisuerga | Sin intervalo vigente cerrado | 0–100 |
| Ircio / Miranda de Ebro | 5.500–14.132 € | 0–75 |
| PLATEA / Teruel | 4.440–7.086 € | 75–100 |
| ALI-30 / Zaragoza | 4.000–9.062,50 € | 50–100 |
| PLISAN / Salvaterra de Miño | 4.000–7.442,50 € | 75–100 |
| Reigosa / Ponte Caldelas | Sin intervalo vigente cerrado | 0–100 |

Son escenarios comparativos, no liquidaciones ni valoraciones catastrales de
las parcelas. Magaz conserva un dato de 2025 sin vigencia 2026 confirmada;
Ponte Caldelas requiere acotar el posible tipo industrial diferenciado.
Sus cálculos histórico o general no fijan notas actuales. En Zaragoza la
base convencional es exactamente 1.000.000 €, por lo que no supera el umbral
industrial estricto superior a ese importe; esto no determina el tipo del
inmueble real. El recargo provincial del IAE queda desconocido y separado,
no supuesto cero. El índice no expresa la carga tributaria total ni incluye
impuestos de construcción.

El [coste de agua](../data/emplazamiento/coste-agua.json) usa el perfil común
de 10.000 m³/año, sin IVA, saneamiento ni acceso inicial. Ircio obtiene
**50 puntos**: la tarifa no doméstica general y la red municipal publicada
permiten acotar el coste entre **20.855 y 22.554,12 €/año**, ambos dentro de
la misma categoría de nota. Son cotas conservadoras que cubren dos lecturas
del tramo ambiguo, no una factura exacta. La ordenanza publicada desde 2022
declara continuidad; no se ha localizado una modificación posterior.

Para Teruel, los escenarios de todas las clases Q3 publicadas dan
**9.489,64–9.629,49 €/año**, incluido el cargo recurrente obligatorio de
inversión del suministro. Esa envolvente evita elegir una equivalencia entre
caudal Q3 y diámetro; no es coste de obra de la planta. Correspondería a
100 puntos en la tarifa municipal, pero **no se traslada a PLATEA** sin
atribución de ese régimen. Zaragoza conserva su cálculo municipal
condicionado; las restantes tarifas no cierran una nota. No se exige contrato
individual para un proxy público ni se convierte un dato desconocido en cero.

En Reigosa, el [comunicado municipal de 12-06-2025](https://pontevedra.gal/2025/06/12/o-concello-reclama-un-millon-de-euros-a-ponte-caldelas-polo-abastecemento-de-auga-potabel-ao-poligono-da-reigosa/)
reclamaba regularizar el convenio de abastecimiento, que declaraba caducado
desde 2020. Se registra como condición fechada cuyo estado actual debe
aclararse; no acredita un corte actual ni ausencia de agua y no elimina la
red publicada del parque. Tarifa y régimen se distinguen de capacidad,
presión y aptitud para el proceso.

Los intervalos globales se solapan y no identifican una elección. No se
ordenarán parcelas por su cota inferior. El balance señala mayor margen de
incertidumbre en demanda local y subvenciones, seguidas de carga impositiva;
después, cualificación laboral, seguridad, agua y residuos. Esta prioridad
orienta la recogida comparable de datos públicos, sin exigir contratos.
En paralelo se mantiene el cribado físico y legal con el programa espacial
común; ninguna nota compensa una incompatibilidad. Los ejemplos de ciclos,
recursos o cuerpos de máquinas no son requisitos previos para elegir.

## Almacenamiento dentro del emplazamiento

Todo el almacenamiento debe quedar dentro, por decisión del usuario.
Se conservan las dos hipótesis de entregas ya aceptadas. Para comprobar el
encaje se propone como referencia **entregas continuadas durante la parada**;
las suspendidas quedan como sensibilidad condicionada a coordinación con el
cliente. Es una hipótesis de diseño del agente tras el contraste con Exa
solicitado por el usuario, sin atribuir un calendario real a HORSE.

La [directiva logística ZF, versión 2022, §3.2](https://cdn.zf-lifetec.com/uploads/Global_Logistics_Directive_2022_20250319_bd52a76bbf.pdf)
exige atender los programas de entrega también durante el cierre previsto
del proveedor. El [manual Autoneum BGEU de octubre de 2019, §4.4, página PDF 14](https://autoneum.com/content/content-images/Documents/Guidelines-and-Policies/BG-EU/Archive/BGEU-Supplier-Logistics-Manual-SLM-October-2019-EN.pdf)
distingue el cierre del cliente, incorporado al programa, del cierre del
proveedor, durante el que debe mantener las retiradas o entregas acordadas.
Son documentos de esas cadenas de suministro; respaldan la regla de
planificación, sin imponer sus contratos a nuestro caso.

Por tanto, no se presume una suspensión favorable del cliente para reducir
el espacio necesario. La referencia mantiene expedición y servicios durante
el cierre productivo, sin añadir horas de fabricación en agosto. La variante
suspendida no exige la reserva específica de esas entregas; no se conserva
artificialmente el mismo stock en ambos escenarios.

Los bastidores finales aceptados contienen doce piezas de una familia y
ocupan 1.200 × 1.000 mm. La
[reserva calculada](../results/emplazamiento/reserva-cierre.json) para mantener
las entregas durante el cierre contiene 1.406 bastidores por familia.
La reserva más protección equivalente a dos reposiciones diarias, si
coinciden, contiene 1.607 por familia. La protección no representa un nivel
de servicio validado.

### Disposición selectiva propuesta

Se construye una disposición con acceso a cada posición, dos filas espalda
con espalda y calles compartidas. El bastidor presenta 1 m al pasillo y
1,2 m de fondo. Se reservan 0,1 m por posición en cada eje para desarrollar
apoyos y holguras; esa reserva es una hipótesis geométrica del agente.

La [ficha Jungheinrich EFG 320](https://media.prod.shop.jungheinrichcloud.com/PCMSS/en/0381d4f6a0d51ceda344dc78f3457f4dd8532ed9.pdf),
tabla VDI de septiembre de 2024, página PDF 6, da radio de giro de 1.985 mm,
distancia de carga de 364 mm y radio interior de 562 mm. Con la
[regla de Toyota](https://toyota-forklifts.es/guias/guia-ancho-pasillo/) para
cuatro ruedas y ancho de carga de 1.000 mm, el pasillo calculado es
1.985 + 364 + 1.200 + 200 = 3.749 mm. Se exploran **3,8 y 4,2 m** como
anchos de estudio. Falta comprobar protecciones, voladizos, accesos y
separación de peatones. No se selecciona esa carretilla ni se valida su
capacidad residual a la altura y centro de carga del conjunto.

El cálculo explora rectángulos compactos, con relación entre lados no mayor
que dos. Incluye un pasillo por cada separación entre pares de filas, otro
en cada borde y dos calles transversales. Se elige el menor rectángulo del
conjunto explorado para cada hipótesis. No es una optimización de todas las
tecnologías de almacenamiento ni una implantación sobre las parcelas.

| Niveles, incluido suelo | Reserva sola, m² | Reserva + dos reposiciones coincidentes, m² |
|---|---:|---:|
| Uno, sin apilar | 11.074–11.858 | 12.493–13.368 |
| Dos, en estantería | 5.742–6.165 | 6.553–7.040 |
| Tres, en estantería | 3.988–4.295 | 4.472–4.811 |

Los rangos corresponden a los dos anchos de pasillo. Los niveles superiores
necesitan una estantería dimensionada y comprobaciones de altura, carga,
manutención e incendio; no significan apilar directamente los bastidores.
Estas áreas cubren solo los bloques indicados. Faltan ciclo, preformas,
material en curso, vacíos, no conformes, recepción y expedición. Con entregas
suspendidas desaparece la reserva específica de agosto, pero no los demás
stocks ni sus espacios.

### Consecuencias para las alternativas

La [identificación vigente](../data/emplazamiento/identificacion-inmuebles.json)
es la fuente de referencias, superficies catastrales y capturas. Magaz M2-12
ya corresponde a **9590312UM7499S, calle Quiñones 2, de 7.538 m²**.
Se ha contrastado el extremo triangular de la manzana 2 del plano ICECYL
con Catastro y Google Earth.

- La disposición selectiva a un nivel de la reserva continuada supera por
  sí sola la parcela completa de Magaz, Ircio y PLISAN. Esa combinación de
  tecnología y política de entrega no cabe en ellas; no se descartan las
  parcelas para todas las alternativas técnicas.
- En Magaz, la edificabilidad de ficha de 0,76 m²/m² aplicada al área
  catastral da un techo aritmético de 5.728,88 m² construidos. Incluso la
  reserva sola a dos niveles del modelo supera ese techo. Tres niveles
  dejarían aritméticamente unos 1.434–1.741 m² construidos para todas las demás
  funciones. Sin embargo, la comprobación del perímetro que sigue impide
  implantar ese almacén como un único bloque rectangular. El área edificable
  por sí sola no demuestra encaje.
- Para PLATEA no se utiliza la parcela catastral de 62.380 m² como capacidad
  del lote comercial LI-1.7. La correspondencia de perímetros sigue abierta.
- ALI-30 conserva exclusivamente **33.773 m² del Catastro**. El margen de
  área bruta frente a este bloque de almacén no demuestra encaje de la
  planta ni suficiencia de servicios.

La comparación de superficie bruta no modifica notas ni admisibilidad. La
selección exige incorporar las otras zonas y contrastar sus condiciones en
cada inmueble.

### Límite rectangular de Magaz M2-12

El [GML catastral](../data/emplazamiento/geometria/magaz-m212.gml), en
EPSG:25830, contiene veinte vértices distintos. Se construyen tres rectas
paralelas a los lados dominantes y se desplazan hacia fuera hasta contener
todos los vértices, incluido el extremo redondeado. Su intersección forma
un triángulo exterior de **7.738,8802 m²**. Su área es una construcción
geométrica auxiliar; la superficie de parcela adoptada sigue siendo
**7.538 m² del Catastro**.

La cota de media área para cualquier rectángulo inscrito en un triángulo,
sin fijar su giro, está tratada por
[Bird (1971), pp. 759–760](https://pubs.nctm.org/view/journals/mt/64/8/article-p759.xml).
El registro editorial explicita ese alcance; el artículo completo es de
acceso restringido. Como la parcela está contenida en el triángulo, todo
rectángulo íntegro dentro de ella tiene como máximo **3.869,4401 m²**,
incluso sin descontar retranqueos.

El [resultado reproducible](../results/emplazamiento/cota-rectangular-magaz.json)
contrasta esa cota con los menores bloques explorados a tres niveles:
3.987,50 m² para la reserva sola y 4.471,50 m² para reserva más dos
reposiciones coincidentes. Ambos la superan. Por tanto, esa disposición en
un único rectángulo no cabe en Magaz en ningún giro. El cálculo compara
valores sin redondear y verifica la contención de todos los vértices.
No descarta formas adaptadas, bloques separados, otras tecnologías ni la
parcela para cualquier escenario. Tampoco acredita el resto de la planta.

## Programa común para el cribado espacial

La comparación conserva 300.000 piezas buenas de cada familia y año,
procesamiento y control de culata y cigüeñal con sus auxiliares, automatización
y lavado acordados. Se excluyen montaje y ensayo del motor. Las rutas generales
están en la [entrada de producción](../data/emplazamiento/produccion-preliminar.json).

Para el contraste espacial se mantiene el bloque de almacenamiento ya
estudiado de **4.811,06 m²**: entregas continuadas durante agosto, reserva más
dos reposiciones coincidentes, tres niveles y pasillo de 4,2 m. Es una
configuración preliminar; quedan pendientes estantería, manutención e incendio.
Las variantes de entrega y almacenamiento permanecen como sensibilidad.

Las funciones adicionales son producción de ambas familias; laboratorio;
herramientas y mantenimiento; servicios industriales y residuos; personal;
recepción y expedición; preformas, WIP, ciclo, no conformes y retornables que
no estén ya incluidos en el bloque anterior. Cada zona se contabiliza una vez.
Su reserva adicional, `A`, sirve para comprobar el umbral de cada alternativa:

| Parcela | Margen máximo para funciones adicionales después del bloque | Alcance del dato |
|---|---:|---|
| Magaz M2-12 | El bloque rectangular supera la cota geométrica | No cabe esa disposición de almacén en un único rectángulo; otras formas siguen abiertas |
| Ircio 14.14 | 1.188,94 m² | Cota antes de descontar retranqueos y geometría; no superficie útil |
| PLISAN LE-3.6 | 1.309,39 m² construidos | Diferencia frente a los 6.120,45 m² edificables publicados del lote; falta geometría |
| A Reigosa P-08 | 7.188,94 m² | Resto geométrico de la envolvente comprobada de 100 × 120 m; todavía no superficie útil |
| PLATEA LI-1.7 | 19.829,19 m² de ocupación teórica | 70 % del lote comercial menos el bloque; perímetro y retranqueos pendientes |
| PLAZA ALI-30 | 20.518,69 m² de ocupación teórica | 75 % de los 33.773 m² catastrales menos el bloque; forma y retranqueos pendientes |

Son cotas o márgenes de estudio, con bases distintas indicadas; no seis
superficies útiles equivalentes. Si `A` supera una cota, esa combinación no
puede encajar; quedar por debajo no demuestra encaje. Exteriores, accesos,
maniobras y servicios también deben mantenerse dentro de sus límites.

Esto centra la siguiente comprobación: Ircio y PLISAN solo mantienen esa
configuración si todas las funciones adicionales pueden resolverse dentro
de unos 1.200–1.300 m². Las tres parcelas mayores conservan márgenes superiores,
aunque todavía con condiciones por contrastar. El margen no añade un criterio
ni una nota: sirve para la aptitud física del programa común.

Una **reserva funcional de estudio** es una asignación explícita de espacio
que puede explorarse y revisarse; una **necesidad acreditada** procede de
cantidades y geometrías justificadas. No se adopta una reserva arbitraria
para excluir una parcela. Se profundiza solo hasta resolver los umbrales
que puedan cambiar la comparación, sin exigir ciclos detallados o CAM.

El [contraste de instalaciones comparables](../data/emplazamiento/envolventes-lineas-referencia.json)
recoge líneas publicadas por GROB y la nave de componentes de BMW Hams Hall.
Las fuentes primarias localizadas no publican conjuntamente superficie
instalada delimitada y capacidad por familia. El reportaje secundario de
Hams Hall tampoco delimita todos los auxiliares ni el área de cigüeñal.
No se trasladan ratios de m² por pieza al caso. Sigue pendiente una envolvente
conceptual por bloques que permita contrastar los márgenes críticos; esta
laguna no se cubre sumando cuerpos de máquinas o añadiendo un porcentaje sin
fundamento.

El [balance inverso de producción](../results/emplazamiento/produccion-preliminar.json)
y las referencias de máquinas quedan como auxiliares disponibles para una
comprobación crítica posterior. Sus ejemplos de uno a tres recursos y el
supuesto de inducción de 60 s no son requisitos pendientes que deban
completarse antes de comparar ubicaciones. Las huellas de máquinas aisladas
no representan la superficie de planta.

## Condiciones publicadas de A Reigosa P-08

A Reigosa P-08 sustituye a la nave de Valladares, que carecía de dirección
suficiente. El nuevo ID `ESP-GAL-03` corresponde a **4747153NG3944N**,
LG PL. INDUSTRIAL REIGOSA 8, Ponte Caldelas, **21.470 m² catastrales**.
Se han contrastado el [parcelario oficial](https://www.xesturgalicia.com/tmpl/poligono/308/Parcelario.pdf),
la [localización aérea de Xestur](https://www.xesturgalicia.com/tmpl/poligono/308/reigosamaps.jpg),
el croquis catastral y Google Earth. Es una parcela en compra y no hereda
áreas construidas, rentas o servicios de la nave retirada.

La [oferta de Xestur](https://www.xesturgalicia.com/index.php?id=308&opcion=solodisp&seccion=imprimir)
identifica P-08; el precio publicado sin bonificación en la ficha es
2.045.276,88 €, que no se recalcula sobre el área catastral ni se presenta
como coste total de implantación. La ordenanza publicada permite un cribado
con ocupación del 70 % y edificabilidad de 0,85 m²/m² para esta clase de
parcela, pendientes de comprobar en su cadena de vigencia y aplicación.
Sobre la superficie catastral, los techos aritméticos son 15.029 m² de
ocupación y 18.249,50 m² construidos. Retranqueos, geometría y servidumbres
pueden limitar el aprovechamiento; las acometidas individuales siguen
pendientes.

## Cribado geométrico de A Reigosa P-08

El [GML descargado del Catastro](../data/emplazamiento/geometria/reigosa-p08.gml)
aporta los vértices en EPSG:25829. Se toma el borde norte junto al vial como
frente de estudio y se aplican 10 m en ese borde y 5 m en los restantes,
según los parámetros publicados. La identificación jurídica del frente, la
vigencia urbanística y otros condicionantes continúan pendientes.

El [cálculo por semiplanos](../results/emplazamiento/encaje-preliminar.json)
comprueba los vértices completos de cada rectángulo, sin sustituir la
parcela por su caja envolvente:

| Prueba paralela al frente | Resultado geométrico | Ocupación |
|---|---|---:|
| Envolvente de estudio de 100 × 120 m | Encaja con los retranqueos planteados | 12.000 m² |
| Envolvente de estudio de 120 × 120 m | No hay posición factible en esa orientación | 14.400 m² |
| Almacén de estudio de 58,6 × 82,1 m dentro del primero | Contenido en el rectángulo base | 4.811,06 m² |

El segundo resultado no excluye otros giros o formas de edificio. No se
propone la franja de ampliación de 20 × 120 m que habría dependido de ese
encaje. La diferencia de 7.188,94 m² entre base y almacén sirve para estudiar
las demás zonas; incluye todavía las reservas que exijan estructura,
cerramientos y distribución. No es superficie útil acreditada ni el área
ya dimensionada de producción.

El [plano de estudio](../results/emplazamiento/encaje-reigosa-p08.svg) distingue
parcela, retranqueos, rectángulo base y almacén. El rectángulo de 100 × 120 m
es una prueba de envolvente espacial, no un proyecto de nave. Sus dimensiones
no son necesidades de planta deducidas de su capacidad.
Este resultado no activa A-02 ni I-01. Las
[entradas](../data/emplazamiento/encaje-preliminar.json) declaran las hipótesis
y el cálculo rechaza una dimensión de almacén desfasada respecto a su fuente.

## Inventario actual y modalidad de implantación

| ID | Propuesta | Superficie de referencia | Identificación |
|---|---|---:|---|
| ESP-CYL-01 | Magaz, M2-12 | 7.538 m² catastrales | 9590312UM7499S |
| ESP-CYL-02 | Ircio, 14.14 | 6.000 m² catastrales | 6832414WN0263S |
| ESP-ARA-01 | PLATEA, LI-1.7 | 35.200,36 m² del lote comercial | Unidad catastral mayor; perímetro del lote por contrastar |
| ESP-ARA-03 | PLAZA, ALI-30 | 33.773 m² catastrales | 6922921XM6162D |
| ESP-GAL-01 | PLISAN, LE-3.6 | 8.744 m² catastrales | 36050A07101428 |
| ESP-GAL-03 | A Reigosa, P-08 | 21.470 m² catastrales | 4747153NG3944N |

Son seis propuestas de trabajo, dos por región, sin admisibilidad ni elección
cerradas. El inventario actual está compuesto por parcelas en compra. El
usuario aclara que no es necesario que la parcela tenga una nave existente
y que el proyecto de construcción de la nave queda fuera del alcance del
trabajo. Por tanto, se mantiene la evaluación de parcelas mediante una
envolvente preliminar; no se desarrolla un proyecto constructivo.

Las naves existentes en compra o alquiler siguen siendo opciones posibles,
sin exigir su presencia en el inventario ni excluirlas por la composición
actual de este. Cada propuesta se evaluará con la misma base de necesidades.
La comparación sigue los [criterios y prioridades del usuario](../data/emplazamiento/mis_valoraciones.md),
incluido el precio del suelo. Quedan fuera el proyecto de nave y el estudio
de costes de construcción, edificación o adecuación y de plazos de obra.
El predimensionado comprueba únicamente la aptitud física para alojar la
planta; no incorpora nuevos criterios de valoración.

### Precio del suelo: contraste parcial

Los [datos de oferta](../data/emplazamiento/precios-suelo.json), consultados
el 16 de octubre de 2026, conservan fuente, vigencia y tratamiento fiscal:

| Parcela | Importe base publicado | Precio unitario | Condición para comparar |
|---|---:|---:|---|
| Magaz M2-12 | 137.524,31 € | 18,24 €/m² publicado | Tarifa ICECYL 2026–2027; IVA del 21 % aparte |
| Ircio 14.14 | 186.120,00 € | 31,02 €/m² publicado | Tarifa ICECYL 2026–2027; IVA del 21 % aparte |
| PLATEA LI-1.7 | ND | ND | Ficha sin precio |
| PLAZA ALI-30 | ND | ND | Catálogo sin precio |
| PLISAN LE-3.6 | 695.982,58 € | 79,60 €/m² calculado | Anuncio del 31-03-2026, IVA excluido; vigencia y disponibilidad actuales pendientes |
| A Reigosa P-08 | 2.045.276,88 € | 95,00 €/m² publicado | Tratamiento de IVA no indicado; bonificación separada, sin adoptar su concesión |

El precio unitario interpreta la superficie comercial de cada oferta; no
se recalcula sobre Catastro ni cambia el área utilizada para el encaje.
En PLISAN es el cociente del importe y los 8.743,50 m² comerciales,
redondeado a dos decimales. Se conserva como cálculo, no como tarifa
publicada. El catálogo actual no muestra LE-3.6; esa ausencia no demuestra
adjudicación ni retirada. Los importes aún no permiten una puntuación
homogénea de los seis inmuebles: faltan dos precios y aclaraciones de
vigencia e impuestos. No se completan con ceros ni con costes de nave.

El calendario nominal se aplica a los seis IDs vigentes: PLISAN queda en
Salvaterra de Miño y A Reigosa en Ponte Caldelas. Sus días locales de 2025
proceden del DOG; el resto de reglas productivas permanece acordado en las
[entradas de calendario](../data/emplazamiento/calendario-2025.json).

## Cálculo reproducible

Las [entradas de disposición](../data/emplazamiento/almacenamiento-preliminar.json)
declaran fuentes e hipótesis. Los
[resultados](../results/emplazamiento/almacenamiento-preliminar.json) conservan
dimensiones, capacidad, cribado por área bruta y huellas de las entradas:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_almacenamiento_preliminar.py data/emplazamiento/almacenamiento-preliminar.json --salida results/emplazamiento/almacenamiento-preliminar.json
.\scripts\uv.ps1 run --locked python scripts/calcular_encaje_preliminar.py
.\scripts\uv.ps1 run --locked python scripts/calcular_cota_rectangular.py
.\scripts\uv.ps1 run --locked python scripts/calcular_indicadores_emplazamiento.py
.\scripts\uv.ps1 run --locked python scripts/evaluar_comparacion_emplazamientos.py
```
