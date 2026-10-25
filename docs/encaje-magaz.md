# Encaje geométrico preliminar en Magaz de Pisuerga

## Configuraciones exploratorias y elección reabierta

No hay emplazamiento definitivo. El estado de la decisión está en
[seleccion.json](../data/emplazamiento/seleccion.json). El caso principal de
Magaz reúne M2-08 a M2-12; el contraste auxiliar utiliza M2-09 a M2-12, bajo el mismo programa.
Los componentes, superficies y ofertas se distinguen en
[configuraciones-magaz.json](../data/emplazamiento/configuraciones-magaz.json).
No se presupone compra ni agrupación legal. Las otras tres finalistas siguen
siendo parcelas individuales.

La configuración de cuatro parcelas suma 23.565 m² catastrales y 23.566,59 m²
comerciales, por 415.238,09 EUR sin IVA. La de cinco suma 27.662 m² catastrales
y 27.663,39 m² comerciales, por 486.227,44 EUR. M2-09 aporta 5.981 m²
catastrales, 5.981,15 m² comerciales y 103.641,37 EUR; M2-08, 4.097 m²
catastrales, 4.096,80 m² comerciales y 70.989,35 EUR. Se mantienen los importes
directos de la tarifa; no se reconstruyen multiplicando la tarifa redondeada
de 17,33 EUR/m² por cada cabida. La continuidad cartográfica debe distinguirse
del régimen urbanístico del ámbito conjunto.

La comparación utiliza primero el extremo holgado del programa inicial,
9.679,12 m², con distribución interior y naves revisadas de 10.831,46 o 11.920 m².
El intervalo de 7.451,06–9.679,12 m² y el almacén de 4.811,06 m² permanecen
condicionados por sus hipótesis. Los 2.228,06 m² entre extremos son incertidumbre
inicial, no crecimiento. Solo tras cubrir ese programa se contrastan piezas
adicionales y ensayos comunes de 1.000, 2.000 y 4.000 m², sin imponer un mínimo,
un porcentaje o una norma. Su contención no acredita capacidad industrial.

Los ejemplos corporativos muestran reservas específicas, sin fijar un rango
adecuado para este caso. [Ford, el 24 de marzo de 2023](https://www.fromtheroad.ford.com/us/en/articles/2023/ford-to-build-next-electric-truck--project-t3--at-blueoval-city),
publica 380 acres para expansión sobre un campus de 3.600 acres en BlueOval
City, equivalentes al 10,56 % del suelo. El
[plano de NACL de 2021](https://environmentclearance.nic.in/writereaddata/Online/TOR/12_Oct_2021_17521662783059762Annexure.pdf)
señala un 28,01 % del suelo como `Future Expansion`. Son ejemplos de programas
distintos, no límites normativos ni una obligación para el TFG. En esta
comparación se informa el crecimiento geométrico ilustrado como porcentaje
de la parcela y de la nave inicial, indicando ambos denominadores. No se
impone un mínimo universal ni se añade un criterio de puntuación.

Las entradas actuales son
[encajes-finalistas.json](../data/emplazamiento/encajes-finalistas.json),
reproducidas mediante `scripts/calcular_encajes_finalistas.py`. El
[resultado común](../results/emplazamiento/encajes-finalistas.json), la
[colección de cuatro láminas](../results/emplazamiento/encajes-finalistas.pdf) y el
[detalle de Magaz en dos hojas](../results/emplazamiento/encaje-magaz-ampliacion.pdf)
permiten consultar las superficies geométricas calculadas, sin deducirlas de
la superficie nominal. Se distinguen crecimiento conservando la implantación
y crecimiento que exige reorganizarla. Barridos, itinerarios, suministros y
recorridos de emergencia siguen pendientes; las notas del entorno territorial
no acreditan condiciones específicas de las parcelas añadidas.

La configuración principal de cinco parcelas utiliza una nave de 149 × 80 m
(11.920 m²), con las ocho reservas funcionales acotadas y corredores conectados.
Su programa neto asciende a 9.692,98 m² por la circulación particular, frente
a 9.679,12 m² en la plantilla común. Consume la anterior reserva occidental:
la ampliación remanente ilustrada suma 1.400 m². La variante auxiliar de cuatro
lotes utiliza una nave en L de 10.395 m² y 400 m² de ampliación; su distribución
funcional permanece pendiente. No hereda la comprobación interior del caso
principal.

Se conserva una banda de estudio de 10 m en todo el perímetro para edificios,
sin atribuir a cada arista carácter de vial o lindero privado. Los accesos de
mercancías y personal se proponen separados en el frente local y ≈ 0, con
paso lateral para personal. El patio oriental conserva 65 m de fondo libre;
su unión con el acceso ocupa 3.871,48 m². La ampliación mantiene las reservas
dibujadas, sin validar barridos, atraque, espera/desacople ni emergencias.
Los originales A4 tienen escala 1:1500 al 100 % y barra métrica; las versiones
para memoria ajustan el campo y se interpretan por su barra. Los bloques
interiores representan reservas, no equipos ni capacidad industrial.

## Base auxiliar de tres parcelas: huella y retranqueos


El [plano vectorial](../results/emplazamiento/encaje-magaz.svg) y su
[PDF A3](../results/emplazamiento/encaje-magaz.pdf) representan la nave
escalonada de estudio, con almacén rectangular, sobre la
agrupación M2-10, M2-11 y M2-12. Representan una variante auxiliar con anillo,
utilizada para comprobar la huella y los retranqueos; esa geometría no representa
las configuraciones actuales de cuatro o cinco parcelas. Este cálculo aislado no elige ubicación.
La memoria recoge el estado en el
[balance del apartado](../TFG_Memoria/sections/emplazamiento/balance_decision.tex).
Cabe bajo las hipótesis de retranqueos del estudio. No es una licencia ni
valida el conjunto de hasta 32 m. La nave íntegramente rectangular no cabe
con la envolvente contrastada: su cota superior en cualquier giro es
6.799,95 m², inferior al escenario compacto de 7.451,06 m².

## Base y condiciones de la comprobación

La unión de los tres GML originales, en ETRS89 / UTM 30N, es continua y no
presenta solapes. Los linderos compartidos miden 129,93 m entre M2-10 y
M2-11, y 106,61 m entre M2-11 y M2-12. Las superficies declaradas suman
17.584 m²; el polígono calculado mide 17.584,78 m². La diferencia de 0,78 m²
se conserva explícita y no se usa para incrementar los límites de ficha.

La [captura catastral](../data/emplazamiento/capturas/magaz-m2-agrupada-catastro.png)
sirvió para interpretar **dos frentes de estudio**: Quiñones al sur y La
Montaña al norte, unidos por el testero curvo oriental. Esa lectura no acredita
el carácter público de todo el borde ni un acceso desde el norte; no se hereda
por las nuevas configuraciones. El tramo asignado a Quiñones mide 193,75 m;
La Montaña y el testero curvo suman 261,88 m en la clasificación geométrica
empleada. El lindero occidental, de 129,98 m, da a la parcela M2-09.
Los más de 235 m citados inicialmente no corresponden a Quiñones.
Las bandas de vial dibujadas son contexto: no acreditan anchura de calzada,
aceras ni embocaduras existentes.

La [ficha oficial ICECYL de Magaz](https://empresas.jcyl.es/web/jcyl/binarios/668/240/Magaz-ficha,0.pdf?blobheader=application%2Fpdf%3Bcharset%3DUTF-8&blobnocache=true),
apartado 03 de su página única, establece 10 m a frente y fachada a viales
tanto para industria mediana como grande; al fondo y laterales, 3 m en
mediana y 5 m en grande. Para grande publica parcela mínima de 4.000 m²
fuera de M5 y señala las manzanas 2 y 8 para superficies extensivas. El
estudio usa **10 m a ambos frentes y al testero viario, y 5 m al vecino**,
como hipótesis de industria grande. Se conserva una
[copia de la ficha](../data/emplazamiento/fuentes/magaz-ficha-icecyl.pdf).
La categoría de industria grande, la ausencia de retranqueos interiores,
la clasificación de frentes y la holgura de 0,69 m del borde norte son hipótesis
adoptadas para esta base auxiliar.
La consulta urbanística del ámbito agrupado queda pendiente para su admisión.
No se exige un levantamiento definitivo ni una licencia en esta fase. La [modificación municipal del Plan Parcial](https://www.magazdepisuerga.es/files/downloads/2014/11/Modificaci%C3%B3n-Puntual-Plan-Parcial.pdf)
localizada trata parcelas de infraestructuras y no altera esa decisión.

La ficha publica edificabilidad 0,76 m²/m², ocupación 80 %, altura máxima
15 m y hasta dos plantas. Aplicados a la superficie **catastral**, resultan
13.363,84 m² de techo y 14.067,20 m² de ocupación. No se atribuye a la altura publicada la referencia «a cumbrera», ausente
en la ficha. El estudio solo coloca superficie en una planta.

## Rectángulo único y variante auxiliar con anillo

Se construye un trapecio exterior que contiene íntegramente la envolvente
retranqueada. Su máximo rectangular, muestreando orientaciones cada 0,25°,
es 6.695,09 m². Para cubrir también las orientaciones intermedias se añade
104,85 m² más 0,01 m² de margen numérico: la cota en giro libre es
**6.799,95 m²**, todavía 651,11 m² inferior al escenario compacto de nave.
Este descarte depende de los frentes y retranqueos indicados; no es un
descarte del emplazamiento ni de una nave adaptada.

El cálculo fijo en cada orientación usa las cuatro restricciones de soporte
del trapecio sobre centro y semilados del rectángulo. Proyecta los vértices
del politopo factible y maximiza el producto de semilados en su frontera.
La cobertura angular usa `D² sin(δ) cos(δ)`, con D = 219,23 m y δ = 0,125°:
un rectángulo de orientación intermedia contiene otro de la orientación
muestreada cuya pérdida de área no supera ese suplemento. No se limita el
descarte a un barrido discreto sin cota entre ángulos.

La propuesta escalonada reserva el almacén completo de 58,6 × 82,1 m y
3.038,94 m² adicionales cubiertos, dentro del intervalo A de 2.640–4.868,06 m².
Ese intervalo A es la superficie cubierta adicional al almacén. En el plano
se rotula «Producción y servicios: distribución pendiente». Esta reserva pertenece únicamente a la base auxiliar de tres parcelas; no cubre el escenario holgado inicial vigente ni determina una ampliación futura disponible.
Los bloques A se mantienen sin distribuir: líneas de culata y cigüeñal,
recepción/expedición, retornables/WIP, CMM a 20 °C, herramientas/mantenimiento,
fluidos/virutas/residuos y servicios/oficinas. La mera reserva de área no
verifica sus superficies útiles, relaciones ni accesibilidad interna.

| Zona | Superficie |
|---|---:|
| Nave escalonada | 7.850,00 m² |
| Almacén, incluido en la nave | 4.811,06 m² |
| Producción y servicios, incluidas en la nave | 3.038,94 m² |
| Reserva exterior de camiones, sin duplicados | 4.175,11 m² |
| Aparcamiento y acceso rodado de personal | 687,84 m² |
| Libre sin asignar | 4.871,83 m² |

Nave, reserva de camiones, personal y libre suman los 17.584,78 m² del
polígono cartográfico. Almacén y A no se vuelven a sumar. Las zonas
logísticas compartidas se unen antes de medir. El libre se reparte en dos
piezas, una de ellas interior al anillo: no es una reserva rectangular
continua ni demuestra que puedan añadirse 80 plazas.

| Frente o lindero | Separación mínima de la nave | Hipótesis | Holgura |
|---|---:|---:|---:|
| Quiñones | 12,00 m | 10,00 m | 2,00 m |
| La Montaña y testero viario | 10,69 m | 10,00 m | 0,69 m |
| Vecino occidental | 15,00 m | 5,00 m | 10,00 m |

La holgura de 0,69 m del frente norte se acepta bajo la hipótesis de
industria grande. No hay retranqueos en las divisorias interiores: es la
configuración de estudio de la agrupación A.2, no un derecho registral.

## Circulación de la variante auxiliar y límites operativos

El anillo de estudio tiene calzada de 4,5 m y esquinas exteriores redondeadas
a 14,5 m alrededor de la envolvente convexa de la nave. No corta su huella
y permanece dentro de la parcela. Conecta con una reserva oriental que
contiene un disco completo de radio 14,5 m, la playa de 23 m frente a dos
posiciones de semirremolque a 45°, y un acceso rodado de 8 m a Quiñones.
La franja de desacople mide 4 × 40 m y la reserva de espera/báscula,
28 × 4 m. Ambas quedan fuera de la calzada del anillo. Las siluetas a 45°
representan cuerpos de semirremolque de 13,6 × 2,55 m; no incluyen tractor,
articulaciones, estructura de muelle, refugios ni barrido de atraque.

La [DGT](https://www.dgt.es/nuestros-servicios/autorizaciones-obras-y-usos-excepcionales-de-la-via/autorizaciones-especiales-de-circulacion/autorizaciones-para-conjuntos-euromodulares-megacamiones/)
contempla conjuntos euromodulares de hasta 32 m y 72 t bajo sus condiciones
e itinerarios. Esa posibilidad no acredita el acceso a esta parcela. La
corona de 12,50/5,30 m del [Reglamento General de Vehículos, anexo IX](https://www.boe.es/buscar/act.php?id=BOE-A-1999-1826)
es una prueba reglamentaria, no el dimensionado suficiente de este patio.
Los radios, muelles, playa y desacople de este anillo auxiliar son hipótesis geométricas de aquel estudio. En la comparación activa, los muelles quedan en dos frentes del bloque de almacén, entrada y salida, y la fachada de producción no tiene muelles.
El contraste activo de la comparación ya mide el retroceso a los dos frentes
del almacén y lo deja como fallo, sin operación autorizada ni barrido
certificado. El anillo auxiliar de tres parcelas no es esa maniobra. En la
comparación siguen abiertos la espera, el desacople, la emergencia y el enlace
con la calle. El solape nulo de dos huellas atracadas no valida la
simultaneidad.

Se dibujan 32 plazas ordinarias de 2,5 × 5 m en dos filas con pasillo de
6 m, con acceso rodado independiente supuesto desde el borde denominado
La Montaña en esta base. No se acredita una conexión a vial público en esa
posición. Este acceso y el
aparcamiento no se solapan con la reserva de camiones. Para alcanzar la
nave se atraviesa el anillo. El cruce peatonal, la dotación legal de plazas
y su accesibilidad quedan pendientes de contraste preliminar. El
[RD 486/1997, anexo I.A.5](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669)
exige dimensionar las vías para su uso y mantener separación suficiente
entre peatones y vehículos; no determina esas dimensiones ni el número de
plazas.

## Reproducción y archivos de la base auxiliar

Desde la raíz, en PowerShell:

```powershell
& scripts/uv.ps1 run --locked --group geometria python scripts/calcular_encaje_magaz.py
& scripts/uv.ps1 run --locked --group geometria pytest tests/test_encaje_magaz.py -q
```

La entrada es [`encaje-magaz.json`](../data/emplazamiento/encaje-magaz.json);
el [registro de fuentes](../data/emplazamiento/fuentes-encaje-magaz.json)
separa lo contrastado de lo pendiente. El
[resultado JSON](../results/emplazamiento/encaje-magaz.json) conserva polígonos
completos con sus huecos, coordenadas locales y UTM, distancias sin redondear,
cota rectangular, balance y huellas de entradas, código y entorno bloqueado.
El [PNG](../results/emplazamiento/encaje-magaz.png) permite previsualizar.
El PDF es A3 a 1:1000 al imprimir al 100 %; las cotas y la escala gráfica
siguen siendo la referencia si se reduce para incluirlo en LaTeX.

Las pruebas comprueban contención, balance sin duplicados, distancias por
cálculo independiente, transformación UTM, cota de un triángulo conocido,
conservación al giro e invasiones de nave, calzada o retranqueos.
No sustituyen una licencia ni las comprobaciones que quedan pendientes de
contraste preliminar. La variante escalonada se conserva como base auxiliar de tres parcelas; no representa la configuración actual ni resuelve su admisibilidad.
