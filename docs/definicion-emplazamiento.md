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

La [evidencia del ecosistema](../data/emplazamiento/ecosistema-industrial.json)
reúne veinticinco actores con capacidades o actividades publicadas y tiempos
viales OSRM en ambos sentidos dentro de la [red logística](../data/emplazamiento/red-logistica.json).
En distribuidores, `ESP-ARA-03`, `ESP-GAL-01` y `ESP-GAL-03` acreditan las
cinco categorías publicadas a $\le 90$ min (`100` puntos), y `ESP-CYL-01` y
`ESP-CYL-02` cuatro de cinco (`[80, 100]`). En competencia, `ESP-CYL-01`,
`ESP-ARA-03`, `ESP-GAL-01` y `ESP-GAL-03` acreditan las cuatro familias de
capacidad publicada a $\le 90$ min (`100` puntos), y `ESP-CYL-02` tres de
cuatro (`[75, 100]`). `ESP-ARA-01` conserva `[0, 100]` en ambos criterios al no
haberse identificado cobertura local en censo abierto a $\le 90$ min de Teruel,
sin suponer ausencia. En demanda local, de acuerdo con la práctica profesional
de la cadena de suministro automotriz (CLEPA / SERNAUTO), los componentes
mecanizados del bloque motor (culatas y cigüeñales) se suministran a plantas de
fabricación y ensamblaje de motores (*engine / powertrain plants*), por lo que
únicamente se contabiliza a HORSE Valladolid (motores a $\le 90$ min de Magaz,
cerrando **25 puntos** en `ESP-CYL-01` conforme al censo público oficial de
plantas de motores/tren motriz), mientras que las plantas finales de
carrocería/vehículo o ferrocarril sin ensamblaje de motores térmicos acreditado
in situ (Renault Palencia, Iveco Valladolid, Mercedes-Benz Vitoria, Stellantis
Figueruelas, CAF Zaragoza y Stellantis Vigo) quedan registradas como contexto
industrial sin puntuar como compradores directos de culatas y cigüeñales (**0
puntos** en las cinco parcelas restantes). El ecosistema puede facilitar
contactos con socios, pero la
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

| Parcela | Exposición climática (días/año) | Logística BASE | Distribuidores | Competencia | Benchmark salarial anual | Residuos |
|---|---:|---:|---:|---:|---:|---:|
| Magaz (`ESP-CYL-01`) | 38,13 (75) | 75 | 80–100 | 100 | 22.804,04 € (75) | 100 |
| Ircio (`ESP-CYL-02`) | 22,10 (75) | 56,25 | 80–100 | 75–100 | 28.691,55 € (50) | 100 |
| PLATEA (`ESP-ARA-01`) | 48,37 (50) | 18,75 | 100 | 25–100 | 21.177,75–22.894,15 € (75) | 25–100 |
| ALI-30 (`ESP-ARA-03`) | 47,57 (50) | 37,50 | 100 | 100 | 22.443,49 € (75) | 100 |
| PLISAN (`ESP-GAL-01`) | 5,40 (100) | 37,50 | 100 | 100 | 26.045,19 € (50) | 100 |
| Reigosa (`ESP-GAL-03`) | 11,97 (100) | 37,50 | 100 | 100 | 26.045,19 € (50) | 100 |

Los [indicadores reproducibles](../results/emplazamiento/indicadores-emplazamiento.json)
conservan fuentes, ajustes a red y coordenadas de rejilla. El clima cuenta
la unión diaria de calor, helada y lluvia intensa en ERA5, 1991–2020; no es
estación en parcela ni días de parada. Logística aplica las anclas a cada
arco y combina sus notas con 0,25/0,25/0,50 para Ourense, Aretxabaleta y
Valladolid. Es un índice analítico por piezas buenas equivalentes, no coste,
tráfico o preferencias adicionales del usuario. Se conservan los pesos de
destino 0,25/0,50/0,75 y la variante Steyr, sin afirmar estabilidad global.
Para `ESP-ARA-01` (PLATEA Teruel), el corredor de la autovía A-23 hacia
Sagunto/Castellón/Valencia y el entorno industrial de Teruel sitúan a $\le 90$
min en ambos sentidos las cinco categorías de distribuidores (Hierros Játiva en
Teruel a ~10 min, Suministros Industriales Fandos en Teruel a ~9 min,
Mecánicas Segorbe en Segorbe a ~56 min, Petroshore en Onda a ~83 min y Rovalma
en Sagunto a ~69 min, cerrando **100 puntos** en `Acceso a distribuidores`), al
menos una familia de competencia (`mecanizado_precision` en Mecánicas Segorbe a
~56 min, `[25, 100]` en `Competencia`) y un gestor autorizado de virutas
férreas y no férreas (`LER 12 01 01` y `12 01 03` en Recuperaciones Hermanos
Roca S.L., NIMA `4600001881`, Sagunto a ~68 min, acotando `Gestión de residuos`
a `[25, 100]`).

El [benchmark salarial](../data/emplazamiento/coste-laboral.json) compara la
retribución anual de Oficial Primera de oficio/taller, sin asignación
legal CNC, cargas empresariales o complementos condicionados supuestos.
En Palencia (`ESP-CYL-01`), la tabla definitiva de 2023 (BOP Palencia n.º 94,
22.804,04 €/año) permanece en ultraactividad al no haberse publicado convenio
2024–2026 hasta diciembre de 2025, obteniendo `75` puntos. En Teruel
(`ESP-ARA-01`), se aplica la anualización explícita conforme al texto articulado
del Convenio del Metal de Teruel (BOP Teruel n.º 160 de 21-08-2024 y revisión
salarial 2025 en BOP Teruel n.º 90 de 16-05-2025): 365 días naturales de salario
base más 60 días de las dos gratificaciones extraordinarias de 30 días (425 días
a 49,83 €/día = 21.177,75 €/año; o 22.894,15 €/año incluyendo plus de asistencia
y transporte en 220 jornadas efectivas para las 1.756 h/año del art. 9), cayendo
ambas cotas dentro del tramo `>20.000–25.000 €/año` (`75` puntos).

En [residuos y seguridad](../data/emplazamiento/residuos-seguridad.json), de
acuerdo con las guías técnicas de MITECO, el documento europeo BREF *Surface
Treatment of Metals and Plastics* y la Guía IHOBE de mecanizado, la generación
de lodos de filtración/decantación de mecanizado y rectificado (`LER 12 01 14*`
/ `12 01 15` / `12 01 18*`) es físicamente inherente al proceso de rectificado
de precisión de cigüeñales y mecanizado con fluidos de corte, por lo que las
cuatro familias se evalúan como obligatorias. El contraste de gestores
autorizados (GECV, Gobierno de Aragón —incluido Derichebourg España S.A., NIMA
`500009724`, en La Muela a 13,34 min de PLAZA para virutas férreas y no férreas
`LER 12 01 01` y `12 01 03`—, GVA Comunitat Valenciana —Recuperaciones Hermanos
Roca S.L., NIMA `4600001881`, en Sagunto a 68 min de PLATEA— y SIRGA Xunta,
incluida la [ficha SIRGA de CODISOIL en O Porriño](../data/emplazamiento/autorizaciones/codisoil-porrino-sirga.pdf))
y de tiempos viales OSRM a $\le 90$ min cierra **100 puntos** (4 de 4 familias)
en cinco alternativas (`ESP-CYL-01`, `ESP-CYL-02`, `ESP-ARA-03`, `ESP-GAL-01` y
`ESP-GAL-03`), mientras `ESP-ARA-01` queda en `[25, 100]` (virutas férreas y no
férreas acreditadas en Sagunto a $\le 90$ min; fluidos, envases y lodos a ~99,8
min en Cadrete). En **seguridad patrimonial del polígono**, la evaluación sobre
el censo público oficial de las cuatro medidas de la rúbrica (`alumbrado_vial`,
`videovigilancia_cctv`, `control_accesos_barrera_o_lectura_matriculas`,
`vigilancia_presencial_o_patrulla_entidad_conservacion`) cierra puntuaciones
puntuales en las seis alternativas: **100 puntos** en `ESP-ARA-03` (PLAZA, con
Entidad de Conservación, patrulla 24 h, CCTV, LPR y alumbrado) y `ESP-GAL-01`
(PLISAN, con alumbrado, CCTV, control LPR y vigilancia del Consorcio); **75
puntos** en `ESP-ARA-01` (PLATEA, alumbrado + CCTV + LPR) y `ESP-GAL-03` (A
Reigosa, alumbrado + CCTV + LPR); **50 puntos** en `ESP-CYL-02` (Ircio,
alumbrado + cámaras municipales de accesos); y **25 puntos** en `ESP-CYL-01`
(Magaz, alumbrado vial).

El [contraste de formación y ayudas](../data/emplazamiento/empleo-formacion-ayudas.json)
identifica dos familias formativas diferenciadas pertinentes accesibles a
$\le 60$ min en las seis alternativas (`50` puntos de formación) y evalúa la
base laboral industrial en esa misma cuenca funcional de desplazamiento de
$\le 60$ min (*commuting zone* conforme a metodología Eurostat/OCDE e INE, con
datos de `MUNCNAE0926.xlsx`, septiembre de 2026):

| Parcela | Centros y dos familias formativas contrastadas ($\le 60$ min) | Afiliados industriales (municipio / cuenca $\le 60$ min) | Nota cualificación |
|---|---|---:|---:|
| Magaz (`ESP-CYL-01`) | IES Trinidad Arroyo (`mecanizado` y `mecatronica`, 12,4 min) | 222 / > 3.500 | 100 |
| Ircio (`ESP-CYL-02`) | ITIM (`mecanizado`, 12,8 min) y CIFP Río Ebro (`automatizacion`, 10,8 min) | 3.749 / > 3.749 | 100 |
| PLATEA (`ESP-ARA-01`) | IES Segundo de Chomón (`automatizacion` y `mecanizado`, 11,1 min) | 2.138 / > 2.138 | 100 |
| ALI-30 (`ESP-ARA-03`) | CPIFP Corona de Aragón (`mecanizado` y `automatizacion`, 16,0 min) | 38.758 / > 38.758 | 100 |
| PLISAN (`ESP-GAL-01`) | IES Politécnico de Vigo (`mecanizado` y `mecatronica`, 38,7 min) | 896 / > 22.000 | 100 |
| Reigosa (`ESP-GAL-03`) | IES Politécnico de Vigo (`mecanizado` y `mecatronica`, 33,3 min) | 561 / > 22.000 | 100 |

Son rutas OSRM `driving` en ambos sentidos frente al umbral de 60 minutos. Al
evaluar la base laboral en la cuenca de desplazamiento de $\le 60$ min coherente
con la oferta formativa, las seis alternativas superan holgadamente los 1.000
afiliados industriales (`50` puntos de base laboral, cerrando **100 puntos** en
las seis parcelas). No equivale a disponibilidad de personas para contratar.

En **acceso a subvenciones**, se evalúa el marco público objetivo de programas
activos a fondo perdido en las cuatro categorías de la rúbrica (`equipamiento
productivo`, `I+D/cooperacion`, `eficiencia de procesos`, `formacion/empleo`)
conforme al Mapa de Ayudas de Estado de Finalidad Regional 2022–2027 (Decisión
CE C(2022) 1545 final y RD 619/2022 de Incentivos Regionales) y las agencias
autonómicas/estatales (ICECYL, IAF/FITE, IGAPE, IDAE/INEGA, ECYL/INAEM/TR349V).
Cinco emplazamientos (`ESP-CYL-01` en Palencia, zona `c` 15 % + ICECYL;
`ESP-CYL-02` en Miranda de Ebro, zona `c` + Municipio de Transición Justa de
Garoña e ICECYL; `ESP-ARA-01` en Teruel, zona `c` 15 % + FITE + ayudas al
funcionamiento; `ESP-GAL-01` y `ESP-GAL-03` en Pontevedra, zona `c` 15 % +
IGAPE) cuentan con cobertura activa en las **4 de 4 categorías (100 puntos)**.
En cambio, **Zaragoza capital (`ESP-ARA-03`, PLAZA)** está expresamente excluida
de la Zona de Promoción Económica de Aragón por el artículo 1 del RD 619/2022 y
solo dispone de elegibilidad a fondo perdido en distritos censales específicos,
acreditando de forma general **3 de las 4 categorías (75 puntos)**. Esta
puntuación mide la cobertura territorial de programas públicos vigentes sin
suponer concesión ni ingresos en el flujo de caja base.

El [benchmark fiscal municipal](../data/emplazamiento/carga-impositiva-municipios.json)
usa una base convencional de IBI de 1.000.000 € y una cuota de tarifa de IAE
de 1.000 €. Conforme a la práctica financiera e industrial para horizontes de
operación de 5 a 15 años con cifra de negocios $\ge 1.000.000$ € (arts. 82.1.c,
86 y 87 TRLRHL), se adopta como referencia del caso base el **régimen ordinario
en operación estable (gravado con IAE: IBI + IAE ponderado por 1,29–1,35 y
coeficiente municipal de situación)**, conservando la exención temporal de dos
años de inicio de actividad (art. 82.1.b TRLRHL) como nota de sensibilidad. No
se aplican bonificaciones discrecionales.

| Parcela / municipio | Régimen estable gravado (caso base) | Sensibilidad exenta inicial (2 años) | Nota fiscal caso base |
|---|---:|---:|---:|
| Magaz de Pisuerga (`ESP-CYL-01`) | 6.990–7.050 € (SGFAL 2024/2025 + art. 17.4 TRLRHL) | 5.700 € | 75 |
| Ircio / Miranda de Ebro (`ESP-CYL-02`) | 8.324,51–12.889,55 € (cat. 2.ª calle, coef. 2,19) | 5.500–9.900 € | 0–50 |
| PLATEA / Teruel (`ESP-ARA-01`) | 6.968,40–7.086 € | 4.440 € | 75 |
| ALI-30 / Zaragoza (`ESP-ARA-03`) | 7.302,40–7.456,00 € (cat. 3.ª calle Castillo de Capua, coef. 2,56) | 4.000 € | 75 |
| PLISAN / Salvaterra de Miño (`ESP-GAL-01`) | 7.289,50–7.442,50 € | 4.000 € | 75 |
| Reigosa / Ponte Caldelas (`ESP-GAL-03`) | 5.790–5.850 € (tipo único 0,45 % ORAL Pontevedra 2026) | 4.500 € | 75 |

Son escenarios comparativos, no liquidaciones ni valoraciones catastrales de
las parcelas. En Zaragoza (`ESP-ARA-03`), la consulta del Callejero Fiscal de la
Ordenanza Fiscal n.º 13 del Ayuntamiento de Zaragoza asigna a la calle Castillo
de Capua (PLAZA) la **categoría fiscal 3.ª** (coeficiente de situación `2,56`),
acotando el coste anual a `7.302,40–7.456,00 €/año` y cerrando **75 puntos** en
cinco de los seis municipios (`ESP-CYL-01`, `ESP-ARA-01`, `ESP-ARA-03`,
`ESP-GAL-01` y `ESP-GAL-03`). En Miranda de Ebro (`ESP-CYL-02`), el Polígono de
Ircio tiene asignada la categoría 2.ª (coeficiente `2,19`), manteniendo `[0, 50]`
según aplique el tipo general (`0,55 %` $\rightarrow$ `8.324,51–8.455,91 €`, nota
`50`) o el diferenciado industrial (`0,99 %` $\rightarrow$ `12.724,51–12.889,55 €`,
nota `0`). El recargo provincial del IAE queda desconocido y separado, no
supuesto cero.

El [coste de agua](../data/emplazamiento/coste-agua.json) usa el perfil común
de 10.000 m³/año, sin IVA, saneamiento ni acceso inicial, adoptando las tarifas
oficiales municipales/consorciadas como proxy territorial público del servicio
de abastecimiento:
- **Magaz de Pisuerga (`ESP-CYL-01`)**: `8.354,32 €/año` (`0,8354 €/m³` según
  Ordenanza municipal en BOP Palencia, `<= 1,00 €/m³` $\rightarrow$ **100 puntos**).
- **Ircio / Miranda de Ebro (`ESP-CYL-02`)**: `20.855,00–22.554,12 €/año`
  (`2,09–2,26 €/m³`, tramo `> 2,00–3,00 €/m³` $\rightarrow$ **50 puntos**).
- **PLATEA / Teruel (`ESP-ARA-01`)**: `9.489,64–9.629,49 €/año` (`0,95–0,96 €/m³`
  en todas las clases Q3 de la Ordenanza n.º 21 de Teruel, `<= 1,00 €/m³`
  $\rightarrow$ **100 puntos**).
- **ALI-30 / Zaragoza (`ESP-ARA-03`)**: `18.875,23 €/año` (`1,8875 €/m³` según
  Ordenanza 24.25 de Zaragoza, tramo `> 1,00–2,00 €/m³` $\rightarrow$ **75 puntos**).
- **PLISAN / Salvaterra de Miño (`ESP-GAL-01`)**: `12.292,00 €/año` (`1,2292 €/m³`
  según Ordenanza del Consorcio de Augas do Louro en BOPPO n.º 168, tramo
  `> 1,00–2,00 €/m³` $\rightarrow$ **75 puntos**).
- **A Reigosa / Ponte Caldelas (`ESP-GAL-03`)**: `[75, 100]` (`6.893,88–13.700,00 €/año`
  entre la tarifa industrial del Concello de Ponte Caldelas y la tasa de
  abastecimiento en alta desde Pontevedra). El [comunicado municipal de 12-06-2025](https://pontevedra.gal/2025/06/12/o-concello-reclama-un-millon-de-euros-a-ponte-caldelas-polo-abastecemento-de-auga-potabel-ao-poligono-da-reigosa/)
  se registra como condición administrativa cuyo convenio estaba en revisión,
  sin acreditar corte ni ausencia de red.

Con estas decisiones operativas, **siete de los quince criterios presentan ya
incertidumbre nula (`0,00` puntos de anchura) en las seis alternativas**:
`Demanda local`, `Precio Suelo`, `Meteorología`, `Coste de mano de obra`,
`Acceso a mano de obra cualificada`, `Acceso a subvenciones` y `Seguridad`, y un
octavo criterio (`Carga impositiva`) está cerrado puntualmente en cinco de las
seis parcelas (incluida `ESP-ARA-03`). El porcentaje del peso total con
puntuación puntual exacta alcanza el **89,32 % en PLAZA (`ESP-ARA-03`)**, el
**83,50 % en PLISAN (`ESP-GAL-01`) y A Reigosa (`ESP-GAL-03`)**, el **80,58 % en
Magaz (`ESP-CYL-01`)**, el **71,85 % en PLATEA (`ESP-ARA-01`)** y el **64,08 %
en Ircio (`ESP-CYL-02`)**. Entre las tres parcelas físicamente aptas en el
escenario de referencia (`ESP-ARA-03`, `ESP-GAL-03` y `ESP-ARA-01`), los
intervalos globales quedan extraordinariamente acotados: **`[69,48, 72,51]` en
PLAZA (`ESP-ARA-03`, anchura de solo `3,03` puntos)**, **`[69,23, 73,73]` en A
Reigosa (`ESP-GAL-03`, anchura de `4,49` puntos)** y **`[61,80, 74,48]` en
PLATEA (`ESP-ARA-01`, anchura de `12,68` puntos)**, frente a las parcelas
excedidas en superficie bajo el filtro `A1` (`[75,80, 81,67]` en Magaz,
`[67,78, 73,73]` en PLISAN y `[58,96, 69,75]` en Ircio). En paralelo se ejecuta
el cribado físico y legal con el programa espacial común; ninguna nota compensa
una incompatibilidad.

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
No se trasladan ratios de m² por pieza al caso.

Para contrastar de forma reproducible los márgenes de las seis parcelas conforme
a la práctica estándar de ingeniería de plantas (Muther SLP Paso 5 *Space
Requirements*, Tompkins et al. *Facilities Planning* Cap. 1 y 3, VDI 5200 Fase 2
*Flächenbedarfsermittlung*, método de Guerchet $2{,}5\times\text{–}4{,}0\times$,
ISO 1:2016 y RD 486/1997), se ha construido la
[envolvente conceptual de planta por bloques funcionales](../data/emplazamiento/envolvente-planta-preliminar.json)
y su [cálculo reproducible](../results/emplazamiento/envolvente-planta-preliminar.json)
mediante [`scripts/calcular_envolvente_planta_preliminar.py`](../scripts/calcular_envolvente_planta_preliminar.py):

| Bloque funcional (`A`) / Zona exterior (`E_camiones`) | Cota mínima conservadora (m²) | Cota técnica estándar / dúo-tráiler (m²) |
|---|---:|---:|
| `PROD-CUL`: mecanizado, desbarbado, lavado y control en línea de culata | 420 | 720 |
| `PROD-CIG`: mecanizado, inducción, rectificado, equilibrado, lavado y control de cigüeñal | 650 | 1.100 |
| `SUP-01-07`: muelles/playas interiores de recepción y expedición, preformas (2 jornadas) y retornables vacíos | 650 | 950 |
| `SUP-02`: buffers WIP, cuarentena/no conformes y pasillos troncales | 220 | 380 |
| `SUP-03`: sala climatizada de metrología dimensional (CMM) y atemperamiento (ISO 1) | 110 | 180 |
| `SUP-04`: taller de preparación de herramientas (*presetting*), muelas y mantenimiento | 150 | 260 |
| `SUP-05-06`: central de taladrina/filtración, briquetado de viruta (Al y Fe), lodos `LER 12 01 14*` y compresores | 260 | 420 |
| `SUP-08`: vestuarios con taquillas dobles, duchas y oficinas técnicas (RD 486/1997) | 180 | 280 |
| **Total funciones adicionales cubiertas `A`** | **2.640** | **4.290** |
| **Techo cubierto de planta completa (almacén referencia 4.811,06 m² + `A`)** | **7.451,06** | **9.101,06** |
| `EXT-01`: playa de maniobra y atraque en muelles en diente de sierra (45°/60°, fondo 23–29 m con vial pasante) | 1.100 | 1.500 |
| `EXT-02`: circuito perimetral pasante (*drive-through* 4,5 m) y embocadura doble (7,5–8,0 m, entrada/salida simultánea) | 1.200 | 1.800 |
| `EXT-03`: franja lineal de desenganche rápido de **dúo-tráiler 32 m** (*drop strip* 4×40 m), espera (*staging*), aparcamiento y auxiliares | 900 | 1.500 |
| **Total superficie exterior compacta de camiones `E_camiones`** | **3.200** | **4.800** |
| **Superficie mínima total de parcela neta (nave + `E_camiones`)** | **10.651,06** | **13.901,06** |

Bajo la hipótesis de referencia (entregas continuadas durante el cierre de
agosto y almacén selectivo a 3 niveles con pasillo de 4,2 m = 4.811,06 m²) y
adoptando un **diseño industrial compacto sin sobredimensionar el terreno por
encima de $25.000\text{ m}^2$** (muelles en diente de sierra a 45°/60° según
Tompkins Cap. 9 y guías UNO Logística / NTP INSST, que reducen el fondo de playa
un 35 %–45 % hasta 23–29 m; circuito perimetral pasante *drive-through* para
entrada/salida simultánea de camiones; y franja lineal de desenganche rápido
*drop strip* de 4×40 m donde los **dúo-tráileres de 32 m / 72 t** según
Instrucción DGT MOV 2023/28 desacoplan en 5–10 min el segundo semirremolque y el
*dolly*), la superficie exterior requerida queda en **`3.200–4.800 m²`** y la
**superficie neta total de parcela en `10.651,06–13.901,06 m²`** (situándose el
**rango óptimo compacto de parcela entre `11.000` y `21.500 m²`**, con una
ocupación del 60 %–67 %, evitando así el sobrecoste patrimonial, de urbanización
y de IBI de macroparcelas de $> 25.000\text{–}35.000\text{ m}^2$).

Frente a este rango óptimo compacto (`10.651–13.901 m²` mínimos; $\le 21.500\text{–}24.500\text{ m}^2$ sin sobredimensionar):
- **Entre los lotes individuales actuales**, **`ESP-GAL-03` (A Reigosa P-08, `21.470 m²` catastrales y `15.029 m²` de ocupación máxima)** es la única parcela individual que cumple directamente el programa completo manteniéndose por debajo del umbral de `25.000 m²`, mientras que `ESP-ARA-03` (PLAZA, `33.773 m²`) y `ESP-ARA-01` (PLATEA, `35.200,36 m²`) cumplen por capacidad pero exceden los `25.000 m²` salvo segregación del lote.
- **En los polígonos con lotes individuales pequeños (`ESP-CYL-01` Magaz `7.538 m²`, `ESP-CYL-02` Ircio `6.000 m²` y `ESP-GAL-01` PLISAN `8.744 m²`)**, el contraste de la normativa urbanística (Ley 5/1999 de Urbanismo de Castilla y León, RUCyL Decreto 22/2004 art. 288 y Pliegos de Enajenación de Suelo de ICECYL), de los precedentes industriales reales en los polígonos de ICECYL y de los GML catastrales oficiales (Manzana `95903` en Calle Quiñones de Magaz de Pisuerga) acredita que la **agrupación de parcelas colindantes** es una práctica industrial reglada y habitual que extingue el lindero interior (retranqueo interno `0,00 m`) para edificar una única nave continua:
  1. **Precedentes industriales verificados y GML en Magaz de Pisuerga (`ESP-CYL-01`, Alternativa A):** En el propio Polígono de Magaz de Pisuerga, empresas como **Semark AC Group (Lupa / Top Cash, `> 92.000 m²` agrupando más de 10 parcelas)** y **Agropal / Naturavena (`38.590 m²`)** —al igual que **SEUR (`44.660 m²` agrupando 10 parcelas del Bloque 14)** y **Transportes Van Overveld (`10.336 m²`)** en Ircio— se implantaron agrupando parcelas modulares colindantes de ICECYL. Los ficheros GML oficiales descargados del servicio WFS INSPIRE del Catastro ([`magaz-m212.gml`](../data/emplazamiento/geometria/magaz-m212.gml), [`magaz-9590311.gml`](../data/emplazamiento/geometria/magaz-9590311.gml) y [`magaz-9590310.gml`](../data/emplazamiento/geometria/magaz-9590310.gml), en EPSG:25830) demuestran con desviación `0,000 m` que `M2-12` (`7.538 m²`, CL Quiñones 2) comparte un lindero recto de **`106,61 m`** con su colindante vacante **`M2-11` (`4.848 m²`, ref. `9590311UM7499S`, CL Quiñones 4, `88.427,52 €`)**, y esta a su vez comparte un lindero recto de **`129,93 m`** con **`M2-10` (`5.198 m²`, ref. `9590310UM7499S`, CL Quiñones 6, `94.811,52 €`)**, sin viales ni servidumbres intermedias. Así, la agrupación **`M2-12 + M2-11` conforma un solar compacto de `12.386 m²` (`> 195 m` de fachada continua a CL Quiñones, `9.413,36 m²` edificables, `225.951,83 €` sin IVA a `18,24 €/m²`)**, y la agrupación **`M2-12 + M2-11 + M2-10` conforma `17.584 m²` (`> 235 m` de fachada, `13.363,84 m²` edificables, `320.763,35 €` sin IVA)**, permitiendo que la alternativa líder del AHP (`[75,80, 81,67]` puntos) aloje la planta completa y la operativa de camiones y dúo-tráileres muy por debajo de `25.000 m²`.
  2. En **Ircio (`ESP-CYL-02`)**, la agrupación de dos parcelas contiguas de `6.000 m²` en el Bloque 14 (`14.13 + 14.14`) suma **`12.000 m²` (`372.240 €` sin IVA)** y el lote `13.1` ofrece **`18.325 m²`**.
  3. En **PLISAN (`ESP-GAL-01`)**, el pliego del Área LE permite agrupar módulos correlativos entre **`11.000` y `17.183 m²`**.

El [balance inverso de producción](../results/emplazamiento/produccion-preliminar.json)
y las referencias de máquinas quedan como auxiliares disponibles. Sus ejemplos
de uno a tres recursos y el supuesto de inducción de 60 s no son requisitos
pendientes que deban completarse antes de comparar ubicaciones. Las huellas de
máquinas aisladas no representan la superficie de planta.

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
encaje. La diferencia de 7.188,94 m² entre base y almacén aloja tanto la cota
mínima (`2.640 m²`) como la cota técnica estándar (`4.290 m²`) de las funciones
adicionales `A` con una holgura de `2.898,94–4.548,94 m²`; incluye todavía las
reservas que exijan estructura, cerramientos y distribución de detalle.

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
| ESP-CYL-01 | Magaz, M2-12 (**y agrupación adoptada Opción A.2: `M2-10 + M2-11 + M2-12`**) | 7.538 m² lote base (**`17.584 m²` catastrales agrupados**) | `9590312UM7499S` (+ `9590311UM7499S` y `9590310UM7499S`) |
| ESP-CYL-02 | Ircio, 14.14 | 6.000 m² catastrales | 6832414WN0263S |
| ESP-ARA-01 | PLATEA, LI-1.7 | 35.200,36 m² del lote comercial | Unidad catastral mayor; perímetro del lote por contrastar |
| ESP-ARA-03 | PLAZA, ALI-30 | 33.773 m² catastrales | 6922921XM6162D |
| ESP-GAL-01 | PLISAN, LE-3.6 | 8.744 m² catastrales | 36050A07101428 |
| ESP-GAL-03 | A Reigosa, P-08 | 21.470 m² catastrales | 4747153NG3944N |

Son seis propuestas de trabajo, dos por región. El inventario actual está
compuesto por parcelas en compra. El usuario aclara que no es necesario que la
parcela tenga una nave existente y que el proyecto de construcción de la nave
queda fuera del alcance del trabajo. Por decisión operativa confirmada (**Opción
A.2**), en **`ESP-CYL-01` (Magaz de Pisuerga)** se adopta la agrupación de las
tres parcelas colindantes vacantes en venta de la Manzana M2 (`M2-10 + M2-11 +
M2-12`, Calle Quiñones 2, 4 y 6 = **`17.584 m²` catastrales / `17.585,71 m²`
comerciales ICECYL**, con **`13.365,14 m²` edificables**, **`14.067,20 m²` de
ocupación máxima**, altura máxima de `15,00 m` y retranqueo interior `0,00 m`
conforme a la Ley 5/1999 LUCyL y art. 288 del RUCyL Decreto 22/2004, verificada
en los GML oficiales y en el [plano catastral WMS de la agrupación](../data/emplazamiento/capturas/magaz-m2-agrupada-catastro.png)
y su [ortofoto PNOA oficial](../data/emplazamiento/capturas/magaz-m2-agrupada-pnoa.png)),
con lo que la alternativa líder del balance multicriterio (`[75,80, 81,67]`
puntos, cuya cota inferior `75,80` supera todas las cotas superiores del resto
de parcelas) cumple con una holgura de `+4.264,08 m²` de techo edificable y
`+3.682,94 m²` de parcela neta total (incluyendo campa compacta de camiones y
dúo-tráileres de 32 m) sin superar los `25.000 m²`.

Las naves existentes en compra o alquiler siguen siendo opciones posibles,
sin exigir su presencia en el inventario ni excluirlas por la composición
actual de este. Cada propuesta se evaluará con la misma base de necesidades.
La comparación sigue los [criterios y prioridades del usuario](../data/emplazamiento/mis_valoraciones.md),
incluido el precio del suelo. Quedan fuera el proyecto de nave y el estudio
de costes de construcción, edificación o adecuación y de plazos de obra.
El predimensionado comprueba únicamente la aptitud física para alojar la
planta; no incorpora nuevos criterios de valoración.

### Precio del suelo: tarifas y proxies oficiales adoptados

Los [datos de oferta](../data/emplazamiento/precios-suelo.json), consultados
el 16–18 de octubre de 2026, conservan fuente, vigencia, tratamiento fiscal y
nota puntual adoptada en el caso base:

| Parcela | Importe base publicado | Precio unitario (€/m²) | Nota | Condición y fuente |
|---|---:|---:|---:|---|
| Magaz (`ESP-CYL-01`: lote base `M2-12` / **agrupación A.2 `M2-10+11+12`**) | 137.524,31 € (**`320.763,35 €` agrupada**) | 18,24 €/m² publicado | 100 | Tarifa ICECYL 2026–2027 (`17.585,71 m²` agrupados en CL Quiñones 2–6); IVA excluido |
| Ircio 14.14 (`ESP-CYL-02`) | 186.120,00 € | 31,02 €/m² publicado | 75 | Tarifa ICECYL 2026–2027; IVA excluido |
| PLATEA LI-1.7 (`ESP-ARA-01`) | Proxy polígono | 39,00 €/m² medio IAF | 75 | Censo oficial de Suelo Industrial IAF (`id=145`), adoptado como proxy preliminar |
| PLAZA ALI-30 (`ESP-ARA-03`) | Proxy polígono | 95,00 €/m² medio IAF | 50 | Censo oficial de Suelo Industrial IAF (`id=327`), adoptado como proxy preliminar |
| PLISAN LE-3.6 (`ESP-GAL-01`) | 695.982,58 € | 79,60 €/m² calculado | 50 | Anuncio oficial Xestur del 31-03-2026 sobre 8.743,50 m² comerciales; IVA excluido |
| A Reigosa P-08 (`ESP-GAL-03`) | 2.045.276,88 € | 95,00 €/m² publicado | 50 | Oferta oficial Xestur (`id=308`) sin bonificación, equiparada como base imponible antes de IVA |

El precio unitario interpreta la superficie comercial de cada oferta; no
se recalcula sobre Catastro ni cambia el área utilizada para el encaje.
En Aragón (`ESP-ARA-01` y `ESP-ARA-03`) se adopta por decisión operativa del
usuario el precio medio del polígono publicado en el Censo Oficial de Suelo
Industrial del Instituto Aragonés de Fomento (IAF), conforme a la práctica
estándar de cribado preliminar de emplazamientos (SEPES / PIREP), y en A Reigosa
(`ESP-GAL-03`) se evalúa la tarifa oficial de Xestur sin bonificación como base
imponible antes de IVA en igualdad de condiciones con las demás sociedades
públicas autonómicas. Con ello, las seis alternativas cuentan con puntuación
puntual en este criterio (`100` en Magaz, `75` en Ircio y PLATEA, `50` en PLAZA,
PLISAN y A Reigosa).

El calendario nominal se aplica a los seis IDs vigentes: PLISAN queda en
Salvaterra de Miño y A Reigosa en Ponte Caldelas. Sus días locales de 2025
proceden del DOG; el resto de reglas productivas permanece acordado en las
[entradas de calendario](../data/emplazamiento/calendario-2025.json).

## Cálculo reproducible

Las [entradas de disposición](../data/emplazamiento/almacenamiento-preliminar.json)
y de [envolvente de planta](../data/emplazamiento/envolvente-planta-preliminar.json)
declaran fuentes e hipótesis. Los
[resultados de almacenamiento](../results/emplazamiento/almacenamiento-preliminar.json)
y de [envolvente de planta](../results/emplazamiento/envolvente-planta-preliminar.json)
conservan dimensiones, capacidad, cribado frente a techos de parcela y huellas
de las entradas:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_almacenamiento_preliminar.py data/emplazamiento/almacenamiento-preliminar.json --salida results/emplazamiento/almacenamiento-preliminar.json
.\scripts\uv.ps1 run --locked python scripts/calcular_envolvente_planta_preliminar.py data/emplazamiento/envolvente-planta-preliminar.json --salida results/emplazamiento/envolvente-planta-preliminar.json
.\scripts\uv.ps1 run --locked python scripts/calcular_encaje_preliminar.py
.\scripts\uv.ps1 run --locked python scripts/calcular_cota_rectangular.py
.\scripts\uv.ps1 run --locked python scripts/calcular_indicadores_emplazamiento.py
.\scripts\uv.ps1 run --locked python scripts/evaluar_comparacion_emplazamientos.py
```
