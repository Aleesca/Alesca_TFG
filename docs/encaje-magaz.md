# Encaje geométrico preliminar en Magaz de Pisuerga

El [plano vectorial](../results/emplazamiento/encaje-magaz.svg) y su
[PDF A3](../results/emplazamiento/encaje-magaz.pdf) representan la nave
escalonada de la elección registrada en
[intenciones-cierre-emplazamiento.md](intenciones-cierre-emplazamiento.md),
con almacén rectangular, sobre la agrupación M2-10, M2-11 y M2-12. Cabe
bajo las hipótesis de retranqueos del estudio. No es una licencia ni valida
el conjunto de hasta 32 m.
La nave íntegramente rectangular de las [intenciones](intenciones-encaje-magaz.md)
no cabe con la envolvente contrastada: su cota superior en cualquier giro
es 6.799,95 m², inferior a los 7.451,06 m² mínimos requeridos.

## Base y condiciones de la comprobación

La unión de los tres GML originales, en ETRS89 / UTM 30N, es continua y no
presenta solapes. Los linderos compartidos miden 129,93 m entre M2-10 y
M2-11, y 106,61 m entre M2-11 y M2-12. Las superficies declaradas suman
17.584 m²; el polígono calculado mide 17.584,78 m². La diferencia de 0,78 m²
se conserva explícita y no se usa para incrementar los límites de ficha.

La [captura catastral](../data/emplazamiento/capturas/magaz-m2-agrupada-catastro.png)
identifica **dos frentes públicos**: Quiñones al sur y La Montaña al norte,
unidos por el testero curvo oriental. El tramo de Quiñones mide 193,75 m;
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
La categoría de industria grande, la ausencia de retranqueos interiores y la
holgura de 0,69 m del frente norte son hipótesis adoptadas para el estudio.
La ratificación registral, la consulta urbanística y el levantamiento quedan
fuera de la elección. La [modificación municipal del Plan Parcial](https://www.magazdepisuerga.es/files/downloads/2014/11/Modificaci%C3%B3n-Puntual-Plan-Parcial.pdf)
localizada trata parcelas de infraestructuras y no altera esa decisión.

La ficha publica edificabilidad 0,76 m²/m², ocupación 80 %, altura máxima
15 m y hasta dos plantas. Aplicados a la superficie **catastral**, resultan
13.363,84 m² de techo y 14.067,20 m² de ocupación. Los 13.365,14 m² de las
intenciones procedían de aplicar el coeficiente a la superficie comercial.
No se atribuye a la altura publicada la referencia «a cumbrera», ausente
en la ficha. El estudio solo coloca superficie en una planta.

## Rectángulo único y variante representada

Se construye un trapecio exterior que contiene íntegramente la envolvente
retranqueada. Su máximo rectangular, muestreando orientaciones cada 0,25°,
es 6.695,09 m². Para cubrir también las orientaciones intermedias se añade
104,85 m² más 0,01 m² de margen numérico: la cota en giro libre es
**6.799,95 m²**, todavía 651,11 m² inferior al mínimo de nave.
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
3.038,94 m² adicionales cubiertos, dentro del intervalo A de 2.640–4.290 m².
Ese intervalo A es la superficie cubierta adicional al almacén. En el plano
se rotula «Producción y servicios: distribución pendiente». La memoria deja
el veredicto en el emplazamiento y el plano en la distribución en planta,
según [intenciones-encaje-y-distribucion.md](intenciones-encaje-y-distribucion.md).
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

## Circulación y límites operativos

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
Los radios, muelles, playa y desacople dimensionan el vehículo de estudio.
El barrido con tractor, remolques y dolly, el acceso desde la calzada, el
itinerario autorizado, el atraque, el desacople y la operación simultánea
quedan fuera de la elección.

Se dibujan 32 plazas ordinarias de 2,5 × 5 m en dos filas con pasillo de
6 m, con acceso rodado independiente desde La Montaña. Este acceso y el
aparcamiento no se solapan con la reserva de camiones. Para alcanzar la
nave se atraviesa el anillo. El cruce peatonal, la dotación legal de plazas
y su accesibilidad quedan fuera de la elección. El
[RD 486/1997, anexo I.A.5](https://www.boe.es/buscar/act.php?id=BOE-A-1997-8669)
exige dimensionar las vías para su uso y mantener separación suficiente
entre peatones y vehículos; no determina esas dimensiones ni el número de
plazas.

## Reproducción y archivos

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
No sustituyen una licencia ni las comprobaciones que quedan fuera de la
elección. La variante escalonada es la configuración adoptada del estudio.
