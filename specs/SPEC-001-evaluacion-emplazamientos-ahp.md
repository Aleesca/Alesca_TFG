# Evaluación de emplazamientos

## Contrato vigente

El caso compara suelo para mecanizar y controlar 300.000 culatas y 300.000
cigüeñales al año, con auxiliares y almacenamiento íntegramente interior.
El programa y los límites están en
[definicion-emplazamiento](../docs/definicion-emplazamiento.md).
El proyecto constructivo y los costes y plazos de obra quedan fuera.

La revisión aplica las mismas necesidades a las cuatro finalistas, sin una
preferencia previa por Magaz y sin horquilla óptima de superficie. Magaz
es la única agrupación desarrollada; PLATEA LI-1.7, PLAZA ALI-30 y A Reigosa
P-08 son parcelas individuales. No se amplía la investigación de agrupaciones
en otros emplazamientos para completar los casos. En Magaz se comparan M2-08
a M2-12 como configuración de memoria y M2-09 a M2-12 como contraste auxiliar, ambas con
el mismo programa. `configuraciones-magaz.json` distingue sus componentes y
la base auxiliar de tres parcelas. Magaz requiere contrastar continuidad, oferta y
régimen conjunto, sin heredar aptitud de los lotes por separado.
Una extensión mayor no es automáticamente ineficiente. Una ampliación necesita
un contorno y un aprovechamiento preliminar comprobables.

El inventario `data/emplazamiento/identificacion-inmuebles.json` conserva siete
candidaturas como análisis interno. `preseleccion.json` recoge
la regla documental y delimita las cuatro finalistas de la memoria y de
`comparacion-criterios.json`. La preselección prioriza parcelas individuales y
contornos trazables mediante GML o plano oficial acotado, con Magaz como único
caso puntual de agrupación. No clasifica prestaciones ni acredita admisibilidad.
La memoria desarrolla las cuatro finalistas sin narrar la exploración interna
de las siete. Los auxiliares no extrapolan rutas, series ni cadencias entre
lotes.

## Cuatro encajes antes de la valoración

Cada finalista tendrá un encaje conceptual con el mismo programa y contenido
comparable: ocupación y distribución general, accesos y maniobras de tráiler
convencional, EMS y dúo-tráiler, y posible ampliación identificada. Se harán
visibles las hipótesis, los límites y las condiciones pendientes. No se exige
una distribución definitiva ni un proyecto constructivo. El encaje aporta
evidencia para la admisibilidad, sin añadir un criterio ni alterar los quince
pesos.

La implantación inicial debe cubrir el extremo holgado del rango conceptual
de 7.451,06–9.101,06 m². Los 1.650 m² de diferencia son incertidumbre del
programa inicial, no ampliación futura. Las naves dibujadas de 9.200 o
9.350 m² responden a la geometría elegida; no fijan capacidad industrial.
El almacén de 4.811,06 m² también permanece condicionado por las hipótesis
de bastidores, niveles y operación: no es un límite real invariable.

El crecimiento se comprueba después y por separado, manteniendo la nave
inicial holgada, mercancías, personal y auxiliares. Se ensayan superficies
adicionales absolutas de 1.000, 2.000 y 4.000 m² en todos los casos, sin
convertirlas en un requisito obligatorio, porcentaje universal o norma.
Se registran los contornos de las piezas ilustradas, su conexión a nave, los
límites urbanísticos supuestos y si exigen reorganizar exteriores. Los ensayos
comparan su superficie conjunta con cada umbral, sin comprobar una distribución
funcional específica de ese incremento. Una pieza comprobada
no equivale al máximo posible ni acredita aumento de producción. No se cuenta
como crecimiento la incertidumbre inicial ni toda la superficie libre.

La ficha oficial `data/emplazamiento/fuentes/platea-li17.pdf` permite desarrollar
LI-1.7 sobre su contorno acotado: 35.200,36 m², ocupación del 70 %, techo de
35.200,36 m² y retranqueos de 7,5 m. No se utiliza la unidad catastral mayor
como perímetro de ese lote; oferta actual y precio permanecen pendientes.
La candidatura es conceptual y queda condicionada a acreditar el objeto de
transmisión y su autonomía o procedimiento de adquisición individual.
La reconstrucción cartográfica de elaboración propia se obtiene con
`contrastar_identidad_platea.py`: ajusta tres lados de la ficha al GML mayor
sin cambiar de escala y distingue el límite interior tomado solo de la ficha.
No se presenta como visor oficial ni como acreditación de segregación o venta.
El antecedente de división urbanística, el archivo del instrumento de gestión
y el inventario APL se conservan en `data/emplazamiento/identidad-platea.json`.
Los costes de eventual división/regularización y su reparto quedan desconocidos;
no se imputan como cero ni se estiman usando la media de precio del parque.

## Comprobaciones y alcance de la decisión

A-01 a A-07 cubren uso/ambiente, encaje, electricidad, agua, corrientes
residuales, acceso/manobras y afecciones/seguridad de implantación. Cada
comprobación registra `cumple`, `incumple` o `inconcluso` y evidencia.
El nivel es preliminar: no exige licencia, contrato de acometida, CAM completo
ni distribución constructiva definitiva. Sí exige contrastar las necesidades
del caso con lo publicado y un encaje conceptual equivalente entre candidatos.
Estas siete comprobaciones no son un requisito para comenzar a dibujar.
Se desarrollan primero los cuatro conceptos y se incorpora su evidencia al
cribado. La selección del TFG utiliza el modo explícito
`seleccion_academica_con_condiciones`: permite comparar las notas documentadas
con requisitos inconclusos, conservando ese estado y sus condiciones. La
elección académica no acredita que una implantación real esté autorizada.

`scripts/evaluar_comparacion_emplazamientos.py` exige las siete comprobaciones,
rechaza estados inválidos y cumplimientos sin evidencia, y rechaza la entrada
de candidaturas con incumplimientos: se retiran junto con sus datos exclusivos.
En el modo estricto, alguna condición inconclusa impide calcular puntuación
global. En el modo académico autorizado, calcula intervalos con los quince
pesos y conserva los requisitos pendientes, sin sustituirlos por `cumple`.
La falta de información no es una incompatibilidad. El evaluador no escoge
una identidad por mayor cota inferior ni por puntuación imputada. La elección
permanece reabierta; una decisión posterior se registrará como juicio académico
explícito y se contrastará con los resultados.

El predimensionado separa el almacén calculado por unidades de carga y las
reservas conceptuales por función. Las superficies de máquinas de referencia
no fijan dotaciones. Los intervalos A de 2.640–4.290 m² y exteriores de
3.200–4.800 m² son hipótesis, sin mínimo industrial acreditado; no se atribuyen
a una norma ni se usan para afirmar aptitud. Se consideran tráiler convencional,
EMS y dúo-tráiler como escenarios conceptuales autorizados por el autor el
21-10-2026. La suma de áreas no prueba encaje, ni un círculo de giro demuestra
barrido. Retranqueos, viales compartidos, aparcamiento y auxiliares no se
cuentan dos veces.

## Quince criterios y economía

Los nombres y prioridades de `mis_valoraciones.md` se conservan en
`criterios-usuario.json`: cada peso es la prioridad dividida por diez.
Las rúbricas fijas de 0–100 son convenciones académicas, no preferencias nuevas.
En las candidaturas comparadas, una nota ausente conserva [0,100]; no se imputa cero
ni media, ni se renormaliza sobre notas conocidas. El evaluador rechaza
criterios duplicados o ajenos, pesos distintos e intervalos inválidos.

El indicador Precio Suelo conserva su rúbrica unitaria y peso. El contraste de
adquisición añade el desembolso de la candidatura completa sobre una base común
sin IVA, obra ni bonificaciones condicionadas. Para agrupaciones suma ofertas
y deriva el unitario medio con la cabida comercial. No multiplica medias de
polígono para inventar ofertas individuales. La utilidad de reservas se expone
aparte; no se añade un decimosexto criterio ni se redistribuyen prioridades.

El precio de Magaz se recalcula para cada configuración sumando los importes
directos publicados y dividiendo por su cabida comercial conjunta. La tarifa
unitaria redondeada de 17,33 EUR/m² no sustituye esos importes. Para M2-09 a
M2-12 son 415.238,09 EUR sobre 23.566,59 m² comerciales; para M2-08 a M2-12,
486.227,44 EUR sobre 27.663,39 m². Las cabidas catastrales de 23.565 y
27.662 m² se utilizan para el contraste físico, sin alterar la oferta.
Las quince notas de contexto territorial mantienen sus pesos y límites;
cambiar la configuración no transfiere acometidas, capacidad o admisibilidad
de los lotes anteriores a los añadidos. Se revisa la atribución de rutas,
umbrales y parámetros específicos y se recalcula la nota del precio.

Logística mantiene los arcos Ourense, Aretxabaleta y Valladolid, con Steyr como
sensibilidad; las distancias no validan acceso de pesados ni contratos.
Demanda local significa posibles compradores de motores; distribuidores,
suministros de continuidad; competencia, cooperación potencial. No se suponen
compras, acuerdos ni capacidad disponible. Servicios publicados, salarios de
referencia y ayudas territoriales no acreditan capacidades o concesiones.
Las definiciones completas están en los criterios de la memoria.

## Resultados y comprobación

`evaluar_comparacion_emplazamientos.py` genera `balance-criterios.json`.
`seleccion.json` registra el estado `en_revision`, sin identidad elegida.
La elección definitiva se ha retirado. Ante una futura decisión explícita,
el evaluador exige que la identidad elegida
tenga notas y encaje comparados, comprobaciones geométricas satisfactorias
y, cuando la decisión lo requiere, una ampliación identificada. No exige ni
fabrica dominancia matemática. El resultado conserva la aptitud inconclusa;
la sensibilidad conserva la ausencia de elección o propaga una decisión
declarada, sin elegir otra por algoritmo.
`calcular_sensibilidad_pesos_directos.py` utiliza las candidaturas del balance
bajo su mismo alcance, incluido el modo académico condicionado; modifica un
peso ±10 % y ±20 % y reescala los restantes. No propone
una ubicación por mayor cota inferior. Sin dos candidaturas comparables devuelve
`no_calculable`. Los intervalos son posibilidades analíticas, no estadísticos.
La logística BASE usa su nota de referencia puntual; la sensibilidad al
destino y al reparto de arcos se calcula aparte. La elección para el TFG se
fundamenta en las notas, los encajes y sus límites, sin exigir dominancia
matemática donde los intervalos se solapan.

`calcular_envolvente_planta_preliminar.py` valida reservas individuales y sus
sumas, mantiene techos desconocidos como nulos y distingue contraste escalar
de admisibilidad. Sin preferencia por ninguna parcela, aplica las mismas
reservas compactas/holgadas al inventario interno, sin convertir ese contraste
en una matriz de siete finalistas. La sensibilidad de
entregas suspendidas no reemplaza el escenario de entregas continuadas.
El encaje de Magaz se rige por [SPEC-002](SPEC-002-encaje-magaz.md).

`encajes-finalistas.json` y `calcular_encajes_finalistas.py` materializan un
esquema por finalista con el programa holgado inicial y crecimiento separado,
además del contraste auxiliar de cuatro parcelas de Magaz. Comprueban contención de la nave y las
piezas de crecimiento en la envolvente supuesta, separación entre nave,
mercancías y personal, unión de superficies compartidas y límites de ocupación
y techo. La ampliación ilustrada debe compartir borde con la nave y mantener
libres patios y accesos; si no se asigna, no se declara imposible en otras
distribuciones. Los resultados son geometrías de estudio, sin barridos ni
admisibilidad integral acreditados. PLAZA usa 10 m de retranqueo como hipótesis
expresa; PLATEA utiliza su plano acotado, sin georreferenciarlo como Catastro.

Los dibujos se publican en hojas independientes A4 apaisadas, sin ejes ni
cuadrícula, a escala común 1:1500 en el PDF original al 100 % y con barra métrica
para su reproducción en la memoria. Cada alternativa ocupa una página también
en las colecciones PDF. La memoria conserva una figura por hoja.
Los rótulos usan tipografía romana y nombran directamente cada zona, sin
leyenda. Se emplean «Reserva para producción y servicios de planta», «Reserva
para ampliación», «Patio de maniobras», «Aparcamiento de personal», «Acceso de
vehículos pesados» y «Acceso de personal». La reserva interior es conjunta,
sin subdivisiones ni superficies funcionales definitivas; el acceso de personal
no se equipara a un itinerario exclusivamente peatonal. Las bases bibliográficas
de la nomenclatura se citan en la memoria. Las exportaciones `*-memoria.pdf` aprovechan el espacio de
la página con un campo ajustado a cada parcela y rótulos mayores; su escala
se lee en la barra métrica, sin atribuirles la escala física de los originales.

El patio se reserva como rectángulo completo junto a la nave: no se recorta
contra la punta triangular para aparentar cabida. Se comprueba su contención,
su contacto con la fachada y su fondo perpendicular libre, que se acota.
La referencia de 32 m delante del muelle procede de la NTP 1076 del INSHT
(2016), para semirremolques; es buena práctica de estudio, sin validar conjuntos
de 25,25 o 32 m. La reserva circular debe caber en el patio, además de las
siluetas en mercancías. La posición de muelles y los barridos siguen pendientes.

Los exteriores y las piezas de crecimiento se contrastan con cada nueva
configuración, sin trasladar las superficies del esquema auxiliar de tres
parcelas. Las áreas adicionales se publican solo tras comprobar sus polígonos.
Los ensayos no presuponen compra ni autorización de agrupación y no representan
ampliaciones máximas ni aumentos de capacidad productiva acreditados.

Los auxiliares de reserva, almacenamiento, producción, cotas rectangulares y
calendario conservan sus límites: capacidad, dotación, alturas/cargas y
maniobras no pasan a acreditadas por reproducir un cálculo. Los resultados
guardan las huellas de sus entradas. Las pruebas cubren la puerta previa,
la conservación de los quince pesos y de lo desconocido, la economía sin
ofertas ficticias y la sensibilidad sin selección forzada.

El libro y el evaluador AHP de diez indicadores se conservan como auxiliares
del subconjunto con entradas anteriores, sin los lotes retirados. No ejecutan
la selección de quince criterios ni su cobertura territorial fija constituye
un requisito de la revisión. Sus casos sintéticos no eligen emplazamiento.
