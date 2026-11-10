# Rutas de fabricación de culata, tapa de culata y cigüeñal

Estas rutas desarrollan los bloques de la [organización espacial](distribucion-planta.md).
Son recorridos funcionales candidatos, con escenarios de tiempos por operación.
El recuento nominal de puestos se consulta en la distribución; no selecciona
equipos. Las capacidades de espera y las cajas de puesto siguen sin completar.
Cada bloque puede contener varias operaciones
y amarres; una flecha no representa un transportador elegido.

El documento reúne tres rutas: [culata](#culata), [tapa de culata](#tapa-de-culata)
y [cigüeñal](#cigüeñal). La tapa se mecaniza como pieza independiente;
montarla sobre la culata queda fuera de esta fase.

Los enlaces remiten a datos, comprobaciones o fuentes que justifican lo escrito.
La decisión y su límite se explican aquí; consultar una referencia permite
comprobar su fundamento. Los códigos de herramienta son referencias comerciales
para identificar el producto, no nombres de operaciones.

Su desarrollo en fichas y la comprobación de los amarres siguen el
[contexto de fabricación](contexto-fabricacion.md).

## Base del caso

La [frontera de trabajo](frontera-de-trabajo.md) mantiene el mecanizado y el
control de ambas familias con sus auxiliares. Montaje y ensayo del motor
quedan fuera de esta fase; la salida conserva una interfaz futura con ellos.

El [documento del caso](../TFG_Memoria/docs/emplazamiento-ahp-caso-datos.md),
apartados de materiales y tratamientos, registra las decisiones del usuario:

- **Culata:** cuerpo de AlSi7MgCu0.5 T5 fundido por gravedad y recibido en esa
  condición. Se mecanizan cuerpo y alojamientos; no se instalan asientos,
  guías, válvulas, levas, tapa ni colector. Fundición y condición térmica de
  entrada pertenecen al proveedor.
- **Cigüeñal:** preforma forjada de 42CrMo4 +QT recibida del proveedor.
  Inducción localizada dentro de planta después del mecanizado previo y
  antes del rectificado final, con controles asociados. Nitrocarburizado y
  rolado quedan fuera del BASE. No se añade un horno para obtener el +QT.

Los identificadores CUL y CIG remiten a los bloques de
[producción preliminar](../data/emplazamiento/produccion-preliminar.json).
Ese archivo registra una línea final dedicada de lavado individual para
culata y otra por lotes para cigüeñal. No se transfieren aquí sus referencias
de máquinas como equipos seleccionados ni sus hipótesis como capacidad probada.

**Estado de las secuencias:** se conservan las funciones aceptadas. El orden
de estudio de superficies, transferencias de amarre y controles de parada
toma los alojamientos y las cajas de CUL-E-02. CUL-E-01, revisión geométrica
2, sigue siendo la copia de entrega y no se sobrescribe. El cigüeñal de este
orden es P-CIG-5-C. El [diseño de estudio](diseno-fabricacion-estudio.md)
define PF-CUL-02/PF-CIG-02, contactos nominales de útil, cargas y límites
numéricos de control, con sus comprobaciones. La cualificación industrial y
la conformidad de piezas físicas no se deducen de esos cálculos.
El desglose siguiente relaciona cada operación candidata con las zonas de
[PF-CUL-01 y PF-CIG-01](preformas-fabricabilidad.md#preformas-de-referencia-y-superficies)
o con una función de la ruta. Las tablas de secuencia concretan la precedencia
dentro de CUL-01 y CIG-01/CIG-02. Las superficies de amarre se concretan en
contactos de estudio; no son útiles comerciales seleccionados. Las columnas
de datos pendientes incluyen definición aún incompleta y comprobaciones de cada función:
los objetivos del estudio están en su documento dueño. Una operación
situada y calculada no acredita una pieza fabricada conforme.

Las [mediciones CAD de operaciones](../data/fabricacion/mediciones-cad-operaciones-fusion.json)
identifican cuerpos, referencias y superficies. En CUL-E-02, las tres
huellas superiores Ø12 mm quedan completas y las zapatas exteriores de
20 mm no interfieren. La preforma nominal contiene el objetivo final y una
[cota conservadora de los seis apoyos](../data/fabricacion/mediciones-cad-operaciones-fusion.json#/envolvente_apoyos_preforma_culata_2026_11_02)
permite usarlos en el paso 5 si al terminar cierres y lateral se retira la
reserva local que invade cada zapata sobre su huella. El
[sólido intermedio medido](../data/fabricacion/cierre-geometria-proceso.json#/intencion_2),
con inferior, laterales y cierres terminados y sin mecanizar guías, cajas ni
prenúcleos, tiene 5.342.378,637836 mm³ y 793 caras: las seis huellas Ø12
miden 113,097336 mm² cada una y las seis zapatas exteriores de 20 mm
intersectan 0 mm³, en sus puntos fijos. Conserva íntegro el objetivo final;
no demuestra recorrido del útil, contacto físico ni capacidad mecánica.

La comprobación de tapa y junta usa la culata suelta
`data/cad/CAD - Piezas/Culata.step`, no el ensamblaje homónimo de la raíz.
El montaje nominal ensayado cubre las tres huellas y no intersecta los
sólidos de tapa y culata; no acredita tolerancias, apriete ni estanqueidad.
Las mediciones y su alcance están en
[la lectura de componentes](../data/fabricacion/mediciones-cad-operaciones-fusion.json#/tapa/step)
y [la alineación](../data/fabricacion/mediciones-cad-operaciones-fusion.json#/tapa/alineacion).
CUL-5 y CUL-6 conservan la exclusión del mecanizado de entrega mientras no
se justifique otra función; siguen correspondiéndoles limpieza y control.

En el cigüeñal P-CIG-5-C, la comprobación continua de las cuatro redes
sustituye al muestreo anterior para juzgar comunicación y salidas en el
intervalo considerado, con la punta modelada a 140° nominales. Su alcance y la propuesta de desbarbado e
inspección se detallan en las secciones correspondientes de este documento.
Los índices de caras de una importación no identifican caras de otra
revisión; la comunicación geométrica tampoco demuestra ausencia de rebabas.

Las ventanas 65–100 HBW y 270–320 HBW son hipótesis de suministro, no
medidas de lote. Las consultas de
[ToolGuide](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json)
conservan material, tarea, entradas, herramientas y condiciones recomendadas.
Las máquinas y durezas nominales del formulario no se convierten en equipos
de planta ni propiedades medidas. La consulta de torneado de muñequilla no
representa su excentricidad y la consulta de broca Ø6 no resuelve por sí sola
el acabado 6,000–6,010 mm de las guías.
Los [comparadores de máquinas publicados](../data/emplazamiento/fuentes/maquinas-candidatas-mecanizado.json)
aportan recorridos y límites de husillo para estudiar fresado y torneado; aún
deben comprobarse las configuraciones, curvas de par, accesos y amarres de
cada operación antes de seleccionar recursos.

La [conversión del par de planeado](../data/fabricacion/fuerzas-planeado-preliminares.json)
da referencias tangenciales medias para las consultas del plano inferior y
un lateral. La consulta anterior sin Ra da una referencia de desbaste
lateral superior en módulo a la hipótesis de 500 N en plano de CUL-EQUILIBRIO;
la consulta posterior con Ra usa otra herramienta. Aún faltan dirección, picos de corte interrumpido,
otras componentes y coherencia de la mayoración para definir la carga del caso;
la comparación no acredita ni descarta por sí sola el amarre.

Las CoroBore 825 estudiadas no se adoptan para el perfil de las cajas:
sus plaquitas de radio 0,2 mm no reproducen el R0,080 exterior ni el R0,020
interior. La selección elegida de apertura y perfilado especial está en
«Acabado de las ocho cajas con perfilador especial». El
[dictamen de catálogo](../data/fabricacion/acceso-cajas.json#/dictamen_catalogo)
conserva el alcance de las alternativas descartadas. Los tiempos aislados
de ToolGuide no constituyen tiempos de la ruta completa.
Los [subtotales parciales de tiempos](../data/fabricacion/subtotales-tiempos-preliminares.json)
combinan componentes documentados antes de cerrar la ruta completa. En la propuesta
vigente, el escenario de ambos laterales CUL-01.3 está integrado en el cálculo
global de tiempos ([tiempos-ruta-estudio.json](../data/fabricacion/tiempos-ruta-estudio.json)),
y usa la definición nominal adoptada de huellas funcionales y plato Ø63.
No consume el recorrido de extremo incompatible del escenario anterior.
Los [casos de comprobación de amarres](../data/fabricacion/casos-comprobacion-amarres.json)
relacionan las operaciones y montajes con los casos existentes y los casos
que aún necesitan definición; sus cargas genéricas no acreditan todos los
cortes de la ruta.

## Culata

La reserva y recepción de PF-CUL-J se definen en el
[suministro nominal](suministro-preformas.md#definición-lateral-adoptada-para-la-culata);
las huellas de junta pertenecen a la [definición de piezas](definicion-tecnica-piezas.md#interfaces-laterales-del-estudio).
CUL-01.3 usa un único plato funcional Ø63 para ambas huellas y los apoyos B.

**Secuencia de CUL-01.3.** En CUL-A, sobre el plano inferior A terminado,
localizar mediante el extremo y el lateral opuesto al corte. Mantener las
bridas superiores fuera del barrido y retraer los topes del lado trabajado.
Terminar y controlar el primer lateral antes de usarlo como referencia del
segundo. Las dos huellas B existentes quedan terminadas por el mismo plato;
no requieren cepillado, electroerosión ni una segunda herramienta lateral.

Se concreta un centro vertical con indexador A paralelo a X de la culata:
A=0 para cierres y distribución, A=+90°/−90° para los laterales. El recorrido
se expresa en coordenadas de pieza: entrar en Y desde X=−70, Z=37,2 mm,
cortar hacia X=−533,5 y retirar en Y. La reserva nominal es 2,0 mm;
2,4 mm es el máximo presupuestado al sumar la variación de suministro de
0,4 mm, no el espesor medido en el sólido. Se hacen dos capas por lado,
de hasta 1,2 mm. Antes del indexado, retirar el frente a 500 mm del eje.
La caja reservada al útil conceptual, 700×360 mm y Z=−60…100 mm,
da radio de giro acotado de 205,9 mm y margen de parque de 294,1 mm.
Son cotas de planificación, sin diseño constructivo ni estudio dinámico.

**Tiempo nominal.** Se eligen 3.000 rpm y fz=0,10 mm con cinco filos:
vf=1.500 mm/min. Las cuatro pasadas de 463,5 mm suman **74,16 s de corte**.
Son condiciones de estudio, no recomendaciones transferidas de la 245 ni
datos medidos. Se asignan 40 s a aproximaciones y retornos, 40 s al indexado
0→+90→−90→0, 12 s al cambio de herramienta y 60 s al palpado/control.
Sin duplicar la manipulación compartida con CUL-01.2, CUL-01.3 ocupa
**226,16 s/pieza**. La preparación de lote se conserva separada.
Los factores 0,8–1,5 son sensibilidad de tiempo, no confianza estadística.

El objetivo de inspección conserva planitud 0,05 mm, posición ±0,10 mm y
Ra≤1,6 µm. El control incluye las huellas y la relación con A antes de
transferir. Son requisitos nominales de entrega; cualificar el proceso y
medir piezas reales pertenece a la implantación industrial.

**Alcance del cierre.** Se adopta una definición nominal para alimentar la
simulación de eventos discretos y el dimensionamiento. Se conservan las
operaciones, herramientas, secuencias y controles ya definidos de inferior,
cierres, distribución, guías/cajas, desbarbado, lavado y control final;
CUL-01.3 sustituye el escenario incompatible. No se ejecutan ni se exigen
para este cierre análisis de cargas, rigidez o FEM, diseño constructivo del
útil, homologación de fundición ni cualificación industrial. Los resultados
mecánicos anteriores conservan su propio alcance y no son una lista de
tareas que reabrir.

Los ensayos anteriores de
[cilindros](../data/fabricacion/comprobacion-desahogo-lateral-culata.json),
[disco fino](../data/fabricacion/acceso-junta-lateral-culata.json) y
[cepillado](../data/fabricacion/cepillado-junta-lateral-culata.json)
conservan las configuraciones y sus límites. No se usan para dimensionar:
la combinación Ø76/Ø25 y sus 12 s de desahogo quedan sustituidos por la
interfaz funcional y el recorrido descritos arriba.

```mermaid
flowchart TD
    R[Recepción: identificación y comprobación de preforma] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de culata]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CUL-01: referencias, amarres y mecanizado del cuerpo]
    C --> D[CUL-02: desbarbado, integrado o dedicado]
    D --> W[Espera candidata antes del lavado]
    W --> L[CUL-03: lavado individual, aclarado y secado]
    L --> K[CUL-04: control de liberación e identificación]
    K --> B{¿Conforme y liberada?}
    B -- Sí --> P[Protección y bastidor de producto terminado]
    P --> E[Almacén de terminado y expedición]
    B -- No o pendiente --> N[Retención de calidad junto a detección]
    N --> J[Decisión de calidad: aceptar, recuperar o rechazar]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación]
    J -. Aceptación documentada sin recuperación .-> B
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

Los controles intermedios que se definan dentro de CUL-01 pueden derivar
material a retención antes del lavado; el diagrama no impone esperar al final
para detectar una desviación. El retorno discontinuo representa una posibilidad
sujeta a decisión, sin tasa de recuperación ni autorización automática.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Identificar lote, material, condición de entrega y estado; abastecer solo material liberado | Criterios de aceptación de la preforma, documentación de proveedor y características que se verifican a la recepción |
| CUL-01 · referencias y caras | Plano de unión inferior → caras de cierre superior de CUL-1, con la transferencia de amarre indicada abajo | Reservas nominales, planitud y Ra ≤0,8 µm del inferior en el diseño de estudio. Los cierres tienen planitud y perfil; no se les asigna Ra. La pieza física sigue sin evidencia |
| CUL-01 · bocas y cavidades | Terminar los planos laterales F004/F251 de las ocho bocas de gases CUL-3; conservar las paredes de los conductos. Las cavidades CUL-6 sin función acreditada quedan fuera del mecanizado de entrega | Interfaz de colectores/juntas; Ra ≤1,6 µm con cuota U ≤0,2 µm como criterio de estudio, además de referencias y dimensiones. Identificar los circuitos CUL-6 antes de asignarles mecanizado o ensayo |
| CUL-01 · distribución | Acabar únicamente las catorce caras parciales Ø11 identificadas de CUL-4 | Perfil total 0,03 mm. La tabla no asigna Ra a estas caras. Las superficies parciales no constituyen un apoyo cerrado |
| CUL-01 · fijaciones | Excluir del mecanizado de entrega los contornos sin función acreditada del inventario de CUL-5/CUL-6 | Definir función, unión y dimensiones antes de añadir una operación; un cilindro liso no acredita una rosca |
| CUL-01 · guías y asientos | Después de distribución: alojamiento de guía → caja y fondo anular del mismo eje, para los ocho conjuntos de CUL-E-02 | Ø6/Ø31/Ø35, fondo, coaxialidad y Ra ≤0,8 µm son objetivos de estudio. No se asigna longitud útil de inserción ni un mínimo de pared. El inserto, su ajuste y su retención quedan en el montaje externo. La cara cilíndrica del alojamiento mide 11,424 mm en escape y 11,847 mm en admisión; la de la caja, 5,641 mm y 1,048 mm. Son medidas del sólido en el diseño de estudio, no una longitud de guía. La pieza física sigue fuera; se conserva el exterior Ø12 |
| CUL-02 | Desbarbar las zonas mecanizadas y accesibles, incluidas las bocas y pasos CUL-3/CUL-5/CUL-6 que correspondan, después de producir las rebabas | Acceso, características críticas y comprobación de rebabas, en particular interiores; puede integrarse en mecanizado o lavado si se demuestra compatible, sin crear otra estación por defecto |
| CUL-03 | Tras las operaciones que generen contaminación: lavado individual final → aclarado → secado, incluida la limpieza de pasos y cavidades CUL-3/CUL-5/CUL-6 que exija la entrega | Objetivo de estudio: residuo extraíble ≤5 mg y límites de partícula del diseño. El método, el útil y el equipo no están cualificados. Lavados intermedios solo si el proceso los necesita |
| CUL-04 | Comprobar los requisitos de entrega definidos para las zonas anteriores y la limpieza → identificar y liberar el cuerpo | Los valores de aceptación del cuerpo están en el diseño de estudio. La estanqueidad no forma parte de ellos. La conformidad de una pieza física no se deduce del nominal |
| Salida | Proteger, almacenar por estado y preparar expedición o futura entrega | Conservación, embalaje, identificación y condición de entrega a la etapa externa que instalará asientos y guías |

Una comprobación de estanqueidad no se da por definida por aparecer en una
línea industrial de referencia. Tampoco se añaden mecanizados posteriores
al montaje de asientos y guías dentro de esta planta: esa instalación está
fuera de su frontera y su interfaz de entrega sigue por especificar.
La geometría de entrega de la culata incorpora ocho alojamientos nuevos de
guía y ocho cajas de asiento con fondo anular en CUL-E-02, que conserva
los ocho ejes y cajas de CUL-E-01, revisión geométrica 2.
Los objetivos de inspección del cuerpo se fijan en el diseño de estudio.
El ajuste funcional y la retención de los componentes externos quedan
fuera de este cierre; no se libera una pieza por su geometría CAD nominal.

### Secuencia de CUL-01 y transferencia de referencias

Se obtiene primero el plano de junta inferior para transferirlo como referencia
primaria (A) a los mecanizados posteriores. En el amarre CUL-A, apoyando sobre dicho
plano inferior terminado y orientando mediante topes, se ejecutan sucesivamente
las caras de cierre superiores (CUL-01.2), ambos laterales de escape y admisión
mediante indexado A entre +90° y −90° (CUL-01.3) y las caras de distribución
(CUL-01.4), eliminando reamarres intermedios y compartiendo la manipulación de pieza.
A continuación, se invierte la pieza apoyando sobre las zonas de cierre superior
terminadas (amarre CUL-CIERRES) para mecanizar los ocho conjuntos de guía y caja
de asiento (CUL-01.5).

| Paso | Superficie y precedencia | Amarre y transferencia al paso siguiente | Control que detiene el avance |
| --- | --- | --- | --- |
| 1 · CUL-01.1 | Plano de unión inferior CUL-1 | Sujetar sobre zonas exteriores de fundición en bruto correspondientes a parte superior y laterales, dejando libre el plano inferior (CUL-BRUTO). Transferir al plano inferior obtenido como datum A | Comprobar continuidad de las zonas de apoyo, planitud 0,05 mm y 0,02/100 mm, y Ra ≤0,8 µm, antes de invertir |
| 2 · CUL-01.2 | Caras de cierre superiores CUL-1 | En amarre CUL-A sobre plano inferior terminado, con tope longitudinal y orientación lateral. Planear cierres superiores dejando terminadas las huellas Ø12 mm para el apoyo posterior | Comprobar planitud 0,03 mm y perfil respecto de A 0,05 mm. Comprobar repetibilidad al amarrar |
| 3 · CUL-01.3 | Huellas completas de escape/admisión y referencias B | CUL-A sobre A; tope lateral opuesto y extremo. Plato funcional Ø63, dos capas por lado; A=+90°/−90°. El mismo plato termina el disco de referencia | Planitud 0,05 mm, posición ±0,10 mm y Ra≤1,6 µm; controlar antes de transferir |
| 4 · CUL-01.4 | Catorce caras parciales de distribución CUL-4 | En el mismo amarre CUL-A, fresar caras parciales de distribución dejando libre su acceso superior. Para el paso siguiente, invertir sobre zonas de cierre superior terminadas y transferir la referencia | Comprobar perfil total 0,03 mm. No aceptar un alojamiento cerrado a partir de superficies parciales sin sus cierres |
| 5 · CUL-01.5 | En cada uno de los ocho ejes: alojamiento de guía → caja de asiento y fondo anular | Apoyar en zonas de cierre superior terminadas (CUL-CIERRES), con localización lateral y longitudinal en caras ya utilizadas, dejando libre el acceso desde la parte inferior. Reorientar para cada familia de ejes inclinados. Mantener la localización de cada conjunto al pasar del alojamiento a su caja | Comprobar Ø6,000–6,010, Ø31,000–31,020 o Ø35,000–35,020 mm, coaxialidad diametral 0,030, fondo ±0,03 mm y Ra ≤0,8 µm. Conservar el exterior Ø12 |
| 6 · CUL-01 → CUL-02 | Cierre de CUL-01 → CUL-02 | Descargar sobre apoyos que protejan los planos y alojamientos terminados; mantener identificación de pieza y estado de control | Retener antes del lavado cualquier pieza con resultado dimensional pendiente o no conforme; CUL-02 debe verificar rebabas en aristas, bocas y fondos accesibles antes de pasar a CUL-03 |

El extremo exterior es el tope longitudinal del amarre nominal CUL-A; no es
una superficie nueva que esta ruta mande mecanizar. La orientación no se
apoya en contornos CUL-5/CUL-6 sin función. No se presupone que toda la
envolvente del plano inferior sea apoyable: los contactos evitan cavidades,
bocas y fondos de asiento. La deformación del amarre candidato está en
[rigidez-amarres.md](rigidez-amarres.md): UTIL-CUL-02 no se adopta. Las mallas
existentes no acreditan su deformación y no condicionan este cierre.
El paso del vástago, del portaherramientas y de
la caja en ese montaje de CUL-E-02 está comprobado en el
[diseño de estudio](diseno-fabricacion-estudio.md); no cubre una herramienta
comercial ni el resto de amarres de la ruta. Los controles de la tabla
pueden bloquear la transferencia al amarre siguiente; no esperan a CUL-04
para detectar una desviación.

La ficha candidata del **planeado inferior** parte de PF-CUL-02 con los
apoyos de preforma y entrega el plano inferior para usarlo como A. La consulta
de [ToolGuide](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-2026-10-28.json)
propone CoroMill Dura 1K233-2500-200-NB H10F de Ø25 mm, con mango Weldon,
para desbaste y acabado de un rectángulo envolvente. El centro de la consulta
es un límite de cálculo, y el [VF-4SS](../data/emplazamiento/fuentes/maquinas-candidatas-mecanizado.json)
es un comparador por comprobar. Faltan el portaherramientas completo, las
fuerzas y el barrido para el montaje inicial. La aceptación del plano está en
el diseño de estudio; el tiempo de ToolGuide no incluye la ruta completa.

CUL-01.3 se ejecuta según la [definición lateral adoptada](#culata), con
74,16 s de corte y 226,16 s de residencia nominal. No se suma el desahogo
del escenario anterior.

### Acabado de las ocho cajas con perfilador especial

Se define UT-CUL-P31 para escape y UT-CUL-P35 para admisión: perfiladores
propios de metal duro micrograno, con dos labios opuestos de forma. Cada
perfil termina pared, fondo perpendicular y transiciones R0,080 exterior y
R0,020 interior en el mismo eje que la guía. El diseño y las comprobaciones
están en [perfilador-cajas.json](../data/fabricacion/perfilador-cajas.json);
los conjuntos de [escape](../data/cad/herramientas/perfilador-cajas-31.step) y
[admisión](../data/cad/herramientas/perfilador-cajas-35.step) son modelos
propios exportados de Fusion, no herramientas comerciales.

La preparación elegida usa una fresa de metal duro Ø20, tres labios,
12 mm cortantes, esquina R0,2 y mango Ø20 de 75 mm; es una especificación
funcional de estudio. Por interpolación helicoidal coaxial, con radio de
5,4 mm en escape y 7,4 mm en admisión y paso axial de 1,7 mm por vuelta,
deja Ø30,8/34,8 ±0,02 mm y el fondo 0,270±0,020 mm por delante del
plano final. Se eligen inicialmente 200 m/min y 0,030 mm por diente y se
exige que la fresa admita corte al centro y rampa de al menos 3°. El
portaherramientas de apertura queda dentro de Ø40 en el tramo definido
en los datos, y su giro orbital completo está incluido en la comprobación.

La consulta de contraste en ToolGuide devuelve CoroBore BR20,
BR20-36TC09F-EH25, dos TCGX 09 02 04-AL H10 y adaptador EH-ER32-25-025,
a 220 m/min y 0,4 mm/rev. Se conserva como comparación de catálogo: el
proceso elegido usa fresado circular y el perfilador especial. Las entradas,
el material aproximado de consulta y el paquete GTC del adaptador están en
[la selección de herramientas](../data/fabricacion/seleccion-herramientas-cajas.json).

El perfilador lleva cuerpo de diámetro de filo menos 0,460 mm, cuello y
mango Ø14, salida de 40 mm y portapinzas de estudio Ø21. Los labios tienen
2 mm de ancho tangencial, alivios de 7° y desprendimiento de 10°. El ajuste
objetivo es Ø31,010/35,010 ±0,004 mm; el radio exterior, 0,080±0,004 mm,
y el interior, 0,020±0,002 mm. Con el diámetro interior local objetivo
Ø30/34 ±0,006 mm y U de ancho 0,010 mm, el llano mínimo calculado menos U
es 0,384 mm. La cadena no sustituye medir el perfil continuo ni demostrar
la capacidad de fabricar y medir estos filos.

El cálculo en Fusion comprueba las ocho cajas y los diez contactos del
montaje con una cota superior conservadora del material intermedio. La
envolvente local completa contiene la intersección de esa envolvente con
la preforma; puede añadir material ficticio en huecos existentes. Se
incluyen la esquina R0,2 de apertura y un solape numérico radial de 1 µm
en la unión. Ese volumen no representa arranque real ni sirve para tiempos.
Las
envolventes continuas de giro y avance/retirada no dejan sobremetal ni
cortan fuera de la ventana de estudio; cuerpos no cortantes y contactos
no presentan intersección. El modelo de labios contiene conservadoramente
el material que se retirará para sus alivios. La comprobación cubre los
contactos idealizados existentes; no acredita bridas, anclajes ni un
husillo de máquina que no estén modelados.

Como punto inicial de puesta a punto se eligen 120 m/min y 0,020 mm/rev,
con emulsión filtrada apta para aluminio. Avanzar coaxialmente hasta el
plano de fondo, dar dos vueltas sin avance y retirar con giro. Ajustar en
probeta del mismo material, reserva y amarre hasta cumplir diámetro,
coaxialidad diametral 0,030 mm, fondo ±0,03 mm y Ra ≤0,8 µm; comprobar
además `ancho medido − U ≥0,350 mm` y los máximos guardados de ambos
radios. El montaje de asientos y guías continúa fuera de planta.

El [cálculo preliminar de tiempos de cajas](../data/fabricacion/tiempos-cajas-preliminares.json)
estima el corte helicoidal de apertura y el avance del perfilador para los
ocho ejes. Es una parte candidata del mecanizado, no el ciclo de CUL-01:
faltan, entre otros, aproximaciones, cambios, reorientación y controles.

### Desarrollo preliminar de CUL-02 y CUL-03

En CUL-02 se identifican y eliminan las rebabas de las superficies
mecanizadas, las bocas y los fondos accesibles, protegiendo las referencias y
los alojamientos terminados. Se inspeccionan las aristas y se retira el
residuo generado antes de entregar la pieza a lavado. La elección de una
herramienta y la cobertura de las cavidades interiores requieren identificar
accesos y límites de arista; la inspección visual exterior no acredita el
interior. El proceso puede integrarse en CUL-01 o en el lavado únicamente
si se demuestra compatible con la geometría y el control.

En CUL-03, cargar individualmente sin apoyar sobre superficies críticas;
lavar las superficies y los pasos accesibles, aclarar, drenar y secar antes
de CUL-04. La línea individual es la hipótesis de la planta. EcoCflex 3L es
un comparador, no un equipo seleccionado: faltan la orientación, el útil y
la demostración de limpieza de esta pieza. La extracción, la masa y la
clasificación de partículas se evalúan con los criterios del
[diseño de estudio](diseno-fabricacion-estudio.md); la limpieza de máquina
no sustituye la validación del método de extracción, blanco y recuperación.
La [ocupación preliminar de lavado](../data/fabricacion/ocupacion-lavado-preliminar.json)
distingue la residencia de la pieza de la ocupación específica del recurso y
conserva las hipótesis del ciclo; no incluye formación de lote.

## Tapa de culata

La tapa llega como una pieza de aluminio obtenida por inyección a alta presión,
con material adicional en las superficies que se mecanizan. La ruta amplía
siete taladros pasantes de Ø7 a Ø10 mm y planea las nueve superficies que
forman la junta con la culata. Ambas operaciones se realizan en el mismo
centro de mecanizado. El montaje posterior de tapa y culata no forma parte de esta ruta.

La [ficha de la tapa](definicion-tecnica-piezas.md#ficha-de-tapa-de-culata)
identifica la pieza de entrada y la geometría final. El
[diseño de estudio](diseno-fabricacion-estudio.md) define cómo localizarla y
sujetarla durante el corte. La [consulta de herramientas de la tapa](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json)
conserva las recomendaciones de catálogo y sus límites.

### Material y consulta ToolGuide

- **Material prescrito:** EN 1706 AC-46000-D-F, EN AC-Al Si9Cu3(Fe), inyección a alta presión, estado F.
- **Rótulo en CoroPlus ToolGuide:** `L-2630` bajo `Estándares de materiales → Nacional → UNE`, grupo `N1.3.C.AG`, dureza nominal `80 HB` (alias unívocos en pantalla: `EN AC-46000`, `AlSi9Cu3` y `G-AlSi9Cu3`).
- **Procedencia de las herramientas:** CoroPlus Tool Library es el catálogo
  de conjuntos de herramienta. Se consultaron por separado la fresa de
  planeado y el conjunto de mandrinado. Las referencias elegidas aparecen
  en la tabla de operaciones; tenerlas en el catálogo no acredita por sí
  solo su montaje físico o funcionamiento en la máquina.

### Operaciones y parámetros de corte

Mandrinar es ampliar y terminar un agujero existente mediante una herramienta
de corte. Planear es mecanizar una superficie plana; aquí, las caras de unión
con la culata. La tabla siguiente separa cortes y manipulaciones del amarre.

El puesto de la tapa es un centro de mecanizado universal de 28 kW y
18.000 1/min. Hace tanto el mandrinado como el planeado con el cabezal,
las barras y la fresa ya elegidos; no hay una mandrinadora aparte.
La máquina del mandrinado es una asignación de este estudio, no una
recomendación devuelta por ToolGuide.

1. **Ampliación y mandrinado de los 7 taladros pasantes ($\varnothing 7\text{ mm} \to \varnothing 10\text{ mm}$, profundidad $11,5\text{ mm}$):**
   - ToolGuide no devolvió herramienta. El cierre es CoroBore® 824 XS. El cabezal `C3-R824XS06-016` ajusta 1 mm en radio. La barra `CXS-06-06 030TC05` tiene mango de 6 mm, $D_\min = 6\text{ mm}$ y anchura funcional 3 mm, así que corta de $\varnothing 6\text{ mm}$ a $\varnothing 8\text{ mm}$. La barra `CXS-06-08 030TC05` tiene el mismo mango y $D_\min = 8\text{ mm}$, y con el mismo ajuste llega a $\varnothing 10\text{ mm}$. El asiento admite `TCEX 05 01 01L-F`; esa plaquita no existe en H10. Se usa `TCEX 05 01 01L-F 1125`.
   - La ficha de la 1125 publica, para el grupo que muestra, $a_p = 0,05\text{–}0,80\text{ mm}$, $f_n = 0,05\text{ mm/rev}$ y $v_c = 200\text{ m/min}$. Con $a_p \le 0,80\text{ mm}$ hacen falta tres pasadas: $\varnothing 7 \to 8\text{ mm}$ ($0,50\text{ mm}$), $\varnothing 8 \to 9,6\text{ mm}$ ($0,80\text{ mm}$) y $\varnothing 9,6 \to 10\text{ mm}$ ($0,20\text{ mm}$). La longitud de corte es 12,5 mm. Los siete taladros de cada pasada suman 13,20 s, 15,83 s y 16,49 s. El cambio de barra y el segundo ajuste del cabezal usan los mismos 30 s de manipulación. ToolGuide no devolvió máquina.

2. **Planeado de la junta sobre las 9 caras coplanarias (sobreespesor $1,5\text{ mm}$):**
   - El metal a mecanizar sobre las 9 caras suma un área de $47.050,75\text{ mm}^2$, lo que representa un volumen de corte efectivo de:
     $$V = 47.050,75\text{ mm}^2 \times 1,5\text{ mm} = 70.576,1\text{ mm}^3 = 70,576\text{ cm}^3$$
   - Con la tasa de arranque de viruta $Q = 1.270\text{ cm}^3\text{/min}$ ($21,167\text{ cm}^3\text{/s}$) obtenida en ToolGuide para la fresa **CoroMill® 245 `R245-160Q40-12H`** con 16 plaquitas **`R245-12 T3 E-AL H10`** ($v_c = 830\text{ m/min}$, $v_f = 6.260\text{ mm/min}$, centro de mecanizado universal 28 kW, 18000 1/min), la **residencia de corte del metal es $3,33\text{ s}$** ($70,576 / 21,167 = 3,334\text{ s}$). Los $9,344\text{ s}$ corresponden al hueco del rectángulo envolvente ($566,9 \times 270\text{ mm}$) recorrido a avance de trabajo ($6.260\text{ mm/min}$), no al aire entre caras. *(Segunda recomendación de contraste: CoroMill® 200 `RA200-114R38-13M` con 10 plaquitas `RCKT 13 04 00-WM H10F`).*
   - La pasada es única, de $1,5\text{ mm}$. El disco del apriete de $7.500\text{ N}$ mide $\varnothing 12\text{ mm}$ ($113\text{ mm}^2$). A la misma tasa, esa huella son $0,008\text{ s}$ y el resto de las nueve caras, $3,326\text{ s}$. El traslado de ese apriete ocupa $30\text{ s}$. Cada manipulación manual de amarre de esta ruta usa ese mismo tiempo de estudio.

### Ruta de fabricación de la tapa de culata

| Fase / Op. | Operación | Referencia y amarre | Herramienta | Plaquita | Máquina | Condiciones de corte | Residencia (s) |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | Amarre | A, tres contactos en el plano de entrada; B, dos contactos en la cara de normal exterior −X; C, un contacto. Tres aprietes de 2.500 N sobre la junta | — | — | — | Manual, 30 s por manipulación | 30,0 |
| 2 | Mandrinado $\varnothing 7 \to 8\text{ mm}$, siete taladros | A, B y C. Los tres aprietes de 2.500 N siguen puestos | `C3-R824XS06-016` + `CXS-06-06 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,50\text{ mm}$ | 13,20 |
| 3 | Cambio a la barra de $\varnothing 8\text{ mm}$ | Mismo amarre | `CXS-06-08 030TC05` en el mismo cabezal | La misma plaquita | — | Manual, 30 s | 30,0 |
| 4 | Mandrinado $\varnothing 8 \to 9,6\text{ mm}$, siete taladros | Mismo amarre | `C3-R824XS06-016` + `CXS-06-08 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,80\text{ mm}$ | 15,83 |
| 5 | Ajuste del cabezal a $\varnothing 10\text{ mm}$ | Mismo amarre | El mismo | La misma plaquita | — | Manual, 30 s | 30,0 |
| 6 | Mandrinado $\varnothing 9,6 \to 10\text{ mm}$, siete taladros | Mismo amarre | `C3-R824XS06-016` + `CXS-06-08 030TC05` | `TCEX 05 01 01L-F 1125` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 200\text{ m/min}$, $f_n = 0,05\text{ mm/rev}$, $a_p = 0,20\text{ mm}$ | 16,49 |
| 7 | Retirar los tres aprietes y poner el de 7.500 N en la posición 1 | $(−114,100; −39,250; 86,950)\text{ mm}$. A, B y C se mantienen | — | — | — | Manual, 30 s | 30,0 |
| 8 | Planeado de la junta fuera del disco de la posición 1 | Pasada única de 1,5 mm. La segunda recomendación es CoroMill® 200 `RA200-114R38-13M` | CoroMill® 245 `R245-160Q40-12H` | `R245-12 T3 E-AL H10`. Segunda: `RCKT 13 04 00-WM H10F` | Centro de mecanizado universal 28 kW, 18 000 1/min | $v_c = 830\text{ m/min}$, $n = 1.620\text{ rpm}$, $f_z = 0,242\text{ mm}$, $v_f = 6.260\text{ mm/min}$, $a_e = 135\text{ mm}$ | 3,32 |
| 9 | Traslado del apriete de 7.500 N a la posición 2 | $(−9,700; −33,650; 86,163)\text{ mm}$. A, B y C se mantienen | — | — | — | Manual, 30 s | 30,0 |
| 10 | Planeado de la huella $\varnothing 12\text{ mm}$ de la posición 1 | Misma pasada de 1,5 mm. Huella $113\text{ mm}^2$ | CoroMill® 245 `R245-160Q40-12H` | `R245-12 T3 E-AL H10` | Centro de mecanizado universal 28 kW, 18 000 1/min | Las de la fila 8 | 0,01 |
| 11 | Desamarre y descarga | Se retiran los aprietes | — | — | — | Manual, 30 s | 30,0 |

$$\sum = 30 + 13,20 + 30 + 15,83 + 30 + 16,49 + 30 + 3,32 + 30 + 0,01 + 30 = \mathbf{228,85\text{ s}}$$

## Cigüeñal

```mermaid
flowchart TD
    R[Recepción: identificación de forjado y condición +QT] --> A{¿Entrada liberada?}
    A -- Sí --> S[Almacén de preformas de cigüeñal]
    A -- No o pendiente --> Q[Retención de recepción]
    Q -. Solo tras aceptación .-> S
    S --> C[CIG-01: referencias, centrado y extremos]
    C --> M[CIG-02: mecanizado; cuatro redes rectas sujetas a aceptación funcional]
    M --> D[Desbarbado local; limpieza previa si procede]
    D --> I[CIG-03: inducción localizada y temple; refrigeración y controles]
    I --> H{¿Apto para acabado?}
    H -- Sí --> G[CIG-04: rectificado final y control pertinente]
    G --> B[CIG-05: medida de desequilibrio y corrección autorizada]
    B --> F[Espera candidata de formación de lote]
    F --> L[CIG-06: lavado por lotes, aclarado y secado]
    L --> K[CIG-07: control de liberación e identificación]
    K --> V{¿Conforme y liberado?}
    V -- Sí --> P[Protección, bastidor, almacén de terminado y expedición]
    H -- No o pendiente --> N[Retención de calidad]
    V -- No o pendiente --> N
    N --> J[Decisión de calidad y destino autorizado]
    J -. Recuperación no adoptada .-> U[Sin ruta de reparación ni catálogo de defectos]
    J -. Aceptación documentada .-> T[Continuación por el punto habilitado de la ruta]
    J -. Rechazo .-> X[Segregación y destino autorizado]
```

No hay punto de reincorporación adoptado. Una pieza retenida se queda retenida; no vuelve por una ruta de reparación. Los controles intermedios
de CIG-01, CIG-02, CIG-04 y CIG-05 pueden detener el avance sin esperar al final.
El diagrama omite esas derivaciones intermedias para facilitar su lectura.

| Bloque o interfaz | Operaciones candidatas y precedencia | Control o dato pendiente |
| --- | --- | --- |
| Recepción y preformas | Comprobar identidad, condición +QT y documentación del forjado; liberar antes de abastecer | El objetivo de compra, las variaciones y el procedimiento están en el suministro de preformas. No hay lote, certificados ni piezas. No se adopta un catálogo de defectos |
| CIG-01 | Preparar cara y referencia cilíndrica en el extremo de brida → invertir y preparar el extremo opuesto → comprobar su relación antes de utilizarlas | La tabla de aceptación no asigna Ra ni tolerancia de extremos. No se añaden centros al modelo. La pieza física sigue sin evidencia |
| CIG-02 · muñones | Mecanizado previo de apoyos CIG-1 → muñequillas CIG-2 → reservar el acabado posterior a inducción | Reserva de rectificado 0,30±0,05 mm. Diámetros, forma, excentricidad, fase y Ra ≤0,20 µm están en el diseño de estudio. La trayectoria CAM no es un objetivo de este cierre |
| CIG-02 · brida y extremo | Mecanizar las caras y diámetros de brida y extremo CIG-3/CIG-4 y las fijaciones que defina la interfaz | Centrados, uniones, función y tolerancias de fijaciones, orden y control; no se infiere una rosca de los agujeros existentes |
| CIG-02 · contorno | Conservar las superficies autorizadas del contorno forjado de brazos y contrapesos CIG-6; mecanizar solo donde la entrega lo requiera | Plano de forja y de entrega, radios, integridad y superficies que permanecen de forja; no se presupone mecanizar todo el contorno |
| CIG-02 · conductos | Taladrar dos tramos ciegos intersectantes por cada una de las cuatro parejas CIG-5 según P-CIG-5-C de estudio → desbarbar y limpiar las intersecciones y bocas | Ø4,95–5,05, punta 140°, fondos y envolventes del estudio. La tabla no asigna Ra a estos taladros. La distancia del nudo a la cara más próxima es medida del sólido: 10,00 mm en las redes 1, 2 y 4 y 2,00 mm en la red 3. No es espesor mínimo. Hidráulica, cojinetes y fatiga no se deducen de esa cifra. Sin acceso auxiliar ni tapón |
| CIG-02 · desbarbado | Eliminar las rebabas accesibles generadas por los mecanizados y, si procede, limpiar antes de inducción | Acceso, condición superficial previa, método y comprobación; el desbarbado y la limpieza interior de conductos dependen de su geometría aprobada |
| CIG-03 | Tras el mecanizado previo: inducción y temple localizados en apoyos y muñequillas CIG-1/CIG-2 → refrigeración y controles asociados → autorización para acabado | Objetivo de estudio: 54–58 HRC y d450 final ≥2,0 mm. La receta, el equipo, el revenido y el ensayo no se cualifican y no quedan como diseño abierto |
| CIG-04 | Tras la autorización de CIG-03, rectificar los apoyos y muñequillas CIG-1/CIG-2 → controlar el resultado y la capa residual | Objetivo de muñones y reserva 0,30±0,05 mm; d450 final ≥2,0 mm después del acabado. No se añaden enderezado ni superacabado |
| CIG-05 | Medir desequilibrio del conjunto definido → corregir solo en zonas y límites permitidos de CIG-6 → volver a verificar cuando haya corrección | Hipótesis de estudio: rotor rígido, G = 2,5 mm/s a 6.000 min⁻¹. La corrección de desequilibrio no es una recuperación de calidad |
| CIG-06 | Después de las operaciones que generen contaminación: agrupar piezas → lavado final por lotes, incluidos los conductos CIG-5 aprobados → aclarar → secar → descargar hacia control | Objetivo de estudio: residuo extraíble ≤1 mg y límites de partícula del diseño. El método y la unidad de carga no están cualificados. No confundir espera de lote con duración del lavado |
| CIG-07 | Verificar los requisitos de entrega definidos para las zonas anteriores y la limpieza → identificar y liberar | Los valores de aceptación están en el diseño de estudio. No se repiten los controles de inducción o rectificado ya integrados. La pieza física sigue sin evidencia |
| Salida | Proteger, colocar en bastidor, almacenar por estado y preparar expedición | Conservación, embalaje, identificación y condición de entrega acordada |

El [avance axial ideal de los nueve muñones](../data/fabricacion/tiempos-munones-previos-ideales.json)
aplica las condiciones de dos consultas representativas a las longitudes de
las zonas, con una pasada y el estado premecanizado supuesto para cada familia.
No demuestra que ese estado exista ni incluye las entradas radiales, cambios
de amarre o posicionamiento excéntrico; no es un ciclo de mecanizado.
La [estimación tangencial preliminar del torneado](../data/fabricacion/cargas-torneado-ciguenal-preliminares.json)
incluye la excentricidad en el momento y explora el ángulo de desprendimiento.
Usa como referencia una resistencia específica de una categoría nominal de
330 HB, fuera de la ventana hipotética de compra: no es una propiedad del lote
ni una cota de fuerza. Ese antecedente no contiene las otras componentes,
los picos ni la definición del montaje; no sustituye los casos y comprobaciones
posteriores enlazados en [CIG-02M](#desarrollo-pendiente-del-montaje-excéntrico-cig-02m).

El lavado final se propone después de la corrección de equilibrado para no
considerar limpia una pieza sobre la que aún se retira material. Debe
comprobarse que la condición previa permita medir y corregir; si exige una
limpieza intermedia, esta tendrá su propia función y no sustituirá sin
justificación el lavado final. No se adopta como universal la secuencia
completa de un fabricante.

La [revisión geométrica 2](preformas-fabricabilidad.md#revisión-geométrica-2-del-cigüeñal)
define la sustitución nominal de las comunicaciones. El
[diseño P-CIG-5-C](diseno-fabricacion-estudio.md#comunicaciones-y-acceso-de-herramientas)
añade puntas, tolerancias y comprobación de acceso con portaherramientas;
desplaza tres nudos conservando parejas y puntos de boca. El CAD no
establece caudal, fatiga ni limpieza de una pieza real.

### Secuencia de CIG-01/CIG-02 y controles posteriores

Se propone referenciar el proceso por superficies de los extremos y
transferir después el centrado a los apoyos principales mecanizados.
La referencia angular se obtiene de la posición de una muñequilla respecto
al eje principal, no de una marca o chavetero que no estén definidos.

| Paso | Superficie y precedencia | Amarre candidato y transferencia | Control que detiene el avance |
| --- | --- | --- | --- |
| 1 · CIG-01 | Cara axial y diámetro exterior del extremo de brida CIG-3 → cara y diámetro del extremo opuesto CIG-4 | Primera sujeción sobre zonas del forjado correspondientes a CIG-1, con orientación por un brazo, pendiente del plano de forja. Preparar la referencia de brida, invertir y sujetar sobre su cilindro y cara para preparar el extremo opuesto. No se presuponen centros de torno | Comprobar forma y relación entre cilindros de referencia, posición de las caras axiales y repetibilidad al invertir. No usar una referencia sin control previo |
| 2 · CIG-02 | Mecanizado previo de los cinco apoyos CIG-1 → las cuatro muñequillas CIG-2 | Centrar y sujetar por las referencias preparadas de los extremos; apoyar adicionalmente donde se justifique para limitar flexión. Para muñequillas, conservar el eje principal y orientar por la posición excéntrica; no confundir su eje con el de los apoyos | Comprobar forma y alineación de apoyos; excentricidad 44±0,02 mm, fase ±0,05° y posición axial. La reserva de rectificado es 0,30±0,05 mm |
| 3 · CIG-02 | Completar caras y diámetros de brida y extremo CIG-3/CIG-4 tras los muñones | Recentrar sobre apoyos principales ya mecanizados, con referencia axial en una cara de extremo; cambiar la sujeción para liberar cada extremo. Verificar la transferencia desde las referencias iniciales antes de retirar material en ellas | Comprobar relación de caras y diámetros de los extremos con el eje de apoyos y las cotas axiales. Las fijaciones solo se mecanizan cuando su interfaz esté definida; no se deducen roscas |
| 4 · CIG-02 | Redes 1 → 2 → 3 → 4 de CIG-5; en cada red: taladro ciego desde apoyo → taladro ciego desde muñequilla | Sujetar sobre apoyos principales fuera de las bocas, localizar axialmente en la cara de brida y fijar la fase por una muñequilla. Reorientar para cada eje de taladrado sin perder esas referencias; los dos tramos parten de sus bocas funcionales | Comprobar Ø4,95–5,05 mm, entrada, dirección, profundidad y comunicación. La tabla no asigna Ra. El fondo real exige nueva comprobación si cambia respecto del modelo |
| 5 · CIG-02 | Tras completar los dos taladros de cada pareja: desbarbar su intersección y ambas bocas → completar desbarbado del resto de zonas mecanizadas | Conservar acceso por las dos bocas funcionales mediante apoyo y orientación en las referencias anteriores. No añadir acceso auxiliar ni tapón. La orientación de manipulación no acredita un método de desbarbado interior | Comprobar aristas e intersección y retirada de residuos con un método verificable aún por validar. Si no puede comprobarse el interior, retener antes de inducción; una comunicación abierta no demuestra ausencia de rebabas |
| 6 · CIG-03 | Tras liberar el mecanizado previo y la condición de limpieza: inducción localizada → temple, refrigeración y controles → autorización para rectificar | Proponer centrado por apoyos y localización axial por cara de extremo, dejando libres las zonas que deban tratarse mediante cambios de apoyo. El útil de inducción no está cualificado | Comprobar 54–58 HRC y dejar capa para un d450 final ≥2,0 mm tras la reserva de 0,30±0,05 mm. La receta y el ensayo no se cualifican. Retener si el resultado impide el acabado |
| 7 · CIG-04 | Rectificado de apoyos y muñequillas autorizado tras CIG-03 | Retomar las referencias de extremos verificadas después del tratamiento; cambiar apoyos para acceder a cada superficie conservando el eje y la fase. No se presupone rectificado entre centros | Comprobar diámetros, forma, posición, Ra ≤0,20 µm y d450 final ≥2,0 mm. Retener antes de equilibrar si el resultado no está aceptado |
| 8 · CIG-05 | Medida de desequilibrio → corrección autorizada en CIG-6 → nueva medida cuando se retire material | Apoyar sobre los apoyos rectificados autorizados y localizar axialmente sin dañarlos; sujeción y conjunto de medida pendientes. Mantener identificación y referencia angular para la corrección | Comprobar desequilibrio residual y respeto de zonas y límites de retirada; no pasar a formación de lote con corrección o comprobación pendientes |
| 9 · CIG-06/CIG-07 | Formación de lote → lavado, aclarado y secado → control final y liberación | Cargar con apoyos que protejan muñones y permitan acceso de limpieza y drenaje de CIG-5. La unidad de carga no está cualificada | Comprobar el objetivo de limpieza del estudio, residuo ≤1 mg y límites de partícula, además del secado y la identificación. No se repiten los controles ya integrados |

La elección de taladrar primero desde el apoyo es una convención de proceso,
no una necesidad demostrada por la geometría. El segundo taladro crea la
intersección y por eso su desbarbado se sitúa después de ambos. Las redes
son independientes: su numeración organiza el recorrido, sin imponer un
amarre nuevo por red. Los contactos de sujeción no deben ocupar las bocas
ni las zonas en corte, tratamiento o medida. El contorno CIG-6 autorizado
se conserva, salvo las correcciones de equilibrio que lleguen a aprobarse.

Estos controles son puntos de parada dentro de los bloques existentes.
No añaden una espera física ni un retorno distinto de los ya previstos en
la distribución; su ubicación y capacidad siguen pendientes.

### Comprobación continua de las cuatro redes

La [comprobación de caras finitas y comunicación](../data/fabricacion/conductos-y-equilibrado-nominal.json)
completa los treinta casos discretos anteriores sobre una copia identificada
de P-CIG-5-C en F3D. Incluye Ø4,95–5,05 mm, entrada 0,05 mm, recentrado
adicional 0,10 mm, dirección 0,1°, profundidad 0,20 mm y punta de 140°.
El cilindro que contiene todas esas perturbaciones amplía también sus
tapas en 0,155407 mm; no se limita a aumentar su radio.

En cada una de las ocho bocas, la envolvente intersecta exclusivamente la
entrada exterior prevista y paredes o conos de la misma red. La
clasificación compara ejes, radios, semiángulos y tramo exterior de las
caras BRep; no traslada índices desde otra importación. Cada pareja
contiene además una esfera común positiva bajo las tolerancias, con radio
mínimo de aproximadamente 2,193 mm, o 2,209 mm en la red 3. Quedan
comprobadas la comunicación y la ausencia de otras salidas en ese CAD
final nominal para el intervalo considerado y una punta de 140° nominales.
No se ha especificado una tolerancia para el ángulo de punta. El usuario ha
aceptado limitar el criterio del ligamento a la ausencia geométrica de salidas
adicionales, informando distancia mínima e incertidumbre, sin asignarle un
espesor resistente ni evaluar el servicio. Esa distancia y su incertidumbre
siguen pendientes.
Una [comprobación de sensibilidad en Fusion](../data/fabricacion/envolvente-punta-120-fusion.json)
usa un cilindro exterior que contiene una punta cónica ideal de ángulo
incluido no menor de 120°, como hipótesis de estudio y no como especificación
de la broca. En el sólido final sus ocho envolventes solo intersectan caras
clasificadas como entrada prevista o conductos de la misma red. Cada envolvente
queda separada de los bordes exteriores de su cara de entrada; el margen
mínimo registrado es 7,744 mm. La distancia mínima a las caras que no
intersecta es al menos 1,381 mm; incluye caras de la propia red y no es un
espesor resistente. Son resultados del CAD nominal con la envolvente indicada:
no se han cuantificado el error numérico de Fusion ni la variación de la
superficie exterior. La prueba no acredita resistencia del ligamento.

Esta conclusión no calcula pared mínima, caudal o fatiga, ni reconstruye
el estado previo real de taladrado. La cualificación del proceso conserva
la comprobación de entradas y fondos desde las referencias mecanizadas y
el control interior posterior. El desbarbado, la inspección y la evacuación
se especifican a continuación; no se pide al usuario una geometría nueva
para definirlos.

El [cálculo preliminar de taladrado](../data/fabricacion/tiempos-taladros-ciguenal-preliminares.json)
estima únicamente el avance ideal de las ocho bocas, trasladando como hipótesis
el avance de la consulta representativa de ToolGuide. No incluye indexado,
aproximación, evacuación de viruta ni controles y no constituye el ciclo de
CIG-02. La herramienta consultada figura en retirada de catálogo.
La misma consulta aporta fuerza de avance y par; su [proyección en los ocho
ejes](../data/fabricacion/cargas-taladrado-candidatas.json) prepara los casos
mecánicos sin ejecutar reacciones. Aún faltan picos, cargas laterales y
sensibilidad a la condición y desgaste de herramienta.
Tool Library permitió formar el conjunto de la broca con el portaherramientas
930-V40-S-06-068 y exportar su paquete GTC. En [Fusion](../data/fabricacion/acceso-conjunto-corodrill-861-fusion.json)
se comprobó una cota cilíndrica del barrido coaxial de mango y portaherramientas
frente a la preforma nominal en las ocho bocas. No cubre husillo, amarre,
reorientación ni variaciones; tampoco demuestra transferencia automática del
complemento. La broca figura en retirada de catálogo.

### Desarrollo preliminar de desbarbado y CIG-03 a CIG-06

Las propuestas, sus hipótesis, los recursos funcionales y los cálculos están
registrados en [soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json).
Son condiciones iniciales de ingeniería para el estudio; los resultados
físicos, la capacidad de proceso y los tiempos de producción no son medidas.

| Operación | Solución de estudio y control |
| --- | --- |
| CIG-02 · desbarbado | Cuchilla radial especial UT-CIG-DEB-01, desde ambas bocas, con la condición pedida de 40 N constantes en el muelle, corte al retroceder, volumen recogido, filtro, silueta y aire con testigo seco. Esa fuerza no es el contacto medido. Una rebaba adherida fuera de la silueta no queda detectada. Las probetas de 75,342°, 83,509° y 87,441° se seccionan al preparar la cuchilla. Los píxeles de 0,15 mm son muestreo geométrico si hay contraste. El ciclo calculado no acredita que esas comprobaciones se hayan ejecutado. |
| CIG-03 · inducción | Media caña por familia, giro a 60 rpm sobre el muñón tratado y temple de polímero en agua antes de 0,5 s. La hipótesis de baño sale de un cigüeñal de ejemplo en 42CrMo: PAG al 5–10 % y presión de ducha 0,45±0,05 MPa. Esa tabla no publica temperatura de baño ni caudal volumétrico. El cálculo es una pared plana a 10 kHz, 3,587 MW/m² y 13,102 s: profundidad austenizada 3,202 mm. No cubre acuerdo, boca ni muñón vecino, y no predice HRC ni d450. Los 17 acuerdos del sólido de estudio miden 1,500 mm. El cigüeñal de estudio es de coche. BAZ-2 y FAST-NG, leídas el 2026-11-04, publican longitud hasta 0,7 m y masa hasta 30 kg: la masa cabe y la caja de 726,7 mm no. Esas páginas no publican giro. La FLEX 1.5 queda descartada: su página de producto la presenta para camión, autobús y agricultura, y este cigüeñal es de coche. Ninguna ficha queda seleccionada. GH publica unos 10 kHz y 100–400 kW instalados, sin envolvente completa. ROCHO QZCH150 publica 150 kW, 1500 mm, giro 50–400 mm y 300 kg, sin frecuencia, y 50–55 HRC no sustituye 54–58 HRC. La potencia de zona no es la potencia del convertidor. La búsqueda fue ordinaria, sin Exa. Una comparación de 2024 sobre polímero en 42CrMo4 no se abrió. THERMISOL QH18 del artículo de 34CrNi3MoA es aceite y no se adopta. El catálogo GlobalSpec del SMS Elotherm G-KWH no se abrió y no se copian sus cifras. Caer en 54–58 HRC no omite el revenido. La permanencia de ejemplo es de al menos 3.600 s a temperatura, dentro de 150–180 °C en aire. R conserva sus cinco tramos; el [dimensionamiento térmico](#datos-del-baño-y-del-horno) calcula un R de estudio con condiciones explícitas. La probeta física no se ejecuta. |
| CIG-04 · rectificado | Muela CBN vitrificada Ø650 mm, 45 m/s y avance inicial 0,004 mm/rev, sin invadir el acuerdo. El cálculo térmico es preliminar. La definición de aceptación incluye ataque metalográfico y el perfil de dureza; este trabajo no ejecuta esa probeta. |
| CIG-05 · equilibrado | Medir dos planos y corregir dentro de las zonas comprobadas. Para el CAD nominal, la [corrección elegida](../data/fabricacion/equilibrado-estudio.json) emplea un bolsillo de fondo plano en el primer plano y tres en el segundo. El residual calculado no sustituye la medición física; comprobar geometría ante cambios de corrección y medir de nuevo. |
| CIG-06 · lavado | Lote de seis cigüeñales con distribución y drenaje definidos por el estudio; el cálculo inicial de 202 s incluye carga y secado. La cesta PowerJet 960 publica cabida dimensional, pero no la carga ni ese ciclo para esta pieza. El caudal efectivo por cada red y la limpieza son requisitos del sistema, no resultados ensayados. |

Las referencias de equipo y sus límites están en
[producción preliminar](../data/emplazamiento/produccion-preliminar.json).
En las [soluciones de procesos posteriores](../data/fabricacion/soluciones-procesos-posteriores.json)
el talón de UT-CIG-DEB-01 se pide a 40 N constantes en 0,275 mm de
retracción. Guía, rozamiento y apoyo no están definidos, así que esa cifra
no es la fuerza de contacto. El calibre y la probeta juzgarán pared y filo.
La medición nominal del 2026-11-04 deja la semiextensión
máxima de arista en 3,238 mm, cubierta por los 4,2 mm pasados el nudo. Esa
misma carrera cubre la semiextensión analítica en Ø4,95 mm y en Ø5,05 mm; el
sólido medido sigue siendo el nominal. El cono de 0,910 mm vale solo para el
apoyo de la red 1. Las ocho bocas dan 0 mm de curva oculta en la muestra, y
eso no prueba la detección. La parada sigue retenida hasta la probeta, el
volumen recogido y el testigo seco.
Estas estimaciones no habilitan por sí solas la producción ni garantizan una
pieza conforme.
## Fichas de operación y escenario de ruta completa

La propuesta concreta está desglosada por los pasos de las secuencias anteriores,
sin añadir otra ruta. Las [entradas de operación](../data/fabricacion/operaciones-estudio.json)
reúnen herramienta, portaherramientas, condiciones, máquina funcional o
comparador, caso de amarre, componentes de tiempo y limitaciones por fila.
Los [tiempos calculados](../data/fabricacion/tiempos-ruta-estudio.json) conservan
el desglose y la ocupación por recurso. Son escenarios académicos condicionados,
no condiciones adoptadas para fabricar o simular la planta. Los requisitos,
materiales y tratamientos permanecen en el diseño de estudio.

La revisión mediante MCP Fusion confirmó un cuerpo por cada uno de los cuatro
F3D de la base de operaciones: PF-CUL-02, CUL-E-02 revisión 1 de estudio,
PF-CIG-02 y P-CIG-5-C revisión 1 de estudio. Sus nombres, caras y volúmenes
coinciden con las firmas guardadas; las importaciones temporales se cerraron
sin guardar. Las firmas de esta comprobación están en las entradas enlazadas.
No se repiten los barridos y contactos que ya bastan para la decisión.

Se reutilizan los resultados guardados de ToolGuide. La página de material
y My Workspace resultaron accesibles en T3, sin una recomendación nueva.
Tool Library mostró EH-ER32-25-025 como adaptador ER–EH de Sandvik,
estado Released; sigue siendo comparador de la apertura descartada, no el
portaherramientas del perfilador especial. La accesibilidad del catálogo
no acredita transferencia a Fusion. Los conjuntos de torneado se definen
manualmente por mango, salida y bloque de torreta en las entradas.

### Culata: propuesta y puntos de parada

| Paso de la secuencia | Herramienta y recurso propuestos | Caso | Proceso / residencia nominal (s) |
| --- | --- | --- | --- |
| Recepción CUL-R | Durómetro y control del suministro; puesto de recepción | MAN-CUL | 120 / 210 |
| 1 · CUL-01.1 | CoroMill Dura Ø25 H10F, Weldon Ø25; centro BT40, VF-4SS como comparador | CUL-BRUTO | 178,7 / 410,7 |
| 2 · CUL-01.2 | CoroMill 245 Ø125 y Ø76 con árboles correspondientes; fresa Ø10 para despeje local | CUL-A | 32,7 / 276,7 |
| 3 · CUL-01.3 | Plato funcional Ø63, huellas de junta y B; indexador A | CUL-A | 74,2 / 226,2 |
| 4 · CUL-01.4 | Fresa esférica funcional Ø5, interpolación de las catorce superficies parciales | CUL-A | 395,8 / 587,8 |
| 5 · CUL-01.5G | Broca Ø5,8 y escariador especial Ø6,005 en pinza de precisión | CUL-CIERRES | 114,1 / 560,1 |
| 5 · CUL-01.5C | Apertura Ø20 y perfiladores UT-CUL-P31/P35 en sus pinzas definidas | CUL-CIERRES | 117,4 / 473,4 |
| 6 · CUL-02 | Rascador, fresa rotativa Ø3 y cepillo sin abrasivo desprendible; banco | MAN-CUL | 120 / 280 |
| CUL-03 | Cámara funcional individual, colector y apoyos laterales | MAN-CUL | 170 / 170 |
| CUL-04 y salida | Metrología, extracción de limpieza, identificación y bastidor | MAN-CUL | 0 / 660 |

«Proceso» es el corte o la acción principal; en control final, el tiempo está
en la componente control, por eso proceso es cero. Residencia añade
aproximación/indexado, cambios, manipulación y control según las entradas.
Las guías y cajas se terminan por conjunto en la misma referencia; las filas
5G/5C agregan ocho ejes y no ordenan hacer primero todas las guías.

La transferencia conserva A inferior, B lateral y C extremo hasta invertir
sobre cierres. Antes de esa inversión se terminan las huellas y se retira
la reserva local que invade las seis zapatas; el
[intermedio medido](../data/fabricacion/cierre-geometria-proceso.json#/intencion_2)
conserva las seis huellas completas y deja libres sus zapatas. Los apoyos regulables
del primer amarre corresponden a zonas de la parte superior en bruto:
no se les asigna la altura final de los cierres. Comprobar contacto real,
repetibilidad y acceso de bridas antes de cortar. CUL-5/CUL-6 siguen excluidas
del mecanizado por función no acreditada; permanecen en limpieza y control.

Los [laterales adoptados](#culata) usan las huellas funcionales completas,
la preforma PF-CUL-J y una sola herramienta de planeado; los tiempos de
la tabla se calculan con esa definición.

En guías, el escariador especial y su recepción sustituyen la falsa equivalencia
entre una broca nominal Ø6 y una guía conforme. El diámetro nominal elegido
centra la ventana, pero exige salto, herramienta y pieza medidos. La estrategia
de cajas y su perfilador conserva las comprobaciones continuas existentes y
sus límites; no se vuelve a adoptar CoroBore de radio incompatible.

### Cigüeñal: propuesta y puntos de parada

| Paso de la secuencia | Herramienta y recurso propuestos | Caso | Proceso / residencia nominal (s) |
| --- | --- | --- | --- |
| Recepción CIG-R | Durómetro, documentación +QT y metrología de recepción | MAN-CIG | 120 / 210 |
| 1 · CIG-01 | SDJCR 2020K 07 y DCMT PM 4335; torno de extremos con mordazas blandas | CIG-EXT | 161,9 / 465,9 |
| 2 · CIG-02A | DSDNN 2020K 12 y SNMG PR 4425; doble plato y lunetas | CIG-TOR | 105,1 / 457,1 |
| 2 · CIG-02M | SDJCR 1212K 07-S y DCMT 07 02 04-PM 4335; doble plato excéntrico a 240 rpm, solo hasta Ø60,6 mm | CIG-EXC | 4773,8 / 5973,8 |
| 3 · CIG-02E | Conjunto DCMT, inversión sobre apoyos premecanizados | CIG-EXT | 121,4 / 425,4 |
| 4 · CIG-02T | CoroDrill 861 Ø5 y 930-V40-S-06-068; centro indexable con refrigeración interior | CIG-TAL | 39,8 / 461,8 |
| 5 · CIG-02D | UT-CIG-DEB-01, piloto corto, óptica funcional, purga, filtro y aire seco; banco de conductos | CIG-DEB | 610,1 / 1014,1 |
| 6 · CIG-03 | Inductores por familia, fuente y giro funcionales de la receta preliminar | CIG-TERM | 567,9 / 807,9 + R |
| 7 · CIG-04 | CBN Ø650, 45 m/s; rectificadora orbital y lunetas, sin centros añadidos | CIG-RECT | 611,5 / 971,5 |
| 8 · CIG-05 | Equilibradora funcional y fresa Ø10 para cuatro bolsillos nominales; nueva medida | CIG-EQ | 207,3 / 499,3 |
| 9 · CIG-06 | Cesta funcional de seis; PowerJet 960 comparador dimensional | MAN-CIG | 202 / 202 por lote |
| 9 · CIG-07 y salida | Metrología final, extracción, identificación y protección | MAN-CIG | 0 / 540 |

El torno ST-30LY es comparador para extremos, sin atribuirle la capacidad de
mecanizar muñequillas excéntricas. Esas muñequillas quedan en un solo torno
excéntrico, de doble plato sincronizado y desplazado 44 mm, contrapesado.
La [envolvente y límites del montaje](#desarrollo-pendiente-del-montaje-excéntrico-cig-02m)
se definen una sola vez en el cierre CIG-02M; ninguna ficha comercial queda seleccionada.
Las dos pasadas de los apoyos siguen siendo una hipótesis de
stock. Las muñequillas consumen las capas del premecanizado desarrollado
hasta Ø60,6 mm; el acabado a Ø60,0 mm no forma parte de esa residencia.
Ninguna de las dos sustituye la comprobación en cada estado. Se conserva el contorno autorizado de brazos/contrapesos y
no se inventan roscas o centros. La broca consultada está en retirada:
la sustitución funcional deberá respetar envolvente, punta y suministro,
y comprobar de nuevo lo que cambie; no se afirma disponibilidad comercial.

Para los conductos se adopta como hipótesis conservadora una punta cónica
ideal de ángulo incluido ≥120°, que cubre 120–180°; 140° sigue siendo nominal,
sin tolerancia de fabricante demostrada. Se reutilizan las envolventes:
comunicación y ausencia de salidas adicionales, margen a borde de entrada
7,744 mm y cota de separación a caras no intersectadas 1,381 mm. La distancia
del nudo a exterior de 2 mm en la red 3 no es ese margen ni un mínimo resistente.
La incertidumbre numérica y la variación del exterior no están cuantificadas;
no se inventa una incertidumbre ni se pide medir físicamente el ángulo de punta.

Se conserva la cuchilla especial ya calculada para el cruce y el piloto corto
para las bocas. COFA-X no cubre todo Ø4,95–5,05; CBD no tiene aplicación
concretada. El mecanizado por flujo abrasivo (AFM), que hace circular un medio abrasivo por
los conductos, requiere guiar el flujo y demostrar retirada del medio, protección
de muñones y limpieza; por ello no se usa para el tiempo base.
[Explicación del desbarbado por el fabricante Extrude Hone](https://www.extrudehone.com/industry/deburring-the-art-of-removing-burrs/)
fundamenta esa alternativa, sin cualificarla para esta pieza.
[Herramienta de desbarbado con fuerza controlada Kempf HSD](https://www.kempf-tools.de/en/Tools/Deburring-Tools/Force-Controlled-Deburring-Tools/HSD-High-Speed-Deburring/)
es otro candidato a aplicación; su campo publicado no demuestra este acceso.
Una piedra nominal Ø5 no se considera introducible en Ø4,95. El especial
entra con el filo retenido 0,275 mm, deja 0,125 mm entre el cuerpo y la pared
en Ø4,95 y corta al retroceder si el talón apoya como pide el útil. Los
40 N son esa condición, no una fuerza de contacto medida. La misma relación
vale en las cuatro redes. La probeta de preparación, en los tres ángulos de cruce,
recibe el filo: rotura 0,05–0,25 mm, sin marca que saque el conducto de la
ventana. El disparo a 0,135 N·m anula la pasada y pide otra probeta. Esa
entrada no está recorrida en pieza.

Tras ambas bocas de cada red: rotura exterior, pasada interior desde ambas
bocas, purga en dos sentidos, pulsos en conos, filtro, silueta y 5 s de aire
seco por sentido. Cada sentido de purga dura 10 s y se acepta si se recogen
al menos 0,385 L en la boca abierta. El papel de salida tiene que seguir seco
y la óptica no puede ver película. Una protrusión de 0,15 mm debe ocupar al
menos cuatro píxeles si hay contraste; por debajo de ese tamaño, la textura
y una rebaba que no entre en la silueta no se dan por detectadas. La
probeta es otra muestra y el filtro recoge lo extraído: ninguno detecta
esa rebaba en la pieza. Si falla
cualquiera de esas comprobaciones, la pieza no entra en inducción.
No se incorpora tercera boca ni tapón. No hay liberación industrial implícita.

El tiempo de inducción conserva calor/indexado y añade como supuestos de
escenario 90 s de temple y 180 s de enfriamiento vigilado. No se deduce
temperatura segura ni HRC/d450 de esas duraciones. La caja archivada del
cuerpo de estudio mide 726,7 mm y su masa nominal es 27,706 kg. Alrededor
de los ejes de muñequilla, en y = 0 y z = ±44 mm, la esquina de esa caja
queda a 145,437 mm, diámetro 290,875 mm. La caja contiene el sólido.
Platos, inductor y ducha no entran en esa cuenta. El cigüeñal es de coche.
BAZ-2 y FAST-NG publican hasta 0,7 m y 30 kg: la masa cabe y esta longitud
no. La FLEX 1.5 queda descartada: su página de producto la presenta para
camión, autobús y agricultura. Ninguna ficha queda seleccionada. **R** es la residencia
de carga, calentamiento, permanencia, enfriamiento y descarga. Caer en
54–58 HRC no lo omite. La permanencia de ejemplo es de al menos 3.600 s
a temperatura. El [dimensionamiento del baño y horno](#datos-del-baño-y-del-horno)
calcula los cinco tramos de R para una pieza con condiciones de estudio;
la carga compartida y la capacidad industrial siguen sin adoptarse.
El total queda parametrizado, no se
presenta el subtotal sin R como ciclo completo. El rectificado no invade
acuerdos y conserva control de daño térmico y capa final. La corrección de
cuatro bolsillos es el escenario CAD nominal: medir el rotor físico y añadir
duración si exige otro número de correcciones.

### Casos mecánicos, tiempos y condiciones de adopción

Los [casos de amarre](../data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa)
son dueños de estados, contactos, cargas, posiciones y condiciones de contorno.
El [equilibrio del cigüeñal](../data/fabricacion/equilibrio-amarres-ciguenal.json)
comprueba sus hipótesis rígidas; no acredita capacidad ni deformación tras descargar.
CIG-EXT, CIG-TOR, CIG-TAL, CIG-DEB, CIG-TERM y CIG-RECT conservan casos propios:
el equilibrio entre V no sustituye el torneado, rectificado o montaje excéntrico.
Fricción, contactos de forja y luneta, fuerza real del talón y ducha no se
obtienen de dimensiones o presiones de catálogo. Sus límites permanecen en
los registros dueños y en [rigidez de amarres](rigidez-amarres.md).
Los modelos elásticos escritos no se han ejecutado. El cierre nominal de
culata excluye cargas, rigidez y FEM según el [alcance de la fase](contexto-fabricacion.md#alcance-del-cierre-nominal-de-culata).

Los [totales de ruta](../data/fabricacion/tiempos-ruta-estudio.json#/totales)
son la referencia numérica de residencia y ocupación por recurso. Culata
consume CUL-01.3 con PF-CUL-J; cigüeñal consume el premecanizado desarrollado
de CIG-02M hasta Ø60,6, excluyendo el antecedente axial y el acabado a Ø60,0.
El [escenario térmico](../data/fabricacion/tiempos-ruta-estudio.json#/escenario_bano_horno_calculado)
añade R por separado. No se suman de nuevo subtotales históricos.

Cada fila separa corte, aproximación, cambios, manipulación y control.
La preparación se amortiza por lote, sin descontar agrupaciones no definidas;
la sensibilidad 0,8–1,5 explora duración y no cubre errores de modelo o colisiones.
En lavado CIG, la residencia de cada pieza es la del ciclo de seis; la
ocupación específica divide ese ciclo entre seis. La formación de lote añade
espera: con llegadas equiespaciadas cada a segundos, media 2,5a y máximo 5a.
No se fija a. Quedan fuera colas, retención y transporte interpuesto sin definir.
Sumar residencias de recursos distintos no produce una cadencia de planta.
El [recuento de puestos](distribucion-planta.md#recuento-nominal-de-puestos)
consume las ocupaciones y mantiene los términos abiertos; no selecciona equipos.

Reproducción de los tiempos desde las entradas guardadas:

```powershell
& scripts/uv.ps1 run --locked python scripts/calcular_ruta_completa.py
```

## Desarrollo pendiente del montaje excéntrico CIG-02M

Este apartado distingue el cierre nominal de estudio de su cualificación física.
La [geometría](../data/fabricacion/geometria-montaje-excentrico-fusion.json)
conserva estados, transformaciones y pruebas; la
[comprobación reproducible](../data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F)
conserva el cierre B/D/E/F y sus hipótesis. Se reproduce con
`scripts/calcular_montaje_excentrico.py`. Las firmas identifican la revisión
medida; no acreditan revisiones posteriores ni permiten reutilizar Fxxx sin contraste.

La secuencia de estudio es M1 → M4 → M2 → M3, con dos fases colineales
0/180/180/0. Las cuatro orientaciones de carga de CIG-EXC no son cuatro fases
distintas. El cambio se hace con husillo detenido y enclavado, manteniendo
ambos extremos capturados y al menos tres apoyos cerrados. Una luneta fija
sobre el eje principal impide el giro excéntrico: se requieren apoyos orbitales.

| Área | Decisión y límite de estudio | Evidencia dueña |
| --- | --- | --- |
| A · referencias | Conservar ejes, excentricidad y fase entre estados; medir antes y después de transferencia y descarga | [Presupuesto A/C](../data/fabricacion/geometria-montaje-excentrico-fusion.json#/transferencia_referencias_AC) |
| B · agarre y apoyos | El cierre con las cargas de C6 sustituye el déficit de par del corte pesado hipotético. No se aumenta el apriete para hacer cumplir. El reparto torsional y los cambios de anillos están calculados, sin cualificación física | [Cierre B/D/E/F](../data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F) |
| C · acceso y corte | SDJCR 1212K 07-S: 04-PM para premecanizado; 08-PM para el escenario de acabado. Invertir la orientación requiere retirar al corredor y relevar con M-R1; una orientación fija no cubre el cilindro | [C1–C6](../data/fabricacion/geometria-montaje-excentrico-fusion.json#/c_pendientes_c1_c6_1212) |
| D · contrapesado | Dos planos y estados H0–H4, con nominal de 240 rpm en intervalo de estudio 180–300 rpm. No interpretar las rpm calculadas sin contrapeso como velocidad admisible | [Cierre B/D/E/F](../data/fabricacion/comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F) |
| E · envolvente | Unidad funcional M-R1 con brida Ø80; no es una torreta comercial seleccionada ni se atribuye al Haas ST-30LY | [Montaje completo](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3) |
| F · tiempos | El total consume solo el premecanizado a Ø60,6, dejando reserva para inducción y rectificado. El acabado a Ø60,0 se conserva como escenario separado | [Tiempos desarrollados](../data/fabricacion/tiempos-ruta-estudio.json#/ciguenal_sin_montaje_excentrico_acreditado/propuesta_excentrica_desarrollada_A_F) |

C1–C6 comprueba superficies y reserva, conjunto comercial, acabado, pasadas
intermedias, montaje y fuerzas/rigidez del mango en su frontera de estudio.
Los barridos guardados distinguen muestreo, booleanos y holguras: una
intersección nula en poses discretas no garantiza por sí sola un barrido continuo.
La [sombra de los ocho hombros](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/sombra)
queda fuera del objetivo final; no ordena cambiar la preforma.
El rompevirutas -PM tiene límites de catálogo en pequeñas profundidades y
avances: -PF queda como alternativa que requiere contraste, sin sustitución automática.

La envolvente funcional única exige entre platos ≥900 mm, volteo sobre bancada
mayor que Ø523,555195 mm y sobre carro ≥380 mm; sincronismo C1–C2 ≤±0,002°,
bloqueo en θ=0°, dos anillos Ø180 con carcasas Ø240 y estación M-R1 indexable
0/180° en Rc=100 mm. El mínimo anterior Ø520 no contiene la brida Ø80 medida.
La [brida Ø69,650](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/brida_dentro_de_260)
es una alternativa geométrica que no sustituye ese montaje. No hay margen
físico añadido a la envolvente medida ni máquina comercial seleccionada.

Los ensayos SDJCR 2020, cabeza fija y M-R2 co-radial estrecho se conservan en
el JSON geométrico como descartes: interferencia de cabeza/mango, falta de
cobertura con orientación única o colisión de la estación pasiva. Las auditorías
corrigieron recorridos parciales sin invalidar los choques realmente observados.
Las referencias A/C y las pruebas C4 previas permiten interpretar cómo se
obtuvo el cierre; sus tiempos y diagnósticos intermedios no son estados vigentes.

### Transferencia medible y aceptación de estudio A/C

El presupuesto propuesto se calcula con
`scripts/calcular_transferencia_excentrico.py` y se guarda únicamente en
`transferencia_referencias_AC` del JSON geométrico dueño. Las tolerancias
siguen perteneciendo a la tabla de aceptación de
`diseno-fabricacion-estudio.md`: no se cambian con este presupuesto.
Se suman límites absolutos, incluida una sola banda de incertidumbre final.
Las asignaciones son requisitos de estudio; no son repetibilidad medida ni
capacidad de instrumentos disponibles. La reserva para procesos posteriores
incluye inducción y rectificado y exige comprobar la pieza después de ellos.

Procedimiento propuesto para cada cambio de estado, con giro parado:

1. Con ambos extremos capturados, limpiar las referencias, estabilizar la
   temperatura y registrar el estado de carga. Medir círculos en al menos
   tres secciones de cada uno de dos apoyos principales separados; ajustar
   sus ejes con el mismo método antes y después del cambio. La forma y los
   residuos del ajuste forman parte de la incertidumbre. Conservar la cara
   de extremo como origen axial mientras exista; no asignarle una tolerancia
   axial nueva sin requisito dueño.
2. Determinar los centros de las muñequillas mediante círculos en varias
   secciones y establecer el vector de 44 mm respecto al eje principal.
   Obtener fase con `atan2` de ese vector en el plano transversal. Medir en
   ambos extremos del montaje para separar traslación, inclinación y desfase
   entre accionamientos; no deducir fase de una sola lectura radial.
3. Ajustar excentricidad y fase con ambos extremos sujetos. Medir el cambio
   al bloquear la transmisión y al aplicar las precargas de estudio. La
   diferencia entre extremos bajo carga consume sincronismo; no volver a
   sumarla como transferencia. Los contactos y precargas de B siguen
   pendientes de capacidad y pueden impedir ejecutar este procedimiento.
4. Tomar carga con la pareja sustituta antes de descargar la anterior.
   Volver a medir los mismos centros y la cara con idéntico sistema. La
   diferencia causada por este cambio consume transferencia; el cambio al
   liberar el amarre consume descarga. Detener y reajustar si se excede la
   asignación, sin compensar un incumplimiento con signo opuesto de otro.
5. Antes de CIG-02E, capturar y verificar eje/fase sobre apoyos mecanizados
   y la referencia axial disponible antes de retirar cajeras o referencias
   sacrificiales. Mantener soporte sustituto y conservar registro dimensional
   de los mismos puntos para comparar antes y después de la retirada.
6. Repetir montajes y descargas en un estudio de capacidad con cargas y
   temperaturas representativas antes de atribuir repetibilidad. El número
   de repeticiones y criterio estadístico requieren protocolo de validación;
   una única transferencia nominal no los sustituye. Aceptar finalmente con
   banda de guarda usando la incertidumbre real y repetir tras los procesos
   posteriores que puedan alterar posición/fase.

Se requiere CMM o sistema equivalente de centros/ejes validado sobre el
volumen real de la pieza, y control de giro/sincronismo bajo carga con
incertidumbre suficiente para las asignaciones. Certificado, resolución y
catálogo del instrumento por separado no acreditan esa capacidad. Quedan
cerrados la formulación y las sumas del presupuesto propuesto; siguen
abiertos su cumplimiento físico, contactos y repetibilidad.

## Cribas de los límites esenciales

Las [cribas](../data/fabricacion/tiempos-ruta-estudio.json#/cribas_limites_esenciales)
se reproducen con la ruta desde `operaciones-estudio.json`. Conservan sus
hipótesis y no transfieren tiempos a planta ni seleccionan máquina.

- **CIG-02D:** UT-CIG-DEB-01 sigue como candidato. La consigna del muelle
  no equivale a fuerza real de contacto sin guía, rozamiento y talón definidos.
  Calibre, probeta seccionada, silueta, filtro, volumen recogido y testigo seco
  tienen que cumplir el protocolo de las entradas. Un fallo retiene la pieza
  antes de inducción. La óptica no detecta una rebaba que quede fuera de su
  silueta; ni COFA-X cubre toda la ventana ni se adopta AFM sin flujo y retirada
  de medio definidos. Los controles presupuestados no están ejecutados.
- **CIG-03:** dureza, profundidad y reserva tras rectificado se aceptan según
  el diseño de estudio; la profundidad austenizada no acredita d450 final.
  Si la retirada necesaria sale de la ventana prescrita, retener.
  El revenido posterior no se omite por alcanzar dureza. La banda Ovako no
  publica permanencia; una hora es hipótesis de estudio, no receta validada.
  Los comparadores GH/ROCHO no seleccionan máquina; BAZ-2/FAST-NG no cubren
  la longitud del caso y FLEX 1.5 corresponde a otras aplicaciones.
- **Amarres:** el cierre propio CIG-EXC no sustituye las comprobaciones de
  extremos, torneado, taladrado o rectificado. El [protocolo de rigidez](rigidez-amarres.md)
  mantiene los estados no adoptados y las condiciones de sus modelos.

## Datos del baño y del horno

El [cálculo](../scripts/calcular_bano_horno.py) usa las
[condiciones](../data/fabricacion/condiciones-bano-horno.json) y conserva su
resultado en [baño y horno](../data/fabricacion/soluciones-procesos-posteriores.json#/bano_horno).
R suma carga, calentamiento, permanencia, enfriamiento y descarga. Es una
suma envolvente de tramos con condiciones distintas, no una trayectoria térmica
única ni una cota superior validada para cualquier instalación. Los
[tramos y total](../data/fabricacion/tiempos-ruta-estudio.json#/escenario_bano_horno_calculado)
son la referencia de tiempos; no se repiten aquí sus subtotales.

El reloj de permanencia arranca al alcanzar 160 °C el mínimo de carga
representativa y exige 3.600 s continuos en 150–180 °C. Una salida de banda
no completa la permanencia. Se prescriben por separado las velocidades de
aire en horno y enfriamiento exterior. Uniformidad en cámara vacía y tiempos
de catálogo no verifican el ciclo cargado. R/B requiere lote y recurso definidos.
Las maniobras auxiliares tienen plazos y confirmaciones; si fallan, detener.

En el baño, la consigna, el máximo al iniciar las nueve zonas y los límites
de tanque/retorno son condiciones diferentes. Presión no es caudal; retorno
medio no es pico instantáneo. La referencia UCON Quenchant A al 10 % permite
contrastar propiedades, sin transferirlas a otro PAG. Las referencias europeas
no acreditan equivalencia de mezcla. Mantener márgenes de dimensionado y
comprobar producto, dilución, caudal, cobertura y h(T) reales antes de adoptar.

### Configuración de referencia con catálogos europeos

La [configuración](../data/fabricacion/catalogos-bano-horno.json) y su
[verificación](../data/fabricacion/verificacion-catalogos-bano-horno.json)
son dueñas de referencias, dimensiones, hipótesis y resultados. Se reproducen
con `scripts/calcular_catalogos_bano_horno.py`; las fichas se identifican allí
en el almacén externo. Son referencias de diseño, sin compra ni cualificación.

- Ducha PNR: un cabezal de cuatro salidas sigue los nueve centros; las
  posiciones guardadas no representan 36 boquillas simultáneas. El caudal
  publicado con agua y la cobertura cilíndrica ideal no acreditan distribución
  de impacto, radios ni transferencia térmica con PAG. La bomba necesita
  caudal y pérdidas reales, no solo la potencia hidráulica ideal.
- Horno: encaje nominal y carga no garantizan balda, intrusiones, mapa térmico
  cargado ni velocidad local. Los 60 min de catálogo no sustituyen R.
- Transferencia Festo: solo el carro largo y las hipótesis de masa, centrado,
  voladizo, motor/adaptador y montaje térmico del registro sostienen el cálculo.
  No atribuir la compatibilidad de interfaces a una homologación del conjunto.
  Variador, cableado y montaje siguen pendientes; no sumar útiles ni fuerzas
  fuera del presupuesto. La variante de carrera tiene su propio R y no
  sustituye automáticamente la referencia de ruta.

## Esperas, calidad y retornos comunes

| Punto candidato | Motivo funcional | Regla propuesta y pendiente |
| --- | --- | --- |
| Recepción pendiente | Documentación, identificación o inspección sin resolver | Retener separado de preformas liberadas; la devolución al proveedor se decide fuera del flujo disponible |
| Entrada de cada familia | Abastecimiento y desacoplamiento de la logística | Posiciones identificadas por familia; capacidad y prioridad por definir |
| Entre bloques | Diferencias de ciclo, transferencia, avería o control | Dibujar posiciones cuando se conozcan operaciones; no crear un buffer obligatorio tras cada máquina |
| Antes y después de inducción | Disponibilidad del proceso, condición térmica y autorización para acabar | Tiempo y condiciones de manipulación por especificar; no fijar una espera de enfriamiento arbitraria |
| Antes y después del lavado | Disponibilidad del lavado, formación de lote en cigüeñal y recepción de la descarga | Distinguir pieza sucia de limpia y proteger la salida; tamaños de espera sin dimensionar |
| Retención de calidad | Resultado no conforme o pendiente de decisión | Identificar y bloquear consumo y expedición. No hay catálogo de defectos ni ruta de reparación. La corrección de desequilibrio no cuenta como recuperación |
| Producto terminado | Pieza liberada pendiente de pedido o entrega | Conservar protección y estado; sin mezclar pendiente de control con disponible |

No se adopta un catálogo de defectos ni una ruta de reparación. La pieza no conforme se retiene. No hay porcentajes de rechazo ni tiempos de decisión. Una corrección de desequilibrio prevista dentro del proceso no es una recuperación de calidad. El rechazo se segrega y recibe un destino autorizado; no se trata automáticamente como viruta de mecanizado.

## Fuentes y límites

Los precedentes de JLR y GROB y su alcance están en el
[registro de ejemplos industriales de distribución](../data/distribucion-planta/fuentes/fuentes.json).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Se contrastan además cuatro fuentes primarias, abiertas el 2026-10-26. Las
copias, citas y localizadores se conservan en
[registro de fuentes de las rutas](../data/distribucion-planta/fuentes/rutas-fuentes.json).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon: ejemplo de taller de mecanizado](https://www.menon.in/machinshop.html); apartado de características | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC: mecanizado y montaje de culatas](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |
| [ALFING: fabricación de cigüeñales grandes](https://mafade.alfing.de/en/products/crankshafts/crankshafts-for-large-engines); mecanizado, acabado y montaje | Enumera fresado, torneado, taladrado profundo, desbarbado, rectificado y equilibrado; describe lavado y comprobación de suciedad residual | Son cigüeñales grandes y procesos variables; no se transfieren tamaño, máquinas, dentado o montaje de accesorios al caso |
| [AVL Schrick: procesos de fabricación de cigüeñales](https://www.avl.com/en/locations/avl-schrick-performance-components/theory-behind-our-expertise); apartado de cigüeñales | Sitúa tratamiento térmico, incluida inducción, antes de acabados como rectificado y desbarbado | Refuerza una precedencia ya elegida; no acredita la receta del caso ni obliga a incorporar nitruración |

Estas evidencias respaldan las familias de operaciones y la precedencia
tratamiento–acabado. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. La recuperación de
calidad no está adoptada. La receta inicial de inducción es una propuesta de estudio; no está cualificada.

Los STEP comerciales y sus diagnósticos se identifican en el JSON geométrico
del montaje excéntrico. Sus pruebas intermedias se interpretan con el cierre
de estudio y los límites del [apartado CIG-02M](#desarrollo-pendiente-del-montaje-excéntrico-cig-02m).
