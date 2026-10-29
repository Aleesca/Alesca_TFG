# Cierre del emplazamiento y sustitución de A Reigosa

## Intención y alcance

Elegir un emplazamiento académico para la planta de mecanizado y control de
culatas y cigüeñales, con una base espacial preliminar razonada. Resolver los
siete puntos indicados abajo antes de cerrar la elección. El desarrollo
posterior del TFG concretará equipos, procesos e instalaciones y permitirá
comprobar de nuevo si la ubicación elegida sigue siendo adecuada.

La elección no acredita una implantación real autorizada. Tampoco puede
apoyarse solo en una puntuación territorial o en que quepa una suma de áreas.
Si una comprobación posterior demuestra incompatibilidad o falta de espacio,
se revisarán la implantación y, cuando corresponda, el emplazamiento.

Se mantiene V300000 como referencia actual: 300.000 piezas buenas por familia
y año. El autor no fija todavía un objetivo de crecimiento. Se compararán
márgenes de ampliación sin convertirlos en capacidad productiva garantizada.
V360000 sirve como sensibilidad disponible, no como nuevo requisito.

Este archivo guarda el trabajo pendiente. El contrato técnico vigente está en
[SPEC-001](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md), el programa en
[definición del emplazamiento](../docs/definicion-emplazamiento.md) y la situación
calculada en la [memoria](../TFG_Memoria/sections/emplazamiento/balance_decision.tex)
y las salidas que genera el
[evaluador de la comparación](../scripts/evaluar_comparacion_emplazamientos.py).

Al retomar el emplazamiento, los siete puntos de este plan reúnen las
necesidades por resolver. Las rúbricas y criterios están en SPEC-001; las
entradas y valoraciones se localizan en el
[README de datos](../data/emplazamiento/README.md), y los materiales y la
frontera de las piezas en el
[caso CAD](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md).

## Decisión del autor y estado de los archivos

El autor decide retirar A Reigosa P-08 de la comparación activa y buscar una
sustituta porque prioriza disponer de mayor margen de ampliación. Se trata
de una decisión de preselección, no de una incompatibilidad técnica demostrada
ni de un umbral universal de superficie.

La retirada autoral está aplicada a la comparación activa. La sustituta de
estudio es Valcorba 2.6.B12 (ESP-CYL-04), parcela individual con GML propio y
uso industrial productivo documentado. Preselección, matriz, resultados y
memoria utilizan la misma cartera. Su adquisición en propiedad permanece
condicionada: el pliego localizado licitaba un derecho de superficie con
opción de compra, no una venta plena actual. El precio de compra de la
parcela permanece desconocido. La referencia de evaluación es la media
industrial provincial de Soria, 13,81 EUR/m²; no se transforma el canon ni
esa media en oferta de 2.6.B12.

Se pretende mantener cuatro alternativas comparables: Magaz, PLATEA LI-1.7,
PLAZA ALI-30 y Valcorba 2.6.B12. La permanencia de las tres primeras
también depende de las comprobaciones; no se les garantiza la admisión.
La falta de una sustituta acreditable no se resolverá inventando datos o
forzando una candidatura para completar cuatro casos.

## Comprobaciones que aún impiden cerrar

La elección permanece en revisión en `seleccion.json`; este plan sigue vivo.
Los ocho bloques y sus corredores están acotados, con naves revisadas y
crecimiento descontado, pero faltan dotaciones preliminares completas y
necesidades totales de servicios. Los módulos de tres funciones de cigüeñal
son parciales, sin ciclos inventados ni suficiencia atribuida a toda la línea.

El programa neto común es 7.451,06–9.679,12 m²; Magaz requiere 9.692,98 m²
por su circulación particular. Las naves dibujadas son 11.920 m² en Magaz y
10.831,46 m² en las otras tres. La ampliación ilustrada es de 1.400, 4.556,29,
2.444 y 2.651 m², respectivamente. La variante a dos niveles requiere revisar
la implantación: su plantilla conservadora es de 13.877,28 m². Son reservas
geométricas, sin capacidad de producción acreditada.

El autor ha ratificado los 33 juicios AHP y las rúbricas, y el 25-10-2026
acepta la hipótesis geométrica de tres niveles, pasillo de 4,2 m y 1–2
jornadas de preformas y retornables. Que el stock de ciclo, el material en
curso, la cuarentena y la recepción sigan sin cifra es propio de esta fase y
no impide cerrar el emplazamiento. Esas decisiones están en los archivos
dueños.
La documentación propia de Valcorba permite valorar parte de los quince
criterios. Carga impositiva queda en 50 por el régimen ordinario de SGFAL
2026, y Acceso a mano de obra cualificada queda en 100 por la suma propia de
la rúbrica. Precio Suelo queda en 100 por la media provincial de 13,81 EUR/m², referencia
sustituta y no oferta de B12. Siguen sin evidencia suficiente propia Demanda
local, Acceso a distribuidores, Restricciones medioambientales, Competencia,
Coste de acceso de agua y Gestión de residuos, en [0, 100], y Acceso a
instalaciones en [75, 100]. El precio de compra plena sigue desconocido.
`soria-muestra.json` está incorporada al registro provincial.

La lectura urbanística separa el cumplimiento documental de la ausencia de
incompatibilidad probada y de las condiciones inconclusas. El autor fija el
25-10-2026, como hipótesis académica y no como confirmación profesional, que
el objeto de estudio de LI-1.7 es la porción publicada de 35.200,36 m²,
entendida por él como media parcela. No se equipara a los 62.380 m²
catastrales ni se afirma que la división esté formalizada. La candidatura no
se retira. `urbanismo-magaz-plaza.json` existe y deja las dos preguntas en
`no_resuelto`: no aporta instrumento, cita ni frase nueva. Se conserva la
lectura ya archivada. Siguen abiertos el régimen conjunto de Magaz y la
accesoriedad industrial de ALI-30, el objeto de adquisición de LI-1.7 y la
compra plena de Valcorba, además de los
retranqueos no publicados de ALI-30 y las alineaciones de Valcorba. Ninguna se
compensa con el AHP.

El autor sitúa los muelles en dos frentes del bloque de almacén, entrada y
salida. La fachada de producción no tiene muelles. Esos frentes ya están
trasladados y el diagnóstico mide la maniobra como insuficiente: el conjunto
de 16,49 m llega en retroceso recto donde el fondo alcanza, y el giro de 15 m
solo cabe en la playa oeste de Valcorba, con la cola a 14,117 m. La superficie
de recepción sigue en null. Siguen abiertos el enlace con la calle, la espera,
el desacople y la emergencia. El solape de 0 m² no valida la simultaneidad. El
fallo no es operación autorizada ni barrido certificado. El
aparcamiento de Magaz, PLATEA y PLAZA sigue sin suficiencia urbanística. Los
totales de electricidad, agua, efluentes y residuos permanecen null por
decisión del autor: no se fijan demandas sin distribución de planta, máquinas
ni cálculo de producción, y esa comprobación posterior no bloquea el
emplazamiento. La red publicada del parque no se trata como capacidad de
parcela. No se cierra la elección.

## Orden y dependencias

1. Preparar el programa común y buscar la sustituta de A Reigosa.
2. Incorporar la nueva candidatura con identidad, evidencia y encaje propios,
   y actualizar la comparación de forma coherente.
3. Completar las comprobaciones de los siete puntos para las candidaturas
   actualizadas, incorporando lo avanzado sobre el programa común.
4. Revisar las preferencias y formular la elección académica con sus
   condiciones y comprobaciones posteriores.

La búsqueda puede avanzar en paralelo al predimensionado común de producción,
almacén y servicios. Ambos trabajos se alimentan: la búsqueda usa el programa
disponible y debe revisarlo si cambia su justificación. No hace falta completar
la maquinaria para empezar a buscar.

La sustitución bloquea el cierre de la comparación y la elección, no el
trabajo común de los puntos 1, 2, 5 y 6. Las comprobaciones particulares de los
puntos 3 y 4 pueden adelantarse para las candidaturas que se mantienen y se
harán también para la sustituta. El punto 7 se cierra al final.

## Paso previo: sustituir A Reigosa

- [x] Buscar suelo industrial con mejor perspectiva de ampliación que el
  esquema actual de A Reigosa, bajo el mismo programa y con fuentes oficiales
  o primarias. La futura ejecución de esta búsqueda cuenta con la autorización
  del autor para consultar fuentes externas en este encargo. La redacción de
  este plan no supone que esa búsqueda de sustituta se haya realizado.
- [x] Buscar una parcela individual, conforme al alcance vigente. No incorporar
  nuevas agrupaciones: Magaz se mantiene como único caso de agrupación.
  No se deduce que la sustituta tenga que estar en Galicia ni se añade una
  cuota territorial.
- [x] Identificar parcela, superficie documental y contorno reproducible por
  GML o ficha oficial acotada. Distinguir oferta, disponibilidad, identidad
  catastral y autonomía jurídica.
- [x] Contrastar preliminarmente uso industrial, parámetros urbanísticos y
  posibles restricciones excluyentes antes de desarrollar la candidatura.
- [x] Dibujar nave, almacén, producción y auxiliares, patios, personal y acceso
  bajo el mismo programa. Comparar ampliación aprovechable después de cubrir
  el programa inicial; una superficie nominal mayor no basta.
- [x] Explicar qué mejora respecto a A Reigosa y qué incertidumbres conserva.
  No imponer un porcentaje de crecimiento ni trasladar el ejemplo de Ford al
  dimensionado de esta planta.
- [ ] Asignar identidad propia a la nueva candidatura y recopilar sus datos
  para los quince criterios. No heredar rutas, clima, tarifas, capacidades,
  notas ni geometrías de A Reigosa por ocupar su puesto en la comparación.
- [x] Aplicar la retirada autoral y la incorporación coherentemente en
  `preseleccion.json`, `seleccion.json`, entradas de comparación, geometría,
  fuentes e indicadores dependientes. Conservar solo los antecedentes que
  sigan teniendo una función, identificados como ajenos a la comparación
  activa; no marcarlos como incumplimiento demostrado.
- [x] Actualizar SPEC-001, la definición del programa y demás documentos
  afectados por el cambio de candidaturas; recalcular resultados y sustituir
  tablas, texto y figuras de la memoria. Revisar referencias y comprobar el
  PDF cuando cambien figuras o maquetación.

**Cierre del paso previo:** existe una sustituta con evidencia y encaje
comparables, se ha explicado su mejora espacial y las entradas, resultados
y memoria representan el mismo conjunto de candidaturas. Si no se encuentra
una opción defendible, se consulta al autor el cambio de ámbito o del número
de alternativas antes de cerrar la selección.

## Siete puntos para resolver antes de elegir

### 1. Producción y auxiliares

- [ ] Desglosar las ocho funciones del programa adicional al almacén y
  justificar intervalos preliminares de recursos y huellas instaladas.
  Relacionar el dimensionado con el volumen y el tiempo disponible mediante
  datos sustentados o rangos explícitos, sin inventar ciclos o rendimientos.
- [ ] Incluir carga y descarga, automatización, mantenimiento y buffers
  locales; separar los servicios comunes y contar cada circulación una vez.
- [ ] Ubicar bloques acotados en la geometría disponible y contrastar una
  variante razonablemente desfavorable. Las reservas actuales no obligan a
  comprimir el proceso para conservar la nave dibujada.

**Cierre:** una configuración productiva preliminar razonada cabe por
dimensiones y conexiones, no solo por superficie. Si requiere más espacio,
se revisa la nave y se descuenta lo utilizado de cualquier reserva futura.

**Posterior:** parque definitivo, CAM, ciclos cerrados y distribución
detallada de líneas.

### 2. Almacén y stocks

- [x] Justificar las hipótesis de stock, bastidores, niveles y operación
  que sostienen el almacén de referencia. El autor acepta el 25-10-2026 la
  hipótesis geométrica de tres niveles, pasillo de 4,2 m y 1–2 jornadas de
  preformas y retornables. El contraste con el EFG 320 y el Ast de 3,749 m
  permanece como cálculo geométrico, sin selección definitiva de equipo. Que
  el stock de ciclo, el material en curso, la cuarentena y la recepción sigan
  sin cifra es propio de esta fase y no impide cerrar el emplazamiento.
- [x] Separar producto terminado, preformas, material en curso, cuarentena y
  retornables; evitar duplicarlos entre almacén, recepción y auxiliares.
- [x] Revisar la sensibilidad a dos niveles y al volumen, manteniendo la misma
  política en todas las candidaturas. Si cambia el almacén, actualizar nave,
  encaje y ampliación remanente.

**Cierre:** el almacenamiento base tiene una hipótesis operativa defendible
y sus sensibilidades relevantes están interpretadas espacialmente.

**Posterior:** cálculo estructural de estanterías y selección definitiva de
carretillas y equipos.

### 3. Urbanismo e identidad de la parcela

- [ ] Vincular cada parcela al plano y a la normativa aplicables; contrastar
  uso, retranqueos, ocupación, edificabilidad y condiciones de la actividad.
- [x] Resolver el contraste preliminar de ALI-30 atendiendo a la condición
  conocida de uso industrial vinculado y accesorio al logístico; su encuadre
  sigue inconcluso y no basta acreditar un uso industrial genérico. Contrastar
  también el régimen conjunto supuesto de Magaz y el objeto de adquisición
  de LI-1.7, con el alcance que permita la evidencia. El autor fija el
  25-10-2026, como hipótesis académica y no como confirmación profesional, que
  el objeto de estudio de LI-1.7 es la porción publicada de 35.200,36 m²,
  entendida como media parcela, sin equipararla a los 62.380 m² ni dar por
  formalizada la división. La candidatura no se retira. `urbanismo-magaz-plaza.json`
  deja el régimen conjunto de Magaz y la accesoriedad del mecanizado en ALI-30
  en `no_resuelto`, sin instrumento ni cita. El estado sigue inconcluso y no
  se pregunta al autor en este turno. Aplicar el mismo examen a la sustituta.
- [x] Separar cumplimiento, incompatibilidad probada y condición inconclusa.
  No compensar un uso incompatible mediante el AHP.

**Cierre:** la elección se apoya en una lectura urbanística preliminar
y no oculta una condición determinante. Una condición jurídica no acreditada
puede acompañar la elección académica si se explica su efecto y qué obligaría
a reabrirla; no se presenta como resuelta.

**Posterior:** licencias y formalización de compra, agrupación o división.

### 4. Accesos y seguridad

- [x] Trasladar los muelles a dos frentes del bloque de almacén, entrada y
  salida, y comprobar el retroceso. La fachada de producción no tiene muelles.
  La maniobra queda medida como insuficiente: el conjunto de 16,49 m llega en
  retroceso recto donde el fondo alcanza; el giro de 15 m solo cabe en la
  playa oeste de Valcorba y allí la cola queda a 14,117 m. El fondo de
  referencia de 32 m falla en todos los frentes. El único fondo que cubre el
  diámetro de 29 m del círculo de reserva de 14,5 m es esa playa oeste; el
  diagnóstico no coloca el círculo. El fallo no es aptitud.
- [ ] Enlazar el acceso con el viario exterior. La espera, el desacople y la
  emergencia siguen sin itinerario. El solape de 0 m² entre vehículos
  atracados no valida la simultaneidad.
- [ ] Separar circulación de mercancías y personal y reservar accesibilidad
  esencial de emergencias. Comprobar que la ampliación no elimina esas
  funciones sin una reorganización identificada.
- [x] No utilizar las siluetas o el círculo de reserva como prueba del barrido
  articulado ni declarar una operación simultánea no comprobada.

**Cierre:** el concepto incluye trayectorias y reservas preliminares
comparables, sin una contradicción espacial demostrada. Las autorizaciones
de itinerario y verificaciones detalladas pendientes quedan identificadas.

**Posterior:** autorizaciones y proyecto completo de protección contra
incendios y seguridad.

### 5. Servicios y corrientes residuales

- [x] El autor decide el 25-10-2026 que electricidad, agua, efluentes y
  residuos totales permanecen null. No se fijan demandas sin distribución de
  planta, máquinas ni cálculo de producción. Esa ausencia no bloquea el
  emplazamiento y queda como comprobación posterior.
- [x] Contrastar esos rangos con la infraestructura publicada, distinguiendo
  redes del polígono de capacidades asignadas a la parcela. Sin demanda no se
  declara suficiencia.
- [x] Identificar cualquier limitación que pueda cambiar el encaje o la
  elección y reservar espacio para las instalaciones correspondientes. Si una
  demanda posterior supera la capacidad no publicada o falta la aceptación del
  efluente, se revisan la reserva SUP-05-06 y la candidatura.

**Cierre:** hay un contraste preliminar de necesidades y oferta publicada,
con límites explícitos; no se identifica la mera presencia de una red con
suficiencia para la planta.

**Posterior o condición de la elegida:** potencia y caudal firmes, contratos,
conexiones y aceptación individual de vertidos y residuos.

### 6. Crecimiento y margen remanente

- [x] Comparar la holgura del programa inicial y la ampliación como magnitudes
  separadas. La incertidumbre inicial no vuelve a contarse como crecimiento.
- [x] Actualizar el margen conforme se justifiquen producción, almacén y
  auxiliares. Una pieza consumida por el programa inicial deja de ser reserva.
- [x] Identificar forma, continuidad, conexiones y necesidad de reorganizar
  exteriores de las piezas futuras; no equiparar su suma al suelo libre.
- [x] Utilizar V360000 como prueba disponible y separar cuánto espacio exige
  el almacén de lo que aún debe derivarse para producción y servicios. No
  escalar estos últimos linealmente ni convertir metros en piezas por año.

**Cierre:** las candidaturas disponen de una comparación explícita del margen
remanente y sus límites. Sin objetivo de crecimiento autoral no se garantiza
una producción futura concreta ni se fija un mínimo universal de reserva.

**Posterior:** objetivo de crecimiento, nueva dotación y ampliación funcional
detallada cuando se decida desarrollarlos.

### 7. Preferencias y elección académica

- [x] Revisar con el autor los juicios AHP y las convenciones materiales que
  siguen siendo propuestas. La consistencia aritmética no los ratifica.
- [x] Recalcular comparación y sensibilidad con las candidaturas actualizadas
  y con las correcciones justificadas de los seis puntos anteriores.
- [ ] Interpretar conjuntamente encaje, reserva, desembolso, criterios e
  incertidumbres. No elegir automáticamente por la mayor puntuación, parcela
  o superficie de ampliación.
- [ ] Registrar un emplazamiento elegido para el TFG, su justificación, las
  condiciones que conserva y las verificaciones posteriores que pueden
  obligar a revisar la decisión. Actualizar `seleccion.json` y la memoria de
  forma coherente. No se registra en este turno. El precio de Soria ya está
  escrito como referencia sustituta. La lectura urbanística de Magaz y PLAZA
  sigue en `no_resuelto`. Los muelles ya están en el almacén y la maniobra
  está comprobada como insuficiente. Siguen abiertos la espera, el desacople,
  la emergencia y el enlace con la calle. `seleccion.json` permanece en revisión.

**Cierre:** existe una elección académica explícita con una base preliminar
defendible. No permanecen contradicciones conocidas ocultas como asuntos
posteriores; las incertidumbres admitidas conservan su estado y alcance.

**Posterior:** ofertas no disponibles, proyecto constructivo y comprobaciones
de implantación real, sin convertir la elección del TFG en autorización real.

## Comprobación posterior y retirada del plan

La definición detallada del sistema productivo y los resultados del trabajo
se contrastarán con el emplazamiento elegido. La revisión se activa cuando
cambien necesidades relevantes: equipos, stocks, niveles, volumen, vehículos,
servicios, parámetros urbanísticos o régimen de las parcelas.

Si cambia el programa, se revisarán nave, exteriores y reserva antes de
mantener la elección. Si la solución exige otra candidatura o modifica
volumen, frontera productiva o política logística, la decisión material
corresponde al autor.

Cada punto se marca como resuelto solo cuando su evidencia y conclusión estén
en sus archivos dueños. La ejecución respetará las skills y verificaciones
aplicables, incluidas las de LaTeX al editar la memoria. Cuando sustitución y
elección estén incorporadas, se retirará o condensará este plan; las condiciones
y comprobaciones posteriores permanecerán en la documentación vigente, sin
crear una bitácora de ejecución.
