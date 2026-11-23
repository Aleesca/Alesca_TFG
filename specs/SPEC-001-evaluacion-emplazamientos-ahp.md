# Evaluación de emplazamientos

## Contrato vigente

El único escenario de demanda activo es `V300000`, con 300.000 piezas
buenas/año por familia. Cada resultado de producción, almacenamiento y encaje
identifica su escenario. Los encajes conceptuales conservan el programa base
de culata y cigüeñal, con auxiliares y almacenamiento íntegramente interior.
La ampliación por la tapa y los límites del programa están en la
[definición del emplazamiento](../docs/definicion-emplazamiento.md).
El proyecto constructivo y los costes y plazos de obra quedan fuera.

La revisión aplica las mismas necesidades a cuatro candidaturas conceptuales
activas, sin preferencia previa por Magaz ni horquilla óptima de superficie.
Magaz es la única agrupación desarrollada; PLATEA LI-1.7, PLAZA ALI-30 y
Valcorba 2.6.B12 son parcelas individuales. A Reigosa P-08 se retiró por
decisión autoral para priorizar margen de ampliación; no se declaró incompatible
ni se fijó un umbral universal de superficie. No se amplía la investigación
de agrupaciones en otros emplazamientos. En Magaz se comparan M2-08 a M2-12
como configuración principal y M2-09 a M2-12 como contraste auxiliar, ambas
bajo el mismo programa. `configuraciones-magaz.json` distingue componentes y
cabidas. Magaz requiere contrastar continuidad, oferta y régimen conjunto,
sin heredar aptitud de los lotes por separado.
Una extensión mayor no es automáticamente ineficiente. Una ampliación necesita
un contorno y un aprovechamiento preliminar comprobables.

El inventario `data/emplazamiento/identificacion-inmuebles.json` conserva las candidaturas activas y sus antecedentes como análisis interno. `preseleccion.json` recoge
la regla documental y delimita las cuatro candidaturas activas de la memoria y de
`comparacion-criterios.json`. La preselección prioriza parcelas individuales y
contornos definidos mediante GML o plano oficial acotado, con Magaz como único
caso puntual de agrupación. No clasifica prestaciones ni acredita admisibilidad.
La memoria desarrolla las cuatro candidaturas activas sin narrar la exploración interna. Los auxiliares no extrapolan rutas, series ni cadencias entre
lotes.

## Encajes comparables y programa vigente

La [ficha de requisitos de parcela](especificacion-parcela.md) fija el cribado
para el programa vigente de tres familias. Las dimensiones y reservas de los
encajes de candidaturas que se describen aquí corresponden a su programa de estudio.

Los encajes conceptuales comparan las cuatro candidaturas activas con el mismo
programa: ocupación y distribución general, accesos, maniobras de tráiler
convencional, EMS y dúo-tráiler, y crecimiento identificado. Exponen hipótesis,
límite y condiciones pendientes. No son una distribución definitiva ni un
proyecto constructivo. El encaje aporta evidencia para la admisibilidad, sin
añadir un criterio ni alterar los quince pesos.

La implantación inicial parte de reservas cubiertas de 7.451,06–9.679,12 m².
Los 2.228,06 m² de diferencia son incertidumbre del programa inicial, no
ampliación futura. La plantilla rectangular común de 110,3 × 98,2 m
(10.831,46 m²) acomoda ocho reservas con pasillos; no fija capacidad
industrial ni distribución definitiva. El almacén de referencia de 4.811,06 m²
permanece condicionado por las hipótesis de bastidores, niveles y operación.
Se autorizó estudiar una alternativa de dos niveles de 125,7 × 110,4 m
(13.877,28 m²) y un almacén de 7.039,50 m², además de stocks de 1–2 jornadas;
esas dimensiones no permiten inferir capacidad real. El autor acepta el
25-10-2026 la hipótesis geométrica de tres niveles, pasillo de 4,2 m y
1–2 jornadas de preformas y retornables. Que el stock de ciclo, el material
en curso, la cuarentena y la recepción sigan sin cifra es propio de esta fase
y no impide cerrar el emplazamiento.

El crecimiento se comprueba por separado, manteniendo nave inicial, exteriores
y recorridos. Las áreas ilustradas son 1.400 m² para Magaz, 4.556,29 m² para
PLATEA, 2.444 m² para PLAZA y 2.651 m² para Valcorba. La variante auxiliar
de cuatro parcelas de Magaz ilustra 400 m² y deja pendiente la distribución
funcional completa. No sustituye el resultado de cinco parcelas ni hereda
esa distribución. Se registran contornos, conexión a nave y límites
urbanísticos supuestos. Una pieza ilustrada no equivale al máximo posible ni
acredita aumento de producción; la incertidumbre inicial y toda la superficie
libre quedan fuera de la ampliación contada.

La identidad, las fuentes y el estado de disponibilidad de Valcorba 2.6.B12
se conservan en `identificacion-inmuebles.json`, `infraestructuras-inmuebles.json`
y `fuentes/`. El pliego de 2024 se refiere a derecho de superficie a 30 años
con opción de compra sujeta a obligaciones; no se trata como oferta de compra
plena actual ni se imputa como precio de adquisición. Su disponibilidad y la
vía para obtener propiedad plena quedan pendientes. La comparación usa la
superficie Catastro/GML y el techo y parámetros publicados del Plan Parcial;
los servicios generales del parque no acreditan capacidades de acometida
individuales ni resuelven las afecciones viarias. Los totales de electricidad,
agua, efluentes y residuos de la planta permanecen null. El autor decide el
25-10-2026 no fijarlos sin distribución de planta, máquinas ni cálculo de
producción. Esa comprobación es posterior y no bloquea el emplazamiento.

La ficha oficial `platea-li17.pdf`, en el cuaderno C1 del almacén externo de
fuentes, permite desarrollar
LI-1.7 sobre su contorno acotado: 35.200,36 m², ocupación del 70 %, techo de
35.200,36 m² y retranqueos de 7,5 m. El autor adopta el 25-10-2026, como
hipótesis académica y no como confirmación profesional, que el objeto de
estudio es esa porción publicada, entendida por el autor como media parcela.
No se equipara a los 62.380 m² catastrales ni se afirma que la división esté
formalizada. La candidatura no se retira. No se utiliza la unidad catastral
mayor como perímetro de ese lote; oferta actual y precio permanecen pendientes.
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
Dentro de A-01 se comprueba expresamente que la calificación y los usos
urbanísticos aplicables a la parcela permiten el uso industrial. Se identifica
el instrumento de planeamiento, la zona u ordenanza y su correspondencia con
la parcela o con todos los lotes de una agrupación. Se distingue el uso
anunciado en una ficha de la comprobación normativa y de la compatibilidad de
las operaciones concretas del caso. La clasificación del suelo y su estado de
urbanización se registran separadamente de la calificación y los usos permitidos.
Catastro, saneamiento o la pertenencia a
un polígono no sustituyen esa comprobación. Las condiciones sin resolver
permanecen inconclusas; una incompatibilidad demostrada es excluyente y no
se compensa mediante la nota de restricciones medioambientales.
Si el régimen urbanístico no permite el uso industrial principal que necesita
la planta, se descarta la candidatura. No se presupone una recalificación ni
se sustituye esa incompatibilidad por una penalización compensable en AHP.
Un eventual cambio de uso y sus costes exigirían otro supuesto de estudio;
no se estiman como un sobrecoste cierto sin procedimiento y evidencia.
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
no fijan dotaciones. Las ocho reservas funcionales suman 2.640–4.868,06 m²;
las superficies exteriores de 3.200–4.800 m² son hipótesis, sin mínimo industrial acreditado; no se atribuyen
a una norma ni se usan para afirmar aptitud. Se consideran tráiler convencional,
EMS y dúo-tráiler como escenarios conceptuales autorizados por el autor el
21-10-2026. La suma de áreas no prueba encaje, ni un círculo de giro demuestra
barrido. Retranqueos, viales compartidos, aparcamiento y auxiliares no se
cuentan dos veces.

## Quince criterios y economía

Los quince criterios se ponderan mediante AHP jerárquico: una matriz 3 × 3
compara continuidad, economía/personas y entorno; tres matrices 5 × 5 comparan
sus criterios. `juicios-ahp.json` contiene los 33 pares independientes,
recíprocos y su justificación. El autor ratificó los 33 juicios y las rúbricas
actuales el 25-10-2026; no se atribuye una elicitación original de pares.
La escala admite 1 a 9 y sus inversos, con diagonal unidad. Se obtiene el
autovector principal positivo normalizado y el peso global es el producto de
prioridad de grupo y prioridad local. Se calcula CI=(lambda_max-n)/(n-1) y
CR=CI/RI; se adoptan RI3=0,52 y RI5=1,11 de la tabla 5 de Saaty (2008),
referencia existente `saaty2008measurement`. CR>0,10 rechaza la matriz; no se
corrigen juicios para favorecer una candidatura. La menor importancia de
Demanda local se expresa en los pares, sin prefijar su porcentaje.

Las alternativas se valoran mediante rúbricas absolutas comunes de 0–100,
independientes de sus valores extremos. El AHP se aplica a las preferencias
entre criterios; no se simulan comparaciones de alternativas dividiendo notas,
ceros o ausencias, ni se atribuye al autor una elicitación no realizada.
`calcular_ahp_criterios.py` recalcula y sincroniza pesos; el evaluador vuelve a
resolver las matrices y rechaza entradas con pesos desfasados. Las prioridades
directas anteriores son auxiliares y no gobiernan el balance vigente.

Una nota ausente conserva [0,100]; no se imputa cero ni media, ni se
renormaliza sobre notas conocidas. El evaluador rechaza duplicados, criterios
ajenos, pesos distintos e intervalos inválidos. La suma ponderada mantiene
las cotas analíticas, sin atribuirles confianza probabilística.

Las rúbricas de `criterios-usuario.json` fueron ratificadas el 25-10-2026:

- **Facilidad gubernamental para la implantación industrial:** cobertura de
  interlocución, acompañamiento individual, coordinación entre administraciones
  y orientación de instrumentos públicos de inversión. Cada función acreditada
  aporta 25 puntos; desconocida conserva [0,25], ausencia probada aporta cero.
  `facilidad-gubernamental.json` contiene fuentes regionales y localizadores.
  No puntúan empleo, proveedores, número de fábricas, concesiones supuestas ni
  vías estratégicas cuya elegibilidad no se ha acreditado. Es un proxy de apoyo
  publicado, sin medir plazos ni resultados reales de tramitación.
- **Seguridad:** categoría 7 de robos con fuerza de Interior, enero–diciembre
  de 2025, dividida por población provincial oficial a 1-1-2025 y multiplicada
  por 1.000. `seguridad-provincial.json` fija s=100 max(0,1-r/5), anclas
  convencionales independientes de la muestra. El balance no publica polígonos;
  se declara la escala provincial y la inclusión de domicilios. La seguridad
  interna y del proceso es una condición excluyente del diseño y operación,
  sin puntuación territorial.
- **Meteorología:** humedad relativa media a 2 m de ERA5, 1991–2020, UTC,
  misma variable y periodo completo de 10.958 días para los puntos asociados
  a las candidaturas activas, incluida la serie propia de Soria para Valcorba.
  No se reutilizan puntos de referencia de las candidaturas retiradas.
  s=100-H es una preferencia de estudio por menor humedad, sin modelo de
  corrosión ni óptimo higrotérmico acreditado. Se conservan respuesta completa,
  consulta y puntos pedido/devuelto; calor, helada y lluvia intensa no puntúan.
- **Residuos:** cuatro familias con gestores autorizados y reciclaje metálico
  explícito, instalación, LER y operación pertinentes dentro de 90 minutos por
  carretera en ambos sentidos, usando max(ida,vuelta). R4 y R13 se distinguen;
  almacenamiento previo no se presenta como reciclaje final ni como contrato.
- Salario de Oficial de Primera del metal y empleo manufacturero/FP pertinente
  conservan sus bases comparables. Salario convencional, coste empresarial y
  personal disponible son conceptos distintos. Agua atiende a refrigeración y
  lavado: tarifa y servicio publicado no acreditan caudal o calidad A-04.

El indicador Precio Suelo conserva su rúbrica unitaria y recibe el peso AHP. El contraste de
adquisición añade el desembolso de la candidatura completa sobre una base común
sin IVA, obra ni bonificaciones condicionadas. Para agrupaciones suma ofertas
y deriva el unitario medio con la cabida comercial. No multiplica medias de
polígono para inventar ofertas individuales. La utilidad de reservas se expone
aparte; no se añade un decimosexto criterio ni se redistribuyen prioridades.

La referencia de Precio Suelo sigue la prioridad oferta individual, media industrial del polígono y muestra provincial industrial. Las medias requieren precios fechados desde 2023; se excluyen las referencias IAF de 2012 y el suelo urbano de usos mezclados. La muestra documentada en `data/emplazamiento/precios-industriales-muestra-provincial.json` suma bases públicas sin IVA y las divide por la superficie conjunta: Teruel 19,53 EUR/m² (cuatro lotes de dos municipios, 2024), Zaragoza 91,79 EUR/m² (dos lotes de dos municipios, 2023–2025) y Soria 13,81 EUR/m² (28 lotes de Los Rábanos, Navaleno y Vinuesa, 2024–2025; cociente 52.109.995/3.773.100). Son muestras limitadas de ofertas, sin media oficial del mercado provincial. La de Soria es la referencia sustituta de Valcorba: no es oferta de la parcela 2.6.B12 ni compra plena. El contraste de igual peso municipal, 18,58 EUR/m², no sustituye a la media ponderada. El canon de 1.552.000 EUR del pliego de 2024 queda fuera. Su producto por la superficie identificada produce un importe orientativo separado de la oferta real, que sigue pendiente para LI-1.7, ALI-30 y la compra de B12. No estima formalización, partición ni acometidas.

El precio de Magaz se recalcula para cada configuración sumando los importes
directos publicados y dividiendo por su cabida comercial conjunta. La tarifa
unitaria redondeada de 17,33 EUR/m² no sustituye esos importes. Para M2-09 a
M2-12 son 415.238,09 EUR sobre 23.566,59 m² comerciales; para M2-08 a M2-12,
486.227,44 EUR sobre 27.663,39 m². Las cabidas catastrales de 23.565 y
27.662 m² se utilizan para el contraste físico, sin alterar la oferta.
Las notas de contexto territorial mantienen sus límites y usan los pesos AHP;
cambiar la configuración no transfiere acometidas, capacidad o admisibilidad
de los lotes anteriores a los añadidos. Se revisa la atribución de rutas,
umbrales y parámetros específicos y se recalcula la nota del precio.

Logística mantiene los arcos Ourense, Aretxabaleta y Valladolid, con Steyr como
sensibilidad; las distancias no validan acceso de pesados ni contratos.
Demanda local significa posibles compradores de motores; distribuidores,
suministros de continuidad; competencia, cooperación potencial. No se suponen
compras, acuerdos ni capacidad disponible. Servicios publicados, salarios de
referencia y apoyo público no acreditan capacidades, contratación o concesiones.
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
`calcular_sensibilidad_ahp.py` utiliza las candidaturas del balance
bajo su mismo alcance, incluido el modo académico condicionado; modifica un
peso ±10 % y ±20 % y reescala los restantes. Añade la perturbación de cada juicio AHP al vecino inmediato de la escala,
recalcula las prioridades y rechaza los casos con CR>0,10. No propone
una ubicación por mayor cota inferior. Sin dos candidaturas comparables devuelve
`no_calculable`. Los intervalos son posibilidades analíticas, no estadísticos.
La logística BASE usa su nota de referencia puntual; la sensibilidad al
destino y al reparto de arcos se calcula aparte. La elección para el TFG se
fundamenta en las notas, los encajes y sus límites, sin exigir dominancia
matemática donde los intervalos se solapan.

`calcular_envolvente_planta_preliminar.py` valida reservas individuales y sus
sumas, mantiene techos desconocidos como nulos y distingue contraste escalar
de admisibilidad. Aplica las mismas reservas compactas/holgadas al programa
común; no convierte el contraste en una matriz de todas las candidaturas del
inventario interno. La sensibilidad de
entregas suspendidas no reemplaza el escenario de entregas continuadas.
Los cuatro encajes, incluidas las dos configuraciones de Magaz, se rigen por
este contrato. Ninguno valida agrupación legal, disponibilidad del suelo,
derechos edificatorios, cumplimiento normativo integral, acometidas, barridos,
itinerarios de emergencia, aparcamiento normativo, capacidad de almacén ni
aumento productivo. Las condiciones pendientes se conservan en los datos de
cada candidatura. Reproducir el cálculo o alcanzar una superficie no elige
emplazamiento. Los ejemplos de Ford y de NACL no fijan un porcentaje de
crecimiento ni añaden un criterio.

`encajes-finalistas.json` y `calcular_encajes_finalistas.py` materializan un
esquema por candidatura activa con el programa inicial y crecimiento separado,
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
vehículos pesados» y «Acceso de personal». El interior separa las ocho
reservas funcionales y los corredores acotados, sin equipararlos a dotaciones
de máquinas ni superficies definitivas; el acceso de personal
no se equipara a un itinerario exclusivamente peatonal. Las bases bibliográficas
de la nomenclatura se citan en la memoria. Las exportaciones `*-memoria.pdf` aprovechan el espacio de
la página con un campo ajustado a cada parcela y rótulos mayores; su escala
se lee en la barra métrica, sin atribuirles la escala física de los originales.

El patio se reserva como rectángulo completo junto a la nave: no se recorta
contra la punta triangular para aparentar cabida. Se comprueba su contención,
su contacto con la fachada y su fondo perpendicular libre, que se acota.
La referencia de 32 m delante del muelle procede de la NTP 1076 del INSHT
(2016), para semirremolques; es buena práctica de estudio, sin validar conjuntos
de 25,25 o 32 m. Los muelles de estudio quedan en dos frentes del bloque
de almacén, entrada y salida. La fachada de producción no tiene muelles. El
diagnóstico de retroceso a esos frentes mide la maniobra como insuficiente.
El conjunto de 16,49 m llega en retroceso recto donde el fondo alcanza. El
giro de estudio de 15 m solo cabe en la playa oeste de Valcorba, y allí la
cola articulada queda a 14,117 m. El fondo de 32 m no produce atraque
contenido en ningún frente. El círculo de reserva de 14,5 m tiene 29 m de
diámetro y solo ese fondo oeste lo cubre; el diagnóstico no coloca el círculo.
Siguen abiertos la espera, el desacople, la emergencia y el enlace con la
calle. El solape de 0 m² no valida la simultaneidad. Reproducir el cálculo no
autoriza la operación ni certifica el barrido. La superficie de recepción
permanece null.

Los exteriores y las piezas de crecimiento se contrastan con cada nueva
configuración, sin trasladar las superficies del esquema auxiliar de tres
parcelas. Las áreas adicionales se publican solo tras comprobar sus polígonos.
Los ensayos no presuponen compra ni autorización de agrupación y no representan
ampliaciones máximas ni aumentos de capacidad productiva acreditados.

Los auxiliares de reserva, almacenamiento, producción, cotas rectangulares y
calendario conservan sus límites: capacidad, dotación, alturas/cargas y
maniobras no pasan a acreditadas por reproducir un cálculo. Las pruebas cubren la puerta previa,
la derivación y consistencia de los pesos y la conservación de lo desconocido, la economía sin
ofertas ficticias y la sensibilidad sin selección forzada.

El libro y el evaluador AHP de diez indicadores se conservan como auxiliares
del subconjunto con entradas anteriores, sin los lotes retirados. No ejecutan
la selección de quince criterios ni su cobertura territorial fija constituye
un requisito de la revisión. Sus casos sintéticos no eligen emplazamiento.

`calcular_escenarios_produccion.py` recalcula para los escenarios configurados la
frontera inversa de capacidad, los recursos paralelos de estudio, los bastidores
y la disposición. La configuración vigente solo incluye `V300000`.
Las reservas productivas y auxiliares se mantienen explícitas como hipótesis;
no se infieren máquinas ni superficies desde un porcentaje de volumen. Cada
candidatura recibe idénticas hipótesis dentro de cada escenario.
Un déficit escalar de la nave dibujada exige revisarla, sin declarar incompatible
toda la parcela.
