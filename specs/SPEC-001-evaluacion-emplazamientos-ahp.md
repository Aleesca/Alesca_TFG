# Evaluación de emplazamientos

## Alcance

El único escenario de demanda activo es `V300000`, con 300.000 piezas
buenas/año por familia. Cada resultado de producción, almacenamiento y encaje
identifica su escenario. Las cuatro implantaciones conservan la nave U-45-COM,
con culata, tapa de culata, cigüeñal, auxiliares y almacenamiento interior.
Los límites del programa están en la
[definición del emplazamiento](../docs/definicion-emplazamiento.md).
El proyecto constructivo y los costes y plazos de obra quedan fuera.

La revisión compara las [cuatro candidaturas](../docs/definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com)
de `preseleccion.json`. Las dos agrupaciones se estudian
bajo las condiciones geométricas, comerciales y urbanísticas de la
[ficha de parcela](especificacion-parcela.md#uso-acceso-y-agrupación).
Una extensión mayor no es automáticamente ineficiente. Una ampliación necesita
un contorno y un aprovechamiento preliminar comprobables.

El inventario `data/emplazamiento/identificacion-inmuebles.json` conserva las
cuatro candidaturas y los antecedentes del análisis interno. `preseleccion.json`
recoge la regla documental y delimita las candidaturas activas de la memoria y
de `comparacion-criterios.json`. La preselección prioriza parcelas individuales
y contornos definidos mediante GML o plano oficial acotado. No clasifica
prestaciones ni acredita admisibilidad. Los auxiliares no extrapolan rutas,
series ni cadencias entre lotes.

## Encajes comparables

La [ficha de requisitos de parcela](especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
fija el cribado del programa de tres familias.

Los encajes conceptuales comparan las candidaturas activas con el mismo
programa: ocupación y distribución general, accesos, maniobras de tráiler
convencional, EMS y dúo-tráiler, y crecimiento identificado. Documentan las
hipótesis y los límites del cribado. El encaje aporta evidencia para la admisibilidad, sin
añadir un criterio ni alterar los quince pesos.

Los encajes conservan la envolvente de nave `U-45-COM`, las reservas
interiores y los módulos exteriores definidos en la
[ficha de parcela](especificacion-parcela.md#requisitos-de-parcela-impuestos-por-la-referencia-interior-u-45-comercial)
para cada tipo de implantación.

El crecimiento se comprueba por separado, manteniendo nave inicial, exteriores
y recorridos. Se registran contornos, conexión a nave y límites urbanísticos
supuestos. Una pieza ilustrada no equivale al máximo posible ni acredita aumento
de producción; la incertidumbre inicial y toda la superficie libre quedan fuera
de la ampliación contada.

El crecimiento de estudio se compara sin anticiparlo desde la cabida. Los totales de electricidad,
agua, efluentes y residuos de la planta se registran como `null` en la
comparación. Su cálculo corresponde al dimensionado de las instalaciones.

## Comprobaciones y alcance de la decisión

A-01 a A-07 cubren uso/ambiente, encaje, electricidad, agua, corrientes
residuales, acceso/maniobras y afecciones/seguridad de implantación. Cada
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
se sustituye esa incompatibilidad por una penalización compensable en la suma ponderada.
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

`scripts/emplazamiento/evaluar_comparacion_emplazamientos.py` exige las siete comprobaciones,
rechaza estados inválidos y cumplimientos sin evidencia, y rechaza la entrada
de candidaturas con incumplimientos: se retiran junto con sus datos exclusivos.
En el modo estricto, alguna condición inconclusa impide calcular puntuación
global. En el modo académico autorizado, calcula intervalos con los quince
pesos y conserva el estado `inconcluso` de los requisitos sin evidencia suficiente.
La falta de información no es una incompatibilidad. El evaluador no escoge
una identidad por mayor cota inferior ni por puntuación imputada. La elección
se registra como juicio académico explícito en `seleccion.json`. Su fundamento
se documenta en la [definición del emplazamiento](../docs/definicion-emplazamiento.md#estado-de-la-decisión).

El predimensionado separa el almacén calculado por unidades de carga
(`almacenamiento-preliminar.json`) y las reservas conceptuales por función
([ficha de parcela](especificacion-parcela.md)). Las superficies de máquinas de
referencia no fijan dotaciones, y las bandas de reserva interior y exterior son
hipótesis de estudio sin mínimo industrial acreditado; no se atribuyen a una
norma ni se usan para afirmar aptitud. Se consideran tráiler convencional,
EMS y dúo-tráiler. El articulado es el vehículo habitual. EMS y dúo-tráiler
son llegadas ocasionales ensayadas por separado. La suma de áreas no prueba encaje, ni un círculo de giro demuestra
barrido. Retranqueos, viales compartidos, aparcamiento y auxiliares no se
cuentan dos veces.

## Quince criterios y economía

Cada candidatura se puntúa de 0 a 100 por criterio mediante una medida o un
nivel cualitativo acreditado. Las rúbricas son comunes y se fijan con
independencia de los extremos de las alternativas. Para obtener la nota
global se suman los productos de cada nota por su peso. Los pesos proceden de
las prioridades directas y se normalizan una vez a suma uno. La rúbrica actual
de facilidad gubernamental conserva el peso del factor de apoyo público de
la matriz original. Los juicios por pares y sus comprobaciones de
consistencia se conservan en `juicios-ahp.json` como antecedente del AHP.

En una ficha sin dato suficiente, el intervalo de 0 a 100 conserva la
incertidumbre de la nota. Las cotas más estrechas se fundamentan en los tramos
de la rúbrica compatibles con la documentación. La amplitud total en puntos
es la suma de las amplitudes de cada criterio multiplicadas por su peso. El
evaluador exige notas puntuales o cotas de amplitud máxima de 3 puntos para
todas las candidaturas comparadas antes de registrar la elección. Mantiene
los quince pesos al diagnosticar las lagunas y rechaza pesos desfasados,
criterios duplicados e intervalos inválidos.

Las definiciones operativas, fórmulas y anclas de las rúbricas constan en
`criterios-usuario.json` (con registros territoriales auxiliares en
`facilidad-gubernamental.json`, `seguridad-provincial.json`, etc.), manteniendo
las siguientes reglas de alcance y comparabilidad:

- **Facilidad gubernamental:** proxy de apoyo institucional publicado sobre
  funciones de acompañamiento acreditadas, sin puntuar empleo, proveedores ni
  vías estratégicas sin elegibilidad probada, y sin medir plazos reales.
- **Seguridad:** balance oficial de criminalidad provincial; declara la escala
  provincial y la inclusión de domicilios, sin puntuar la seguridad interna o
  del proceso.
- **Meteorología:** serie climática común para las candidaturas activas, sin
  reutilizar puntos de referencia de lotes retirados ni atribuirle modelos de
  corrosión.
- **Residuos:** cobertura de gestores autorizados pertinentes por carretera en
  ambos sentidos, distinguiendo tratamiento final de almacenamiento previo y sin
  equivaler a contrato.
- **Restricciones medioambientales:** regla simplificada sobre calificación
  industrial del suelo y disponibilidad de saneamiento (penalizando al mínimo o
  descartando la necesidad de recalificación, sin compensarla con la nota de
  criterios), sin sustituir la comprobación urbanística y ambiental en `A-01`.
- Salario de Oficial de Primera del metal y empleo manufacturero/FP pertinente
  conservan sus bases comparables. Salario convencional, coste empresarial y
  personal disponible son conceptos distintos. Agua atiende a refrigeración y
  lavado: tarifa y servicio publicado no acreditan caudal o calidad A-04.

El indicador Precio Suelo conserva su rúbrica unitaria y su peso directo. El contraste de
adquisición añade el desembolso de la candidatura completa sobre una base común
sin IVA, obra ni bonificaciones condicionadas. Para agrupaciones suma ofertas
y deriva el unitario medio con la cabida comercial. No multiplica medias de
polígono para inventar ofertas individuales. La utilidad de reservas se expone
aparte; no se añade un decimosexto criterio ni se redistribuyen prioridades.

La referencia de Precio Suelo sigue la prioridad oferta individual, media
industrial del polígono y muestra provincial industrial
(`data/emplazamiento/precios-industriales-muestra-provincial.json` y
`precios-suelo.json`). Las medias requieren precios fechados desde 2023 (sin
IVA, excluyendo referencias IAF de 2012 y suelo urbano de usos mezclados). La
muestra provincial constituye un proxy orientativo limitado que no representa
media oficial del mercado ni estima formalización, partición o acometidas.

Las notas de contexto territorial mantienen sus límites y usan los pesos directos. Se revisa la atribución de rutas,
umbrales y parámetros específicos cuando cambie la identidad física del estudio.

Logística mantiene los arcos Ourense, Aretxabaleta y Valladolid, con Steyr como
sensibilidad; las distancias no validan acceso de pesados ni contratos.
Demanda local significa posibles compradores de motores; distribuidores,
suministros de continuidad; competencia, cooperación potencial. No se suponen
compras, acuerdos ni capacidad disponible. Servicios publicados, salarios de
referencia y apoyo público no acreditan capacidades, contratación o concesiones.
Las definiciones completas están en los criterios de la memoria.

## Resultados y comprobación

`scripts/emplazamiento/evaluar_comparacion_emplazamientos.py` genera `balance-criterios.json`.
`seleccion.json` registra el estado de la decisión y la justificación cuando
se adopta una candidatura. El evaluador exige que la identidad elegida
tenga notas y encaje comparados, comprobaciones geométricas satisfactorias
y, cuando la decisión lo requiere, una ampliación identificada. No exige ni
fabrica dominancia matemática. El resultado conserva la aptitud inconclusa;
la sensibilidad conserva la ausencia de elección o propaga una decisión
declarada, sin elegir otra por algoritmo.
`scripts/emplazamiento/calcular_sensibilidad_ahp.py` utiliza las candidaturas del balance
bajo su mismo alcance, incluido el modo académico condicionado; modifica un
peso ±10 % y ±20 %, reescala los restantes y guarda los ensayos en
`sensibilidad-ponderada.json`. Sin dos candidaturas comparables devuelve
`no_calculable`. Los intervalos son posibilidades analíticas, no estadísticos.
La logística BASE usa su nota de referencia puntual; la sensibilidad al
destino y al reparto de arcos se calcula aparte. La elección para el TFG se
fundamenta en las notas, los encajes y sus límites, sin exigir dominancia
matemática donde los intervalos se solapan.

`scripts/distribucion_planta/calcular_envolvente_planta_preliminar.py` valida reservas individuales y sus
sumas, mantiene techos desconocidos como nulos y distingue contraste escalar
de admisibilidad. Aplica las mismas reservas compactas/holgadas al programa
común; no convierte el contraste en una matriz de todas las candidaturas del
inventario interno. La sensibilidad de
entregas suspendidas no reemplaza el escenario de entregas continuadas.
Los encajes conceptuales no validan agrupación legal, disponibilidad del suelo,
derechos edificatorios, cumplimiento normativo integral, acometidas, barridos,
itinerarios de emergencia, aparcamiento normativo, capacidad de almacén ni
aumento productivo. Los límites de la evidencia se conservan en los datos de
cada candidatura. Reproducir el cálculo o alcanzar una superficie no elige
emplazamiento.

`encajes-finalistas.json` y `scripts/emplazamiento/calcular_encajes_finalistas.py` materializan un
esquema por candidatura activa con el programa inicial y crecimiento separado. Comprueban contención de la nave y las
piezas de crecimiento en la envolvente supuesta, separación entre nave,
mercancías y personal, unión de superficies compartidas y límites de ocupación
y techo. La ampliación ilustrada debe compartir borde con la nave y mantener
libres patios y accesos; si no se asigna, no se declara imposible en otras
distribuciones. Los resultados son geometrías de estudio, sin barridos ni
admisibilidad integral acreditados. Los retranqueos y contornos se aplican
según el planeamiento y la ficha o GML de cada nueva candidatura.

Los dibujos se publican en hojas independientes A4 apaisadas, sin ejes ni
cuadrícula, a escala común 1:2000 en el PDF original al 100 % y con barra métrica
para su reproducción en la memoria. Cada alternativa ocupa una página también
en las colecciones PDF.
Los rótulos usan tipografía romana y nombran directamente cada zona, sin
leyenda. Se emplean «Reserva para producción y servicios de planta», «Reserva
para ampliación», «Patio de maniobras», «Aparcamiento de personal», «Acceso de
vehículos pesados» y «Acceso de personal». El interior separa las ocho
reservas funcionales y los corredores acotados, sin equipararlos a dotaciones
de máquinas ni superficies definitivas; el acceso de personal
no se equipara a un itinerario exclusivamente peatonal. Las bases bibliográficas
de la nomenclatura se citan en la memoria. La colección `encajes-finalistas-ajustado.pdf`
aprovecha la página con un campo adaptado a cada parcela y rótulos mayores.
En esa colección la escala se lee en la barra métrica.

El patio se reserva como rectángulo completo junto a la nave: no se recorta
contra la punta triangular para aparentar cabida. Se comprueba su contención,
su contacto con la fachada y su fondo perpendicular libre, que se acota; los
requisitos geométricos de muelles y playas constan en la
[ficha de parcela](especificacion-parcela.md#implantación-exterior) y el alcance
de los ensayos de acceso en la
[definición del emplazamiento](../docs/definicion-emplazamiento.md#accesos-preliminares).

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

`scripts/fabricacion/calcular_escenarios_produccion.py` recalcula para los escenarios configurados la
frontera inversa de capacidad, los recursos paralelos de estudio, los bastidores
y la disposición. La configuración vigente solo incluye `V300000`.
Las reservas productivas y auxiliares se mantienen explícitas como hipótesis;
no se infieren máquinas ni superficies desde un porcentaje de volumen. Cada
candidatura recibe idénticas hipótesis dentro de cada escenario.
Un déficit escalar de la nave dibujada exige revisarla, sin declarar incompatible
toda la parcela.
