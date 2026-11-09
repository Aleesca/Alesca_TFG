# Rutas preliminares de culata y cigüeñal

Estas rutas desarrollan los bloques de la [organización espacial](distribucion-planta.md).
Son recorridos funcionales candidatos, con escenarios de tiempos por operación.
La dotación de equipos, las capacidades de espera y las dimensiones de
puestos no están definidas. Cada bloque puede contener varias operaciones
y amarres; una flecha no representa un transportador elegido.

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
combinan únicamente componentes documentados y separan la residencia del
lavado por lote de la ocupación específica. El tiempo rectangular de laterales
queda fuera de esa suma. No son ciclos completos ni se trasladan todavía a la
simulación.
Los [casos de comprobación de amarres](../data/fabricacion/casos-comprobacion-amarres.json)
relacionan las operaciones y montajes con los casos existentes y los casos
que aún necesitan definición; sus cargas genéricas no acreditan todos los
cortes de la ruta.

## Culata

**Criterio actual para replantear los laterales.** Se estudiará primero el
fresado de los planos de junta de las bocas, con sobrematerial localizado
en esos planos. Como hipótesis de suministro, la fundición conservaría los
rebajes R6 y las paredes con la geometría requerida, sin desplazar los R6
como hace la preforma PF-CUL-02. Esto no cambia el nominal de entrega ni
las reservas de las demás zonas de la culata. El enlace entre sobrematerial
y rebajes, las tolerancias de fundición y su recepción deben definirse con
el proveedor; no se presupone una fundición exacta.

La esquina inferior izquierda conserva la decisión de mantener su geometría:
se estudiará una operación complementaria local si el fresado no la alcanza.
La ampliación a EDM de todos los laterales se conserva más abajo como
alternativa anterior, no como requisito de la ruta principal. Sus montajes,
volúmenes, tiempos y recuentos pertenecen a PF-CUL-02 y no se trasladan a
esta hipótesis de suministro. Tampoco se ha demostrado todavía el acceso
completo de una fresa ni la eliminación de toda operación complementaria.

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

Se propone obtener primero el plano inferior para reutilizarlo en los
amarres siguientes. La alternativa lateral desarrollada conserva los cierres
brutos para sus aprietes: después del inferior se terminan laterales, luego
cierres, distribución y conjuntos de alojamiento–caja. El cálculo alternativo
registra ese orden; la tabla temporal base conserva sus identificadores y
cifras como referencia. Este orden organiza el estudio del proceso;
el CAD no demuestra que sea el único orden posible ni el óptimo.

| Paso | Superficie y precedencia | Amarre candidato y transferencia al paso siguiente | Control que detiene el avance |
| --- | --- | --- | --- |
| 1 | Plano de unión inferior CUL-1 | Sujetar sobre zonas exteriores de fundición correspondientes a la parte superior y laterales, dejando libre el plano inferior. Los contactos iniciales dependen del plano de suministro. Transferir al plano inferior obtenido | Comprobar continuidad de las zonas de apoyo, planitud 0,05 mm y 0,02/100 mm, y Ra ≤0,8 µm, antes de invertir |
| 2 | Ambos planos de bocas, bordes y rebajes laterales; inferior terminado y cierres aún brutos | CUL-LAT-DESB conserva A y tres pares coaxiales mientras gira B180 sin soltar la pieza; no se apoya contra el lateral solo desbastado. CUL-LAT-EDM conserva el cassette, reorienta fuera del tanque y palpa referencias en sus cuatro poses. Al terminar ambos lados, transferir inferior + lateral terminado + extremo al montaje siguiente | Comprobar planitud 0,05 mm, posición ±0,10 mm y Ra ≤1,6 µm con la incertidumbre de estudio, después de EDM. Conservar paredes de conducto y huellas de los cierres brutos durante el mecanizado lateral |
| 3 | Caras de cierre superiores CUL-1, tras laterales | Apoyar en zonas continuas del plano inferior, con tope longitudinal y orientación por el lateral ya terminado, sin apoyar bocas. Los aprietes del cassette lateral ya se han retirado: no se supone posible planear bajo ellos | Comprobar planitud 0,03 mm y perfil respecto de A 0,05 mm. La tabla no asigna Ra. Comprobar repetibilidad al reamarrar |
| 4 | Catorce caras parciales de distribución CUL-4 | Localizar por inferior, lateral terminado y extremo; sujetar fuera de las caras parciales y dejar libre su acceso superior. Para el paso siguiente, invertir sobre zonas de cierre superior terminadas y transferir la referencia del inferior | Comprobar perfil total 0,03 mm. La tabla no asigna Ra. No aceptar un alojamiento cerrado a partir de superficies parciales sin sus cierres |
| 5 | En cada uno de los ocho ejes: alojamiento de guía → caja de asiento y fondo anular | Apoyar en zonas de cierre superior, con localización lateral y longitudinal en las caras ya utilizadas, dejando libre el acceso desde la parte inferior. Los pasos 2 y 3 deben terminar las huellas y despejar localmente sus zapatas, conforme a la cota de preforma. Reorientar para cada familia de ejes inclinados. Mantener la localización de cada conjunto al pasar del alojamiento a su caja, sin usar su pared como sujeción ni presuponer un piloto comercial | Comprobar Ø6,000–6,010, Ø31,000–31,020 o Ø35,000–35,020 mm, coaxialidad diametral 0,030, fondo ±0,03 mm y Ra ≤0,8 µm. Conservar el exterior Ø12. La longitud de la cara cilíndrica está en el diseño de estudio. No se asigna longitud útil de inserción ni espesor mínimo |
| 6 | Cierre de CUL-01 → CUL-02 | Descargar sobre apoyos que protejan los planos y alojamientos terminados; mantener identificación de pieza y estado de control | Retener antes del lavado cualquier pieza con resultado dimensional pendiente o no conforme; CUL-02 debe verificar rebabas en aristas, bocas y fondos accesibles antes de pasar a CUL-03 |

El extremo exterior es un tope candidato, no una superficie nueva que esta
ruta mande mecanizar. Deben definirse los puntos efectivos de contacto y la
orientación completa sin basarse en contornos CUL-5/CUL-6 sin función.
No se presupone que toda la envolvente del plano inferior sea apoyable:
los contactos deben evitar cavidades, bocas y fondos de asiento. La
deformación del amarre candidato está en
[rigidez-amarres.md](rigidez-amarres.md): UTIL-CUL-02 no se adopta. Las mallas
existentes no acreditan su deformación. Antes de ejecutar otra comprobación
se definirán operación, cargas y criterio conforme al contexto de esta fase.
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

Para el **planeado de cada lateral**, la [consulta con Ra de estudio](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-lateral-ra-2026-11-02.json)
propone CoroMill 245 RA245-076R25-12H con ocho plaquitas R245-12 T3 E-AL H10,
para desbaste y acabado sobre una envolvente rectangular. La estimación es
25,369 s por lateral según el formulario, condicionada a sus entradas. La
consulta de Ra 1,4 µm deja una cuota de 0,2 µm frente al límite de 1,6 µm,
pero el acabado requiere verificación con método e incertidumbre aplicables.
El [ensayo de acceso](../data/fabricacion/acceso-portafresa-lateral-fusion.json)
encuentra colisiones del adaptador AA3B05-40 25 051 con el sólido final en
posiciones de la primera pasada supuesta en ambos laterales. El [adaptador más
largo AA3B05-40 25 101](../data/fabricacion/acceso-portafresa-lateral-largo-fusion.json)
también colisiona en esas posiciones. Esa trayectoria con esos adaptadores no
es viable; el resultado no descarta otras trayectorias o conjuntos. Tool
Library advierte además de parámetros obligatorios ausentes en los conjuntos
exportados. Un [muestreo de las ocho pasadas supuestas](../data/fabricacion/muestreo-portafresas-laterales-fusion.json)
encuentra intersecciones del adaptador solo en la primera de las posiciones X
ensayadas; el resto de muestras sin colisión no demuestra un barrido libre.
Una [exploración del extremo](../data/fabricacion/exploracion-extremo-lateral-fusion.json)
añade posiciones intermedias y los cuerpos de la fresa: el simple
desplazamiento de esa primera pasada no resuelve las muestras estudiadas.
Una [fresa esférica funcional Ø5](../data/fabricacion/acceso-parcial-fresa-esferica-laterales.json),
con mango Ø5 y portaherramientas Ø12 supuestos, tiene barridos conservadores
libres sobre partes de los dos planos nominales, con entrada y salida axial.
Es una alternativa geométrica parcial, sin referencia comercial ni condiciones
de corte; restan franjas, cambios de orientación, preforma y amarre.
La [exploración de bordes](../data/fabricacion/exploracion-bordes-laterales-fusion.json)
detecta que la esfera tangente invade el sólido final en puntos del borde
inferior y del extremo izquierdo. Una envolvente cilíndrica funcional Ø5 para
todo el conjunto evita el sólido en dos tramos ensayados de esos bordes, pero
no identifica un conjunto comercial ni resuelve la operación completa. La
[tabla de fresas NS Tool](https://www.ns-tool.com/en/download/ebook/CATALOG_Vol21_2404_en/)
distingue longitud de filo, alcance bajo cuello y diámetro de mango; ninguna
de esas cotas por separado demuestra que la sujeción y el husillo quepan en
la envolvente ensayada. La envolvente funcional Ø5 de este ensayo no se
adopta como conjunto comercial. El montaje directo ALB225–HDC y sus
recorridos desarrollados se describen a continuación; no convierten aquel
sondeo en prueba de acceso de una herramienta distinta ni acreditan Ra.

La [reserva lateral medida en Fusion](../data/fabricacion/reserva-laterales-fusion.json)
separa preforma, sólido final y material eliminable en las bandas nominales
de 2 mm y en los dos dominios rectangulares del ensayo anterior. Las bandas
contienen también material del objetivo final: no se permite vaciarlas por
completo ni extender el planeado a todos los puntos de su caja. Los huecos
se descuentan según el sólido de preforma, sin presuponer que ya estén abiertos
como en el final. El resto de banda queda localizado como complemento de los
dos rectángulos. El inventario posterior de contornos y adyacentes amplía
esa primera medición; no se atribuye a los dos rectángulos la cobertura de
radios o transiciones. Los rectángulos describen centros de herramienta,
no superficie terminada ni cobertura de corte.

La caja conservadora del portaherramientas recto resulta vacía también frente
a la preforma. Esto amplía únicamente esa comprobación a estados intermedios
obtenidos por retirada de material de ella; ese ensayo aislado no comprueba
fresa, husillo, amarre, orientación inclinada ni enlaces. Las comprobaciones
del conjunto y los casos CUL-LAT-DESB y CUL-LAT-EDM que siguen son evidencia
adicional, con sus propios límites. La reserva medida por sí sola no
fundamenta número de pasadas, avances o tiempos. En la hipótesis anterior
de PF-CUL-02, la tabla base de CUL-01.3 usaba la esfera parcial medida y la
alternativa enlazaba los recorridos CNC ALB225 y EDM. Con la hipótesis refocalizada,
CUL-01.3 dimensiona el planeado CoroMill 245 en el tramo de bocas F004/F251 y el
desahogo local CoroMill Dura Ø25 en el extremo, quedando la esfera y la EDM como
antecedentes descartados.
El inventario BRep identifica los contornos completos de ambos planos,
incluidos los huecos y las superficies adyacentes. Los estados de retirada
por capas son objetivos geométricos ideales, cada lado desde la preforma;
no representan aún pasadas ejecutables ni la secuencia sobre cierres terminados.

La ficha técnica de Tool Library para R216.42-05030-AK10A H10F confirma Ø5,
mango Ø6, LU y APMX de 10 mm y longitud total de 80 mm. No equivale al
mango funcional Ø5 libre hasta 35 mm. Sigue pendiente el conjunto completo;
las cotas de la fresa no fundamentan por sí solas cargas o cumplimiento de Ra.
El modelo básico GTC importado en Fusion confirma que el mango interfiere
en una posición de la fila inferior anterior; retraer esa posición evita
la interferencia, pero no prueba una trayectoria. Se conserva el paquete
comercial y el sondeo reproducible en la ficha de reserva.

La fresa plana funcional Ø5 con eje normal evita la pieza en tres posiciones
de interior y borde ensayadas por lado, pero invade el sólido al acercarse
a la esquina inferior izquierda. Estos sondeos no prueban su recorrido.
Para esa esquina, el usuario ha elegido conservar la geometría y estudiar
una operación complementaria. La electroerosión por penetración local es
la candidata documentada en la ficha de reserva. El residuo allí medido
corresponde a un cilindro Ø5 tangente a dos paredes; no es el residuo total
de una ruta de fresado terminada. No se extrapola esa solución a todos los bordes.

La primera alternativa local requiere electrodo compensado por gap y desgaste,
acceso del cabezal y dieléctrico, fijación y capacidad para la culata completa,
y controles de geometría, textura e integridad superficial. Su tiempo
`T_EDM_esquinas` permanece sin valor hasta disponer de tecnología de descarga
y tasa de retirada para el material y electrodo definidos. No se suma a
la referencia histórica de 78 horas como si fuera una etapa previa demostrada;
tampoco se absorbe en sus factores de sensibilidad ni se toma como cero.
El desarrollo posterior amplía la continuación al residuo de los planos
con cuatro electrodos y poses: se describe en «Continuación EDM del residuo
de los planos», sin sumar a ella otra vez aquel término local.

El montaje vigente del desbaste parcial utiliza NS Tool ALB225
01-00638-25013 directamente en BIG KAISER HSK-A63-HDC6J-90
(artículo 100109.002.0). El catálogo publica inserción mínima E = 25 mm
y máxima H = 68 mm; se eligen 30 mm de inserción, salida de punta de
70 mm y distancia gauge–punta de 160 mm. El mango Ø6 h5 queda dentro
de h6 y el agarre queda detrás de la transición del cuello. Se resuelven
así alojamiento, compatibilidad del mango y posición axial sin alargadera
ni adaptador intermedio. Datos, fuentes oficiales y límites se conservan
en `montaje_directo_hdc` del
[resultado del recorrido](../data/fabricacion/recorrido-alb225-fusion.json).

El manual HDCJ exige superar E y apretar el tornillo de accionamiento
hasta su tope, sin sobreapretar; no se asigna un par inexistente. No se
usa tornillo de ajuste axial. Su exclusión de fresas de desbaste dentadas
con muescas no describe la ALB225 de labios lisos; la capacidad de corte
y retención bajo las cargas sigue pendiente de cálculo. La compatibilidad
dimensional no equivale a ese ensayo.

El resultado del recorrido acredita mediante 12 cajas BRep
continuas el cuello, mango y portaherramientas hasta gauge durante corte,
aproximación, retirada y enlaces, sin intersección con preforma o final;
los estados por sustracción quedan cubiertos. Reutiliza las cápsulas de
corte sin alterar la retirada ni sus balances. La comparadora Eumach
HSM-1000L con opción HSK-A63 admite nominalmente herramienta de 250 mm
y Ø125: el conjunto de 160 mm y brida HSK63 cabe en esos límites.
Esta criba no demuestra el frente exterior del husillo, las bridas,
la orientación en máquina ni el giro de transferencia. El diámetro de
rodamiento no se toma como diámetro exterior del cabezal.

Como antecedente, la búsqueda ampliada con Exa identificó NS Tool ALB225
01-00638-25013, de cuello reducido y mayor alcance, y la alargadera térmica
HAIMER 77.160.06. Sus cotas y fuentes están en la ficha de reserva; la
sujeción se coloca en el mango, detrás del cuello y su transición. La cota
D3 del cuerpo HAIMER no se confunde con D2 para descartar la nariz. Esta
combinación tiene ahora una comprobación continua parcial, descrita abajo;
no hereda los ensayos de la Plura.
La tabla numérica localizada de NS corresponde a ALB225-DLC, por lo que no
se transfiere a ALB225 sin recubrimiento ni al aluminio de esta culata.

Para la operación complementaria se identifica Sodick AG60L como comparador
dimensional: su mesa, tanque y carga admiten la caja y masa nominales de la
pieza, también al orientar verticalmente la normal del lateral. Esto permite
estudiar el útil dentro de una envolvente comercial concreta. El estudio de
Shikur, Mannan y Fikadu aporta tasas de retirada, desgaste y Ra experimentales
con cobre y queroseno sobre aluminio 6061. Se conserva como comparador
cuantitativo con sus parámetros y geometría de ensayo en la ficha de reserva;
sus tasas no se aplican a la esquina de AlSi7Mg para fabricar un tiempo de ruta.

El [recorrido ALB225](../data/fabricacion/recorrido-alb225-fusion.json)
define un desbaste parcial reproducible: centros x = −560…−50 mm,
23 filas z = 7,5…62,5 mm a paso 2,5 y cuatro capas hasta punta
|y| = 90,001 mm. Los segmentos y sus enlaces se barren con cápsulas BRep;
ninguno invade la pieza final. Las cajas del cuello, mango, alargadera y
adaptador contienen el desplazamiento continuo, incluida retirada normal
hasta punta |y| = 200 mm, y no intersectan la preforma ni el final.
Esto también cubre los estados intermedios que solo pierden material.

La comprobación está condicionada a salida de punta de 60 mm, alojamiento
de 40 mm y cuerpo HAIMER contenido en Ø16 durante sus 160 mm completos.
El adaptador y frente de husillo se suponen contenidos en Ø100 durante
los siguientes 100 mm. Son envolventes superiores para comprobar acceso,
no reconstrucción exacta del plano comercial ni prueba de ensamblaje:
faltan profundidad de alojamiento, agarre, perfil axial y husillo real.
El amarre y el resto de máquina siguen fuera de la comprobación. Conservar
las referencias del paso 3; no declarar liberada su sujeción por este resultado.

La criba adicional de inserción variable está en el mismo resultado.
El script de captura se retiró.
Amplía la nariz de la extensión a un intervalo axial, sin fijar inserción:
con salida mínima de 55 mm, la caja Ø16 queda libre en ambos lados durante
corte, enlaces y retirada. A 50 mm la caja intersecta el lado +Y; esto
rechaza esa caja como demostración de acceso, sin demostrar colisión del
perfil comercial real. También queda libre una caja de requisito Ø200
desde 55 hasta 600 mm de la punta; no acredita que un husillo concreto
esté contenido en ella ni cubre el giro de transferencia o las bridas.

El contraste comercial, sus fuentes y los límites de ensamblaje están en
`verificacion_montaje` del resultado. El catálogo oficial HAIMER demuestra
la contención exterior Ø16 de la extensión completa y su mango h6;
no publica en esa tabla el mínimo/máximo de inserción ni agarre efectivo.
NS Tool especifica metal duro y tolerancia h5 del mango, compatible
dimensionalmente con el intervalo h6 admitido por HAIMER. Esto no resuelve
el alojamiento. A63.140.16 es una conexión nominal HSK-A63/Ø16 de catálogo;
su cota L no se convierte en profundidad autorizada. La alternativa directa
A63.140.06 elimina la alargadera, pero mantiene pendiente esa comprobación.
No se declara ensamblable ninguna de las dos configuraciones con esos datos.

El DWG oficial aportado por el usuario está en
[herramientas/haimer/77-160-06.dwg](../data/cad/herramientas/haimer/77-160-06.dwg).
Su geometría representa un alojamiento Ø6 de 28 mm, con fondo cerrado;
esa profundidad no está rotulada ni tolerada. La inserción anterior de
40 mm excede la geometría representada y deja de ser un montaje candidato
compatible con ese dibujo. Una inserción de 24 mm daría salida de 76 mm
y 4 mm nominales hasta el fondo; es un escenario dimensional que cabe en
la envolvente exterior ya ensayada, pendiente de agarre mínimo, tornillo y
contacto efectivo. Las coordenadas y la firma están en la ficha del recorrido.

Tras el barrido quedan 26.587,019 y 26.673,280 mm³ en las bandas −Y/+Y.
El sólido residual se reconstruye restando las cápsulas a la preforma y
recortando la banda menos final. Incluye crestas y bordes; no se asigna
todo a EDM. Las crestas teóricas de 0,335 mm hacen que sea desbaste,
sin justificar Ra final. Las diferencias entre balances BRep por cuerpo
y banda se conservan en el resultado (aproximadamente 3,7 y 6,5 mm³);
no son una incertidumbre física cuantificada ni permiten cerrar residuo cero.

El [cálculo del recorrido](../scripts/calcular_recorrido_alb225.py)
obtiene 94.280 mm de barrido, 1.747,996 mm de movimientos normales y
3.077,743 mm de retorno exterior para ambos lados. El tiempo queda en
función de tres velocidades, aceleraciones y montajes/controles. Se incluye
el paso sobre huecos; todavía no se segmentan para evitarlos. La retirada
incremental por capa permite expresar caudal y potencia media mediante un
kc efectivo pendiente; no acredita picos ni las componentes de carga para
amarres. La tabla conjunta ALB225/ALB225-DLC descrita más abajo corrige
la atribución exclusiva a DLC. Su aplicación a la fundición T5 requiere
la transferencia explícita del escenario nuevo y comprobar retención
bajo carga, amarre y flexión. La inserción dimensional queda resuelta por
el montaje directo HDC; no hay un avance numérico ratificado.

La comprobación axial HSK, registrada en el mismo resultado del recorrido,
verifica firmas, caras y volúmenes y mide
los extremos globales reales: Y = −125/+145 mm en preforma y final.
El gauge más próximo queda en |Y| = 250,001 mm. La separación axial
mínima es 125,001 mm en −Y y 105,001 mm en +Y, válida durante todo
el recorrido parcial y los estados obtenidos solo por sustracción.
Es una condición suficiente de separación pieza/husillo si ninguna parte
del cabezal sobresale hacia la pieza más que ese margen. La ficha Eumach
no acota ese frente; su rodamiento de Ø70 no acredita la condición.
Por ello no queda demostrado el acceso del conjunto completo. La VF-4SS
BT40 de CUL-01.1 sigue siendo comparadora de esa operación; no admite
este HSK-A63 sin una adaptación que aquí no se propone.

La misma comprobación distingue ahora la ALB225 estándar: salida de 40 mm
y HDC de 90 mm sitúan el gauge más cercano en |Y| = 220,001 mm. Las
separaciones pieza–gauge bajan a 95,001 mm en −Y y 75,001 mm en +Y,
guardadas en `recorrido-alb225-estandar-fusion.json#/separacion_axial_hsk`.
El frente no modelado del husillo debe sobresalir hacia la pieza menos que
la separación aplicable; no se le transfieren los márgenes de la fresa larga.
Es una condición de admisión del equipo, no un cabezal comercial comprobado.

El mismo script identifica la cara basal real en Z=−3 mm de la preforma
y Z=0 de la pieza final. Su área y caja no demuestran huellas circulares
de apoyo contenidas. El primer planeado debe preceder a una referencia
basal acabada; no se puede trasladar el amarre final al bruto ni usar
como referencia del segundo lado el primer lado solo desbastado con
crestas. El subcaso CUL-LAT-DESB descrito a continuación aporta una
alternativa con contactos comprobados y giro sin liberar la pieza.
Su capacidad rígida calculada no se extiende al resto del caso CUL-A.

La [criba paramétrica](../scripts/calcular_limites_alb225.py) conserva la
consulta anterior y enlaza la corrección del folleto oficial: la tabla
comprende ALB225 y ALB225-DLC. Los materiales siguen siendo
A2017/A5052/A7075 y ae=1,8 mm, frente al paso histórico de 2,5 mm.
No constituye una receta directa para AlSi7MgCu0.5 T5.
El modelo de viga circular llena,
con E supuesto de 600 GPa y empotramiento ideal a 70 mm, da
0,004569 mm/N de flexibilidad transversal; 10 µm corresponden a 2,19 N.
Es una referencia optimista que omite canales y flexibilidad del chuck,
no una fuerza admisible ni una predicción de acabado.

El cálculo temporal ya incluye perfiles de aceleración triangular o
trapezoidal y parada en cada segmento. Como sensibilidad exclusivamente,
con barrido supuesto de 300 mm/min, normal de 300 mm/min, retorno de
3.000 mm/min y aceleración de 100 mm/s², los movimientos definidos duran
19.288,954 s. Faltan la primera aproximación desde cambio de herramienta,
el escape final a posición segura, los montajes, transferencia y controles.
Ese valor no es un tiempo de corte ratificado para AlSi7Mg ni sustituye
el escenario rectangular. Las velocidades, el módulo y la aceleración
son hipótesis explícitas; no se han derivado cargas pico, deslizamiento,
separación o presión de contacto desde ellas.

El barrido queda en el resultado del recorrido. El tiempo se recalcula con
`scripts/uv.ps1 run --locked python scripts/calcular_recorrido_alb225.py`.
Se verificaron firmas, caras y volúmenes;
las importaciones se cierran sin guardar y se conserva el documento inicial.
Este tiempo parcial de la ALB larga no sustituye CUL-01.3 ni se suma a
la referencia histórica de 78 horas. El acabado, los dominios externos y el EDM con sus auxiliares
pertenecen a la continuación CNC–EDM conformada desarrollada más abajo;
no se consideran cubiertos por este barrido parcial.

#### Amarre del desbaste parcial y giro conservando referencias

El [útil lateral de estudio](../data/fabricacion/amarre-laterales-fusion.json)
define tres apoyos inferiores Ø12 y tres pistones superiores coaxiales,
un puente y dos columnas fuera de los extremos de la culata. Su estado de
entrada es la preforma con la base ya planeada hasta Z=0; mantiene las
superficies superiores brutas para los aprietes. Es una alternativa de
secuencia que antepone este desbaste lateral al acabado de los cierres;
no cambia por sí sola el orden ni los tiempos de la ruta rectangular.

Fusion comprueba las huellas completas, los apoyos y pistones exteriores,
la ausencia de invasión del útil en la pieza y el espacio de los barridos
continuos de la herramienta hasta el plano HSK. Los apoyos quedan por
debajo de Z=0 y los contactos superiores por encima de Z=83,559 mm:
los barridos laterales, limitados a Z=5…65 mm, conservan esos contactos.
La comparación con el sólido final usa el ajuste de altura correspondiente;
no presupone que los pistones se mantengan sin ajuste después del acabado
de los cierres. El script de captura de esa comprobación se retiró;
la ficha del útil conserva el resultado.

El [cálculo de capacidad](../scripts/calcular_amarre_laterales.py) resuelve
4.096 casos extremos de equilibrio rígido. Para tres aprietes nominales de
5.000 N se elige una envolvente simultánea de fuerzas X/Y/Z de
±400/±240/±400 N y momentos libres de ±20 N·m por eje, aplicados en las
esquinas del dominio. Incluye peso de hasta 200 N, excentricidad acotada
por la caja completa de pieza, variación de precarga ±20 % y fricción
mínima 0,12. Se usa solo el rozamiento inferior: el superior no es necesario
para encontrar una distribución admisible. La reacción mínima es
3.169,55 N, la presión media máxima 61,31 MPa y la utilización máxima de
fricción 0,878. Por tanto, este modelo conserva contacto y equilibrio
sin deslizamiento dentro de esa envolvente, con presión inferior a los
80 MPa de estudio. La envolvente histórica completa no queda acreditada.

Estos valores son capacidad del amarre, no fuerzas de corte de la ALB225.
Son el criterio cuantitativo contra el que comparar las cargas de esa
herramienta. No acreditan presión local máxima, deformación tras descarga,
resistencia del puente, actuadores o anclaje. La presión y el asiento
real sobre fundición requieren su comprobación antes de uso en planta.

Para el segundo lateral se conserva el apriete y se gira 180° alrededor
del eje vertical que pasa por X=−325, Y=0. No se toma el primer lateral
desbastado como referencia. La transformación es X′=−650−X, Y′=−Y, Z′=Z;
se verifica por palpado de referencias conservadas. Antes de girar, se
retira la punta hasta Y=400 mm. El cilindro que contiene pieza y útil
durante todo el giro tiene radio 362,112 mm; deja 35,388 mm hasta la
esfera estacionada y el resto del conjunto se extiende hacia el exterior.
Esta separación es analítica para todo ángulo, sin muestreo discreto.

La ficha oficial de HELLER HF5500 FLEX permite una comparación dimensional
con husillo horizontal HSK-A63 y mesa giratoria, conservando horizontal el
plano basal. Su plato y envolvente admiten el cilindro del útil; los datos,
fuente y límites están en la ficha del amarre. Es la comparadora de esta
alternativa, no una adaptación de la Eumach ni un cambio del resto de
operaciones. La prueba termina en el plano HSK y no representa el frente
de cabezal ni todas las partes móviles de máquina. El tiempo de giro,
palpado y carga no se descuenta del escenario existente.

#### Escenario de desbaste con reserva de 0,7 mm

El [recorrido de paso 1,8 mm](../data/fabricacion/recorrido-alb225-paso-18-fusion.json)
define 32 filas por lado y tres capas con punta en |Y|=91,5/91,0/90,7 mm.
Fusion comprueba los barridos y enlaces continuos sin invadir el sólido
final. Su rectángulo de centros está contenido en el ya comprobado con el
HDC y el útil CUL-LAT-DESB; conserva sus contactos. Se mantienen las
limitaciones del frente de husillo. Quedan 37.495,914 y 38.100,524 mm³ de
reserva en las bandas −Y/+Y, incluidas las zonas exteriores al barrido.
No se asigna ese resto íntegro a acabado ni a EDM. A diferencia del ensayo
histórico, el estado de entrada ya excluye la reserva basal de 3 mm y las
capas de ambos lados se encadenan sobre un único sólido intermedio.

La página impresa 35 del folleto NS Tool *End Mill Series for Aluminium
Vol.2* presenta una tabla conjunta ALB225 y ALB225-DLC. Para R2,5,
cuello de 50 mm y voladizo L/D≥10 publica 5.000 rpm, 1.500 mm/min,
ap=0,5 y ae=1,8 mm. Esto corrige la interpretación anterior de que no
existían condiciones para la variante sin DLC. El original queda archivado
mediante el gestor; la ficha del recorrido conserva huella, página y origen.

La propuesta académica conserva 5.000 rpm y limita el avance a
100 mm/min, con ap de 0,5/0,5/0,3 mm. Es una elección de estudio por carga
y flexión del voladizo de 70 mm, no una recomendación NS para esta aleación
y avance por diente. El cálculo usa la categoría Walter de aluminio fundido
con menos de 12 % Si endurecido, kc1.1=700 N/mm² y mc=0,25, como
aproximación para el T5 vigente. Las fuentes y el modelo están en la ficha
y en [calcular_desbaste_alb225.py](../scripts/calcular_desbaste_alb225.py).

El modelo escalar de viruta sobre un meridiano esférico estima hasta
62,98 N para su hipótesis de resultante. Dos dientes simultáneos, factor
de resultante 2 e inercia efectiva de la mitad de la sección llena son
hipótesis de sensibilidad, no cotas certificadas de fuerza o rigidez.
La carga estimada cabe en la envolvente del amarre. La flexión calculada
es 0,575 mm en las dos primeras capas y 0,367 mm en la última; cumple
el criterio interno de conservar margen dentro de la reserva. No acredita
picos por piel o interrupción, radio de filo, arado, estabilidad ni
deformación real. Por eso no se llega a la cota final ni se declara Ra.

El escenario da 16,544 h de proceso, 16,644 h de residencia y 16,977 h
de ocupación con preparación de lote uno. Incluye aceleración por segmento,
aproximaciones, retiradas, estacionamiento para el giro, un indexado y
auxiliares explícitos de estudio. El estacionamiento está en Y=400 mm,
fuera del cilindro de giro. Con 32 filas, el extremo final vuelve a
X=−560: el retorno entre capas es de 55 mm, no la diagonal del antiguo
barrido de 23 filas. Velocidades en vacío, aceleración, indexado y
auxiliares son hipótesis temporales identificadas, no medidas de máquina.

El recorrido queda en [recorrido-alb225-paso-18-fusion.json](../data/fabricacion/recorrido-alb225-paso-18-fusion.json).
El tiempo se recalcula con `scripts/uv.ps1 run --locked python
scripts/calcular_desbaste_alb225.py`. Este término de desbaste de una
alternativa parcial no se suma al escenario rectangular ni sustituye
CUL-01.3 completo. Los tiempos de semiacabado, acabado y bordes todavía
no constituyen una operación de ruta; no se les asigna cero.

El [estudio de acabado sobre ese desbaste](../data/fabricacion/acabado-alb225-fusion.json)
reconstruye tres capas de semiacabado, puntas |Y|=90,4/90,2/90,1 mm,
paso 0,6 mm y 93 filas, y una capa nominal final a 90,001 mm, paso
0,18 mm y 307 filas. Conserva el rectángulo, el montaje y los originales.
Los barridos y enlaces entre filas no invaden el sólido final; cuello,
mango y HDC hasta gauge siguen dentro de la envolvente comprobada.
El residuo recto baja a 29,466/30,703 mm³ y las bandas completas quedan
en 21.225,602/21.226,491 mm³, −Y/+Y. Son estados geométricos nominales,
sin incorporar flexión al sólido.

La partición residual localiza aproximadamente 729 mm³ por lado en la
banda inferior, 19.561 en la superior, 505 en el extremo X negativo y
401 en el positivo. La banda superior contiene los 304 mm³ del dominio
inclinado previo: no se suman otra vez. Las cajas y una discrepancia de
integración BRep de hasta 0,351 mm³ quedan en la ficha; no se oculta esa
diferencia ajustando volúmenes. Estas bandas necesitan recorridos propios;
su volumen no representa automáticamente material para EDM.

La criba incluye las crestas heredadas al calcular la penetración siguiente.
A 100 mm/min, el modelo estima 0,161 mm de flexión transversal en la
última capa. Esa magnitud no es directamente error normal del plano:
con eje Y normal al lateral, la flexión desplaza la esfera en X/Z. La
sensibilidad anterior de limitarla a 5 µm, que daría fz=0,098 µm, se
conserva como cálculo hipotético, pero no fundamenta por sí sola el
descarte de la herramienta ni una exigencia de avance tan pequeño.

El cálculo direccional separa compresión axial y acortamiento de segundo
orden por flexión. Bajo las mismas hipótesis de sección efectiva, módulo
y fuerza escalar, estima 0,448 µm de desplazamiento normal en la última
capa a 100 mm/min. Este valor tampoco acredita el error real: no incluye
portaherramientas, pieza, vibración ni fuerzas de filo. La limitación del
modelo escalar aparece además en la cobertura: si el desplazamiento Z
variase entre sus extremos de una fila a otra, el paso efectivo podría
alcanzar 0,502 mm y la cresta geométrica 12,612 µm, frente a la cresta
nominal de 1,621 µm. No son valores de Ra ni una predicción de que esa
alternancia ocurra.

Por tanto, la geometría nominal y la criba no bastan para adoptar ni para
descartar físicamente la ALB225 como acabado. El siguiente cálculo debe
resolver las componentes y su variación entre filas, comprobar cobertura
con desplazamientos y comparar una alternativa más rígida si reduce esa
sensibilidad. Los tiempos de avance submicrométrico son sensibilidades
matemáticas, no tiempos de ruta.

El recorrido queda en [acabado-alb225-fusion.json](../data/fabricacion/acabado-alb225-fusion.json).
El tiempo se recalcula con `scripts/uv.ps1 run --locked python
scripts/calcular_acabado_alb225.py`. Las comprobaciones incluyen firmas CAD,
estados encadenados, coincidencia del desbaste inicial, invasiones y balances.

La alternativa de mayor rigidez se concreta en la ALB225 estándar
01-00638-25001, tipo A, R2,5, longitud cortante 10 mm, mango Ø6 y
longitud total 80 mm. Su ficha y la criba resistente reproducible están en
[alternativa-alb225-estandar.json](../data/fabricacion/alternativa-alb225-estandar.json).
Las cotas y condiciones proceden del mismo PDF NS ya archivado, página
PDF 18, impresas 34–35: la fila estándar tiene condiciones propias y no
hereda las de cuello de 50 mm. Estas condiciones para A2017/A5052/A7075
no se adoptan automáticamente para AlSi7MgCu0.5 T5.

Cuando falte una cota exacta, se evalúa el inmediato superior como posible
aproximación, según el significado de la tabla, la familia de herramienta
y la variable considerada. No se adopta automáticamente ni se presume
conservador para todas las condiciones. Se conservan la cota real, la fila
de referencia y la justificación de transferencia. Para la alternativa
ALB225 de cuello de 25 mm, no seleccionada, la fila de 50 mm de la misma
familia y radio queda como referencia de estudio de un cuello más largo;
esa menor rigidez nominal no acredita por sí sola las condiciones para el
T5. Las comprobaciones dimensionales y de acceso conservan la geometría
real; carga, flexión y régimen de corte se evalúan por separado.

Con salida de 20 mm en el HDC, la inserción nominal sería de 60 mm,
dentro de sus límites axiales; el modelo ideal de flexión mejora lo
suficiente para justificar comprobar su acceso. No basta esa compatibilidad
axial para seleccionar el conjunto. La criba geométrica por bandas debe
resolver el espacio del HDC adelantado y la transición comercial de la
fresa, además del amarre y cabezal. Su estado y consecuencias quedan en
la ficha de alternativa; no cambia la herramienta del desbaste ni el
tiempo de CUL-01.3.

La [criba de 240 casos](../data/fabricacion/criba-rigidez-laterales-fusion.json)
identifica acceso funcional en −Y, Z=22,5…62,5 mm, con salida de 40 mm.
La [comprobación comercial adicional](../data/fabricacion/acceso-alb225-estandar-fusion.json)
incluye la transición completa dentro de Ø6 desde punta 10 mm y el HDC
hasta gauge 130 mm. Las cajas continuas quedan libres frente a preforma
y final para las partes no cortantes y frente al final para la activa,
incluida la retirada normal hasta punta |Y|=200 mm. La activa intersecta
material bruto, como corresponde al corte; no se interpreta como colisión.
Las envolventes también quedan separadas de las cajas del útil existente.

La [delimitación por subdominios](../data/fabricacion/dominios-acceso-estandar-fusion.json)
localiza el obstáculo del HDC en +Y: un saliente del extremo izquierdo,
hasta X=−546,419 mm, Y=145 mm. No bloquea todo el lateral.
La [ampliación comprobada](../data/fabricacion/ampliacion-acceso-laterales-fusion.json)
deja libres mango, HDC hasta gauge y retirada normal hasta punta200 en
Z=8,1…62,5 mm, X=−560…−50 para −Y y X=−513,9…−50 para +Y.
La caja de la esfera durante la retirada no invade el final. Se conserva
la salida de40 e inserción40 mm en el HDC. La franja izquierda +Y queda
fuera de esta cobertura; no se extrapola el acceso de la derecha.

El [recorrido parcial estándar](../data/fabricacion/recorrido-alb225-estandar-fusion.json)
reconstruye desbaste, semiacabado y acabado en esos dos dominios sobre
un sólido encadenado. Cada uno tiene tres capas de semiacabado a
90,4/90,2/90,1 mm, paso0,6 y 92 filas, y acabado a90,001 mm,
paso0,18 y 304 filas. La penetración incluye crestas y desplazamiento
normal modelado de la capa anterior, también el heredado del desbaste;
no se sustituye ese desplazamiento por flexión transversal. El BRep
sigue siendo nominal. Se eligen12.000rpm, primera capa a144mm/min y restantes
a192mm/min: se mantiene fz0,006/0,008 del escenario5000rpm y60/80mm/min,
sin atribuirlo a una receta NS para T5. Las12.000rpm sí corresponden a
la fila estándar NS. El folleto HELLER, página10, ofrece PC63i HSK-A63
con nmax12.000; se propone esa opción para la comparadora de estudio,
sin afirmar un pedido comercial confirmado ni representación del cabezal.
El PDF se incorpora al almacén C7 por el gestor y su huella queda en los
datos del recorrido. Cambiar rpm con igual fz conserva la carga de este
modelo escalar, que no modela efectos dinámicos, térmicos ni equilibrado.
La geometría del útil queda separada de las envolventes continuas.

El momento se refiere al origen del equilibrio del útil (−330,0,0), con
el brazo tridimensional completo: hasta280mm en X, además de Y y Z.
La cota anterior de235mm respecto del eje B no era suficiente. Se reduce
la primera capa para reservar por diseño20% de los20Nm del caso de amarre:
el modelo da hasta40,609N y12,246Nm. Esa reserva es un criterio adicional,
no una cota certificada de fuerzas reales.

El criterio de pieza es planitud 0,05 mm y posición ±0,10 mm; los 5 µm
anteriores eran una sensibilidad, no un requisito nuevo. Se asigna como
hipótesis la mitad de la planitud a desplazamiento normal, cresta con
variación transversal entre filas y reserva nominal. La última capa suma
0,003403 mm bajo ese modelo, frente a 0,025 mm de
presupuesto. Esto permite conservar la propuesta académica parcial;
no demuestra Ra, planitud descargada ni que los errores restantes estén
dentro de la otra mitad. El tiempo incremental se reproduce desde la
ficha del recorrido, con auxiliares explícitos, sin sumarlo al rectangular ni sustituir la
operación completa. Incluye tres cambios adicionales: desbastar y terminar
−Y; indexar sin soltar; desbastar y terminar +Y. El indexado ya está en
el escenario de desbaste y no se duplica. Residencia y preajuste con
recurso reservado se separan en los datos. Esta ampliación de cobertura
no pretende conservar el tiempo de la anterior banda central de un lado.
Las bandas quedan en21.768,112/23.793,836mm³. Dentro de los dominios
rectos desarrollados quedan28,997/26,433mm³ nominales, −Y/+Y; son
subconjuntos del residuo recto y no se suman otra vez al inventario.
La mayor parte del residuo sigue en bandas exteriores, no se asigna a EDM
sin descomponer su función y acceso.

Se ha ensayado también el extremo +Y con eje inclinado60° hacia+X,
salida54 e inserción26. Su envolvente queda libre en el final para
Z=40…62,5, pero interseca reserva de la preforma fuera del dominio recto.
No se adopta como recorrido: el acceso al final no demuestra una entrada
posible en el estado actual. La inclinación tampoco hereda el modelo de
fuerza del eje normal. Los resultados quedan en la ficha de ampliación.
El recorrido queda en [recorrido-alb225-estandar-fusion.json](../data/fabricacion/recorrido-alb225-estandar-fusion.json).
El tiempo se recalcula con `scripts/uv.ps1 run --locked python scripts/calcular_recorrido_alb225_estandar.py`.

#### Enlaces sobre vacíos comprobados

La [reserva objetivo](../data/fabricacion/reserva-objetivo-laterales-fusion.json)
identifica las dos caras planas por su geometría y conserva sus huecos.
El contorno exterior relleno se trata por separado para no descontar tapas
de preforma sobre bocas finales. También acredita 18 subrectángulos de
centros en los que una caja que incluye el radio de herramienta y el margen
transversal del modelo está vacía incluso frente a la preforma. Solo dentro
de esos subrectángulos se cambia el avance de barrido por enlace a
3.000 mm/min; no se desplaza la trayectoria ni se eleva el avance de corte.

[calcular_laterales_desarrollados.py](../scripts/calcular_laterales_desarrollados.py)
interseca cada segmento X/Z con la unión de esas regiones. Incluye parada
en las fronteras y aceleración de 100 mm/s²; si la subdivisión tarda más,
conserva el avance original en ese segmento. El modelo temporal sigue
siendo una aproximación de máquina con esos parámetros explícitos.
Los [tiempos desarrollados](../data/fabricacion/tiempos-laterales-desarrollados.json)
reúnen las fases CNC conocidas: 63,445 h de residencia secuencial y
63,862 h de ocupación con preparación. Se mantienen los cambios,
controles, giro y preparaciones de sus fichas; no se descuenta simultaneidad.
Son el término CNC parcial de esta alternativa, no el tiempo completo de
laterales ni una sustitución automática del escenario base.

El cálculo de [ruta](../data/fabricacion/tiempos-ruta-estudio.json), en
`alternativa_laterales_sin_ciclo_cerrado`, incorpora ya ese término CNC y
excluye CUL-01.3 base de su subtotal alternativo. Conserva las demás
operaciones de culata y separa residencia, preparación y fabricación de
electrodos. El trabajo EDM de varios recursos no se suma íntegro como
residencia de pieza; los términos sin tecnología o secuencia temporal
resuelta permanecen explícitos. El subtotal conocido no demuestra una
reducción de ciclo. La tabla de referencia y el cigüeñal no cambian.

#### Continuación EDM del residuo de los planos

Los [electrodos funcionales](../data/fabricacion/electrodos-laterales-fusion.json)
se dividen por lado en un cuerpo principal y otro para el rincón superior,
con salida oblicua de 45°. El cuerpo sin partir invade la pieza nominal;
la división forma parte necesaria de la propuesta. Los STEP propios se
conservan en el índice CAD. Gap de 0,01 mm y reserva frontal de 1 µm son
dimensiones de diseño a contrastar con la tecnología del generador, no
prestaciones medidas en AlSi7MgCu0.5 T5.

El [montaje EDM](../data/fabricacion/montaje-edm-laterales-fusion.json)
comprueba en Fusion las cuatro poses, el barrido continuo de 20 mm de
aproximación y retirada, la herramienta conductora frente al final y el
espacio del cassette, bastidor, placa, mango y una envolvente funcional de
cabezal. Se conserva el cassette con sus tres pares de contactos; se
reorienta y palpa fuera del tanque, con el electrodo completamente retirado.
La envolvente de cabezal es un requisito de admisión, no un modelo comercial
de GF. La comparadora FORM P600 queda condicionada a ese frente y a la
resistencia y retención del portaelectrodo y bastidor propios.

Se conserva esta continuación EDM para los cuatro dominios objetivo. La
admisión de electrodos se concreta en la comprobación enlazada a continuación:
el conjunto principal conformado de 44,574 kg deja 5,426 kg de margen respecto a los
50 kg generales publicados. El folleto archivado, páginas 20–21, limita a
25 kg el electrodo en mandril automático de los ejes C Standard y Accura;
ambos quedan excluidos para el principal. Se conserva la interfaz propia
no rotativa con cambio manual. La cota mesa–mandril de 150/600 mm lleva la
nota de configuración C-Axis Eco + System 3R Macro: el límite de 600 mm
ensayado en el modelo sigue siendo un requisito para la cadena axial propia,
sin acreditar su conexión con esa configuración comercial. La proyección
exterior completa por lado, antes de separar el rincón, es aproximadamente
389 cm²; no equivale al área
instantánea de descarga. El margen de masa y la ausencia de un límite
publicado de área no acreditan la tecnología del frente. Si esta exige
segmentar, habrá que actualizar electrodos, cambios y tiempos; no se
presupone que conserve el ciclo del frente completo.

La [comprobación EDM](../data/fabricacion/comprobacion-edm-laterales.json)
resuelve el balance de cuatro retiradas nominales: 39.667,104 mm³ en total,
incluidos 80,861 mm³ adicionales por el cuerpo conductor en la entrada.
Los 1.200 mm³ de los cuatro rebajes R6 están incluidos en el objetivo
principal, antes de restar el conductor; no se vuelven a contar como acceso.
Los prismas objetivo quedan sin reserva en el estado ideal y los seis
contactos conservan su huella completa. Esto no es simulación de descarga:
no demuestra que el gap real, desgaste o perfil afectado reproduzcan esa
sustracción, ni que todas las caras adyacentes deban mecanizarse. La
[cobertura de adyacentes](../data/fabricacion/cobertura-adyacentes-laterales-fusion.json)
asigna las 51 caras únicas por lado: 102 relaciones cara–lateral, con
86 entradas conservadas por coincidencia de hojas BRep, 10 de rebajes/endwalls
R6 al principal conformado, cuatro bordes al EDM lateral y dos cierres a
CUL-01.2. La cara del extremo compartida por ambos lados se cuenta en cada
relación, sin duplicar volumen ni tiempo. No quedan
adyacentes sin destino. Las paredes y radios de conductos conservados no
reciben una nueva operación ni un tiempo de corte inventado.

Los cuatro rebajes R6 desplazan su centro desde |Y| = 98 en la preforma
hasta 96 mm en el final; cada uno conserva 300 mm³ tras el CNC. La
ampliación conformada del principal reproduce esos frentes y protege sus
paredes extremas con gap más reserva de diseño. El barrido normal continuo
de 20 mm, sus retiradas y el montaje completo permanecen sin invasión
nominal del final ni del útil. Se mantienen las cuatro poses y los contactos,
con reserva R6 ideal nula. Es cobertura BRep; no simulación de descarga ni
demostración de gap físico.

La misma ficha divide cada uno de los cuatro dominios en siete estratos
normales al plano, 28 en total. Permite distinguir la proyección completa
de la sección media de reserva a diferentes profundidades. Volumen dividido
por espesor no es área eléctrica activa ni máximo instantáneo. La
partición conserva su no aditividad BRep, hasta 0,596 mm³, dentro del límite
de 1 mm³ utilizado en estas particiones; no la reparte entre estratos ni
sustituye el volumen objetivo original. Los cortes a 1 µm, 0,01 y 0,1 mm,
entre otros, son umbrales de inventario, no fases seleccionadas del generador.

El cálculo de amarre incluye 32.768 casos en cuatro orientaciones: peso
hasta 200 N, desplazamiento del centroide acotado por la retirada y una
envolvente simultánea de perturbación de ±100 N por eje y ±1 N·m libre.
La perturbación es una capacidad de admisión de estudio para lavado y
manipulación, no una fuerza EDM medida ni una carga nula por falta de
contacto. Con tres aprietes nominales de 5.000 N y las sensibilidades del
caso CUL-LAT-DESB se mantiene contacto sin deslizar; la presión media
máxima es 55,233 MPa. La comprobación no dimensiona anclajes, cunas,
portaelectrodo, puente ni deformación de la pieza.

Los subcasos CUL-LAT-DESB y CUL-LAT-EDM incluyen ya una
[definición elástica específica](../data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa)
sin ejecutar FEM: estados intermedios, materiales de hipótesis, contactos,
secuencia de precarga y mecanizado, cargas y geometría descargada a evaluar.
La cuota de planitud lateral es 0,009 mm conforme al protocolo de rigidez;
no se aplica al desplazamiento absoluto máximo ni se sustituye por la
presión o las reacciones del cálculo rígido. Se conserva la dependencia de
deformación descargada y de la rigidez del bastidor/interfaz propios.

El término `T_EDM_laterales` conserva volumen y montaje por dominio y
separa preparación, fabricación/control de electrodos, transferencia,
erosión por fases, limpieza, aproximaciones y control final. Las tasas Q
de desbaste y acabado permanecen sin valor hasta seleccionar tecnología
para T5/cobre, área de descarga y lavado. No se adoptan las tasas del
comparador 6061 como tecnología para este frente; el programa de planta
las usa únicamente en una sensibilidad explícita de predimensionamiento.
Tampoco se suma dos veces la transferencia
o preparación ni se interpreta ese término como cero. Si el electrodo
descarga sobre superficies previamente fresadas, su textura y geometría
deben controlarse tras EDM: el acabado CNC anterior no libera ese resultado.

Se incorpora además el comparador de Kuo et al. de 2017, en la ficha de
reserva. Su tabla 3 publica retirada de masa en mg/min y Ra de 8,6–14,4 µm
para otros pulsos y corrientes en 6061. No se introduce como caudal en
mm³/min ni se promedia con Shikur; tampoco fundamenta Ra 1,6 µm para T5.
Los 0,08 µm Ra de mejor acabado de catálogo de la FORM P600 no constituyen
un resultado de nuestro electrodo.

La planificación temporal reproducible se desarrolla en
`comprobacion-edm-laterales.json#/planificacion_temporal`. Como hipótesis
contable, asigna a fino los últimos 0,1 mm normalY de los planos principales,
los rincones y los cuatro rebajes R6 completos: 4.481,150 mm³. El grueso es el complemento del
nominal, 35.185,954 mm³; no se convierte la partición oblicua en avance
del ram ni el umbral en tecnología de acabado acreditada. Con Qg y Qf
efectivas en mm³/min, la residencia sin colas es
`586,432574/Qg + 74,685832/Qf + 4,716667` horas. Las Q incluyen saltos
y lavado internos; no procede volver a aplicarles un factor de tiempo.

Los 283 minutos auxiliares son hipótesis secuenciales: transferencia 15;
cuatro pares instalar/retirar electrodo con aproximaciones, 48; tres
reorientaciones externas, 30; cuatro palpados, 60; ocho actos llenar/vaciar,
80; cuatro limpiezas externas, 20; control final, 30. Se reserva la EDM
durante toda esta residencia, también al trabajar fuera del tanque.
La preparación previa propuesta es 90 min/lote de 20, o 4,5 min/pieza,
adicional a esa reserva y fuera de residencia. Fabricación y control de
electrodos pertenecen a otro recurso y siguen sin tiempo ni vida útil
cuantificados: excluirlos de residencia exige que estén disponibles antes
de transferir; de otro modo se añade su espera. No se asigna cero ni se
amortizan automáticamente por 20 piezas. Los cuatro cambios no cubren
reposiciones adicionales por desgaste. La residencia completa añade a
la base `T_reposiciones_por_desgaste` y `T_espera_electrodos` si proceden;
ambos términos quedan explícitos en la ficha, sin convertirlos en cero.

Tras ese control final se propone el retorno al centro CNC para terminar
cierres. Se asignan 15 min de manipulación como hipótesis separada, guardada
en `tiempos-laterales-desarrollados.json#/continuacion/retorno_EDM_a_cierres`
y sumada una vez en la alternativa de ruta. No se incluye en los 283 min
ni en la reserva de la EDM. Los 90 s de manipulación ya existentes en
CUL-01.2 conservan la carga/apriete locales del siguiente montaje, no ese
transporte entre recursos.

La malla Qg=10/20/30 y Qf=2/5/10 del JSON permite evaluar sensibilidad;
es arbitraria y no acredita capacidad ni un límite conservador. Por ejemplo,
20/5 produce 48,975 h de residencia y 49,050 h de reserva con preparación.
Se enlaza desde los cálculos de laterales y de ruta como planificación
condicionada, sin sustituir las cifras de los escenarios base CUL/CIG.
Los comparadores V/Q se calculan por estudio: Kuo se convierte con
2,7 mg/mm³ de densidad de 6061 (tabla 1 de Shikur). No constituyen un
intervalo que contenga el tiempo real ni una receta combinada.

Los electrodos, el frente R6, el montaje y la reserva objetivo quedan en
los STEP de `data/cad/herramientas/edm-laterales/` y en las fichas Fusion
de laterales. Los scripts de captura se retiraron. Se sigue con
`scripts/uv.ps1 run --locked python scripts/calcular_edm_laterales.py` y
`scripts/uv.ps1 run --locked python scripts/calcular_laterales_desarrollados.py`.
La propuesta lateral queda delimitada como CNC parcial más continuación
EDM conformada. Los estados, destinos de superficies, montajes, recorridos,
cargas de estudio y tiempo paramétrico están incorporados en sus fichas.
La tabla numérica base usa la esfera parcial medida como referencia; el cálculo
alternativo lo excluye una vez. No se adopta el ejemplo temporal ni se
presenta el cierre nominal como cualificación de la pieza o de una máquina.

| Parcela lateral | Resultado incorporado | Evidencia dueña |
| --- | --- | --- |
| Planos, huecos, bordes y rebajes | Estados CNC encadenados, cuatro retiradas EDM con R6 y reserva nominal objetivo nula; huecos de preforma comprobados antes de acelerar sobre ellos | `reserva-objetivo-laterales-fusion.json` |
| Superficies adyacentes | 51 caras únicas por lado, 102 relaciones con destino; paredes conservadas por coincidencia BRep, rebajes/endwalls conformados, bordes laterales y cierres asignados | `cobertura-adyacentes-laterales-fusion.json` |
| Conjuntos y transferencias | ALB225/HDC hasta gauge y útil funcional; cuatro conjuntos EDM con barrido continuo y reorientación fuera del tanque; sin añadir poses por R6 | Fichas de recorrido, amarre y montaje EDM |
| Cargas y deformación | Equilibrio, presión y contacto bajo envolventes de estudio; casos elásticos específicos definidos sin ejecutar FEM | `casos-comprobacion-amarres.json`, CUL-LAT-DESB y CUL-LAT-EDM |
| Tiempo de la alternativa | CNC calculado y EDM paramétrico por fases y recursos, con preparación, fabricación de electrodos, desgaste y esperas separados | `tiempos-laterales-desarrollados.json` y `comprobacion-edm-laterales.json` |

Las dependencias externas se conservan con esta consecuencia concreta:

| Demostración aún no disponible | Conclusión que impide | Operación o término afectado |
| --- | --- | --- |
| Perfil frontal del husillo y conexión real en HSK-A63, dentro de las separaciones por lado y herramienta calculadas | Adoptar una configuración comercial de máquina a partir de la envolvente funcional | Recorridos CNC; si el equipo no admite esa envolvente, revisar acceso y duración, sin un factor temporal genérico |
| Conexión propia al ram, cadena axial, resistencia y retención del portaelectrodo y bastidor | Homologar el conjunto de 44,574 kg; los mandriles automáticos de 25 kg quedan excluidos y la cota 150/600 mm no acredita la conexión propia | Cuatro poses EDM y sus transferencias; cambiar la interfaz exige revalidar esas poses |
| Solución elástica de los estados y contactos definidos, con control de geometría descargada | Acreditar cuotas de planitud/posición tras liberar el amarre; equilibrio rígido no es ese resultado | CUL-LAT-DESB y CUL-LAT-EDM, según los casos definidos; sin FEM ejecutado en este alcance |
| Tecnología T5/cobre con Q netas, gap, lavado, desgaste y acabado, y control superficial tras EDM | Adoptar Qg/Qf o demostrar Ra ≤1,6 µm, geometría e integridad superficial en la pieza | Tiempo EDM paramétrico y aceptación de laterales; los comparadores de 6061 y el Ra de catálogo no los sustituyen |
| Fabricación/control, disponibilidad y vida del juego de electrodos | Dar por disponibles los medios antes de transferir o amortizar su fabricación por una vida no comprobada | Recurso de electrodos separado; esperas y reposiciones explícitas, adicionales a la residencia base cuando procedan |

Como contraste tecnológico, [Tsai, Lui y Chen (2002)](https://doi.org/10.2320/matertrans.43.199)
estudian la influencia de las partículas de silicio en la tasa de retirada,
la rugosidad y el desgaste durante la electroerosión de aleaciones Al–Si.
Sus condiciones experimentales no acreditan tasas para la culata T5 ni su
acabado. El [catálogo ONA QXF](https://metalteam.pl/wp-content/uploads/2024/01/qx3.pdf)
anuncia un eje C opcional de hasta 50 kg; la tabla específica de la QX3F
indica, sin embargo, un máximo de electrodo de 25 kg con eje C y 50 kg
sin él. No demuestra que esa máquina admita el electrodo, el portaelectrodo
y la interfaz aquí modelados. Hay que aclarar la discrepancia y comprobar
el conjunto y la configuración concretos con el proveedor antes de adoptar
una máquina.

La [ONA NX4F](https://onaedm.com/products/die-sinking-edm/compact-nx4f/)
es otro comparador para estudiar la masa: publica 75 kg de peso máximo de
electrodo, mesa de 800 × 600 mm y cuba interior de 1.250 × 780 × 490 mm.
Estas cotas no acreditan la conexión ni la admisión del cassette en sus
cuatro poses; tampoco definen la huella instalada ni el ciclo para esta
aleación. Falta contrastar la cadena completa, recorridos, servicios y
condiciones de proceso antes de considerarla compatible.

Para el programa de planta se usa la FORM P600 como configuración de
estudio, con la interfaz propia no rotativa descrita arriba. El
[predimensionamiento](distribucion-planta.md#recuento-nominal-de-puestos)
explora una tasa del ensayo 6061 como aproximación explícita; no cambia
la falta de una tecnología T5/cobre cualificada ni la necesidad de verificar
el acceso y la cadena axial de la configuración propuesta.

Fusion reconstruyó también una [alternativa sin los dos acabados CNC](../data/fabricacion/alternativa-sin-acabado-lateral-fusion.json):
los estados finales ideales tras cuatro retiradas EDM tienen diferencias
booleanas nulas en ambos sentidos y conservan los seis contactos. La EDM
retiraría 43.919,396 mm³, 4.252,292 mm³ más que antes. Es una opción de
estudio; quedan por verificar la entrada del electrodo en la reserva nueva,
la tecnología de descarga, el desgaste y la deformación. El resultado
nominal no sustituye estos contrastes ni modifica los CAD de entrega.
La [comprobación de acceso](../data/fabricacion/acceso-sin-acabado-lateral-fusion.json)
no detecta invasión de la entrega ni del útil en las envolventes modeladas;
sin embargo, tras sustraer los barridos de los cuatro conductores quedan
728,333 mm³ del objetivo sin solapar. El modelo no incluye el gap: este
resultado no prueba que sea imposible erosionarlos, pero tampoco acredita
su retirada. Solo 13,353 mm³ del residuo intersectan las cajas R6. La
unión de extremos se contrasta con tres posiciones intermedias, sin probar
continuidad completa; el cabezal sigue siendo una envolvente funcional.
Al desplazar axialmente las envolventes 0,01 mm hacia la pieza se intersectan
613,161 mm³ del residuo y quedan 115,172 mm³ sin intersectar; a 0,1 mm, en
una sensibilidad independiente, se intersectan 679,131 y quedan 49,202 mm³.
No son pruebas de gap tridimensional ni demuestran que el remanente sea
inaccesible. La resta BRep del objetivo difiere 7,439 mm³ del balance de
volúmenes; la causa no está identificada y se conservan ambas cifras.

Para buscar una ruta de mayor producción, el catálogo de Gühring/Hollfelder
documenta en su página 23 una herramienta especial de dos filos PCD, diámetro
ajustable Ø27 mm, para conductos de una culata de AlSi10. Es un precedente
para estudiar herramientas de forma por boca; no define el perfil ni los
radios R6 de esta pieza, y no autoriza a mecanizar sus paredes. La fuente
está archivada con la huella `93a20691e5a55d58e156aa94524258d140d527db536f3abe8b75682a02b8e800`
en el [catálogo de fuentes](../data/fuentes/catalogo.json). Antes de asignar
un ciclo hay que comprobar la geometría y el acceso de una herramienta
propuesta sobre los estados de estudio.

Como primera [criba geométrica Ø27](../data/fabricacion/criba-planeado-lateral-27-fusion.json),
Fusion ha barrido una envolvente cilíndrica hipotética en dos franjas de
cada lateral. Su unión intersecta 57.809 mm³ de reserva en las bandas
definidas sin invadir nominal ni útil modelados; una tercera franja invade
el nominal y se excluye de esta envolvente. El cilindro no representa los
filos ni demuestra la retirada real, ni la intersección del cilindro prueba
por sí sola que toda herramienta real choque. Los cuatro tramos suman
1.840 mm por capa; faltan herramienta, acceso del conjunto, enlaces,
capas y mecanizado del resto. La criba parte de preforma con base planeada,
no del estado de la alternativa CNC–EDM: no se suman sus volúmenes.
En Z = 60 mm, dos [tramos separados](../data/fabricacion/criba-tramos-z60-lateral-27-fusion.json)
evitan la intersección volumétrica del cilindro con el nominal: centros X
de −540 a −347 y de −293 a −84 mm. Añaden idealmente 35.861 mm³ a la
retirada de las dos franjas anteriores y dejan 17.582 mm³ por lado en la
banda estudiada. Las tres alturas suman 2.644 mm de tramos rectos por
capa. No se han medido holguras ni comprobado enlaces; el cilindro no es
una herramienta real ni la banda representa toda la reserva.
Con el avance hipotético usado para los dos primeros recorridos, añadir esos
tramos lleva la [duración recta ideal](../data/fabricacion/tiempo-criba-lateral-27.json#/con_tramos_z60)
a 18,89 s por capa, sin enlaces ni resto de operaciones.
Al encadenar idealmente esos tramos con las cuatro formas EDM, Fusion
obtiene el mismo estado EDM ideal de referencia y conserva los contactos; la retirada
EDM pasa a 29.326 mm³. Con las hipótesis anteriores, la [sensibilidad de
carga](../data/fabricacion/tiempo-criba-lateral-27.json#/EDM_ideal_con_z60)
da 622 EDM. Es una alternativa a las otras sensibilidades, no una suma;
los rectángulos publicados de la FORM P600 sumarían 5.351 m², antes de
comprobar accesos y servicios sin duplicar. No es una superficie de nave.
El corte efectivo, las conexiones entre tramos, la cobertura de electrodos
y la calidad siguen sin estar demostrados. La [criba de electrodos](../data/fabricacion/acceso-planeado-27-z60-edm-fusion.json)
deja 259,749 mm³ del objetivo sin intersección con sus barridos; el gap no
está modelado y no se concluye que ese residuo sea imposible de erosionar.
Como alternativa combinada, las doce capas de esfera Ø5 existentes se han
aplicado en Fusion después de las franjas Ø27 ideales: retiran 7.254 mm³
adicionales, frente a 79.077 mm³ en la secuencia esférica sin esas franjas.
La [ficha](../data/fabricacion/planeado-27-z60-bola-laterales-fusion.json)
conserva el detalle y una diferencia de 0,400 mm³ entre retirada global y
reducción de reservas en bandas, sin causa atribuida. Menor volumen no
demuestra menor tiempo: no se han omitido trayectorias ni enlaces. Las
interferencias del conjunto contra el útil y la calidad del corte requieren
comprobación; las seis huellas conservadas no las sustituyen.
Como referencia cinemática, si se aplica el avance por diente de la
herramienta especial de catálogo a 12.000 rpm, los cuatro tramos ideales
tardan 13,14 s por capa. El [cálculo](../data/fabricacion/tiempo-criba-lateral-27.json)
no incluye aceleraciones, enlaces ni otras pasadas; las condiciones publicadas
corresponden a mecanizar un conducto de AlSi10, no estos planos. No es un
ciclo ni acredita la herramienta para esta operación.
Fusion encadenó las cuatro franjas ideales con los prismas y conductores EDM:
el [sólido final](../data/fabricacion/planeado-27-edm-laterales-fusion.json)
coincide nominalmente con la referencia y mantiene los seis contactos; la
retirada EDM ideal asciende a 65.187 mm³. Con la tasa y los auxiliares de
la sensibilidad anterior, el [balance exploratorio](../data/fabricacion/tiempo-criba-lateral-27.json#/EDM_ideal_posterior)
da 1.105 EDM. No se añade al escenario previo: lo sustituye como comparación.
El tiempo CNC de 13,14 s cubre solo tramos rectos ideales, y el modelo no
demuestra que el conductor cubra el nuevo objetivo ni la identidad del SAT
temporal en el instante de la medición. La secuencia sigue sin cerrar.
La [comprobación posterior de cobertura](../data/fabricacion/acceso-planeado-27-edm-fusion.json)
deja 439,143 mm³ del objetivo sin intersección con los barridos de los
cuatro conductores. De ese residuo, 13,353 mm³ intersectan las cajas R6;
la comprobación no modela el gap y no concluye que el resto sea imposible
de erosionar. Una traslación axial de 0,01 mm captura 323,971 mm³ del
residuo, pero no equivale a una prueba de descarga eléctrica.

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

Esta ruta define la secuencia de mecanizado de la tapa de culata a partir de la preforma inyectada a alta presión (`preforma-tapa-culata-estudio.step`), respetando la geometría final (`Tapa Culata.step`), el isostatismo y amarres cerrados en [`docs/diseno-fabricacion-estudio.md`](diseno-fabricacion-estudio.md) y los datos de corte de [`data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json`](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-tapa-culata-2026-11-08.json).

### Material y consulta ToolGuide

- **Material prescrito:** EN 1706 AC-46000-D-F, EN AC-Al Si9Cu3(Fe), inyección a alta presión, estado F.
- **Rótulo en CoroPlus ToolGuide:** `L-2630` bajo `Estándares de materiales → Nacional → UNE`, grupo `N1.3.C.AG`, dureza nominal `80 HB` (alias unívocos en pantalla: `EN AC-46000`, `AlSi9Cu3` y `G-AlSi9Cu3`).
- **Tool Library:** la cuenta no admite fresa y mandrino en un mismo ensamblaje. En *My workspace* quedan tres ensamblajes: `Tapa culata estudio 2026-11-08` (`436d6a16-3877-4797-803f-f397b254e29b`, fresa `R245-160Q40-12H` y plaquita `R245-12 T3 E-AL H10`); `Tapa culata mandrinado 2026-11-08` (`fa8324fd-8fa2-4ec0-89ff-5074a84ca717`, cabezal `C3-R824XS06-016`, barra `CXS-06-06 030TC05` y plaquita `TCEX 05 01 01L-F 1125`); y `Tapa culata mandrinado CXS-06-08 030TC05` (`a1b70265-1aff-4f37-a823-d4adc880fec3`). La captura [`toollibrary-tapa-culata-lista-2026-11-08.png`](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toollibrary-tapa-culata-lista-2026-11-08.png) muestra el segundo abierto y el nombre del tercero.

### Operaciones y parámetros de corte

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

La captura de Tool Library enseña el cabezal, la barra `CXS-06-06 030TC05` y la plaquita `1125` montados en `Tapa culata mandrinado 2026-11-08`. La barra `CXS-06-08 030TC05` está en el ensamblaje de al lado.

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
La [estimación tangencial del torneado](../data/fabricacion/cargas-torneado-ciguenal-preliminares.json)
incluye la excentricidad en el momento y explora el ángulo de desprendimiento.
Usa como referencia una resistencia específica de una categoría nominal de
330 HB, fuera de la ventana hipotética de compra: no es una propiedad del lote
ni una cota de fuerza. Faltan las otras componentes, los picos y la definición
del montaje para ejecutar los casos de amarre.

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
| 3 · CUL-01.3 | CoroMill 245 Ø76 en bocas F004/F251 y fresa de mango Ø25 en extremo; amarre CUL-A | CUL-A | 62,7 / 206,7 |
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

Para los **laterales**, se dimensiona el proceso sobre la hipótesis de suministro
en que la fundición conserva los rebajes R6 y las reservas quedan localizadas
en los planos de junta de las bocas de gases F004 y F251. La comprobación geométrica
de acceso en Fusion demostró que el planeado con CoroMill 245 Ø76 mm (`RA245-076R25-12H`)
no presenta colisiones en el tramo de bocas (X = −510…−50 mm, pasadas 2 a 8), con
25,369 s de corte por lateral según [ToolGuide con Ra de estudio](../data/fabricacion/fuentes/planificacion-procesos/corte-recomendaciones/toolguide-lateral-ra-2026-11-02.json)
(50,738 s total ambos lados para desbaste y acabado). En el extremo izquierdo (X = −566…−510 mm),
donde la proximidad a la pared de distribución impide la entrada del plato Ø76 mm,
el desahogo local se ejecuta con fresa de mango CoroMill Dura Ø25 mm (`1K233-2500-200-NB H10F`)
en dos pasadas (12,0 s total para ambos lados), sumando 62,738 s de proceso.
Los auxiliares en el amarre CUL-A suman 144 s (aproximación 40 s, rotación B 180° 20 s,
cambios de herramienta 24 s, palpado 60 s, sin manipulación adicional al estar ya
fijada la culata desde CUL-01.2), resultando en 206,738 s de residencia por pieza.
El barrido microscópico anterior con esfera Ø5 (172.768 s) y la electroerosión EDM completa
de laterales quedan como antecedentes de contraste descartados por sobreingeniería frente
a un proceso automotriz viable.
Las comprobaciones geométricas de acceso previas se conservan como referencia histórica;
no dimensionan la ruta de entrega ni la dotación de la planta.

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
Su envolvente es la que contiene la estación M-R1 medida con la brida de
Ø80 mm: entre platos ≥900 mm, volteo sobre bancada mayor que Ø523,555195 mm,
volteo sobre carro ≥380 mm, dos lunetas de anillo Ø180 mm con carcasa
Ø240 mm y la estación M-R1. El mínimo previo de volteo sobre bancada ≥520 mm
no contiene ese relevo. El sólido completo pide más de Ø523,555195 mm de giro
libre y deja 103,738276 mm³ de la brida Ø80 fuera del cilindro de radio
260 mm, según el [exceso medido](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/exceso_radio_260).
Una lectura del mismo sólido en Fusion 2706.1.17 da un radio de 261,777613 mm,
dentro de la tolerancia de punto del modelador, y no cambia esa cota. Una
brida de Ø69,650 mm cabría en el cilindro de radio 260 mm y no sustituye la
brida medida. Los 350 mm eran la cota de la pieza sola y no contienen platos,
contrapesos ni la estación M-R1. El acceso de herramienta sigue pendiente.
Ninguna ficha comercial queda seleccionada. Las dos pasadas de los apoyos siguen siendo una hipótesis de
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
concretada. AFM requiere guiar el flujo y demostrar retirada del medio, protección
de muñones y limpieza; por ello no se usa para el tiempo base.
[Extrude Hone](https://www.extrudehone.com/industry/deburring-the-art-of-removing-burrs/)
fundamenta esa alternativa, sin cualificarla para esta pieza.
[Kempf HSD](https://www.kempf-tools.de/en/Tools/Deburring-Tools/Force-Controlled-Deburring-Tools/HSD-High-Speed-Deburring/)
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

La [definición operativa de casos](../data/fabricacion/casos-comprobacion-amarres.json#/definicion_operativa)
relaciona todas las filas con pieza/estado, localización, apoyos, aprietes,
cargas y posiciones críticas. Las cargas nuevas son supuestos explícitos
con componentes axiales/radiales/tangenciales, no fuerzas medidas ni un kc
trasladado de barra a forja. Las componentes se proyectan a ejes globales;
se suma r×F una sola vez. Se conserva sensibilidad a ambos sentidos,
fricción y precarga. El caso V no representa torneado, rectificado o voladizos.
CIG-EXT y CIG-TOR conservan sus hipótesis de fuerza y no reciben las de
CIG-EXC ni la fuerza específica de 330 HB. El equilibrio rígido de esas
hipótesis, junto con CIG-DEB, CIG-TAL, CIG-TERM y CIG-RECT, está en
[equilibrio-amarres-ciguenal.json](../data/fabricacion/equilibrio-amarres-ciguenal.json).
No acredita capacidad. El contorno de forja del proveedor sigue sin medir.
El asiento de estudio está en la preforma PF-CIG-02: brida Ø156×19,7 mm,
presión media 2,072 MPa, y nariz Ø36×40 mm, presión media 4,421 MPa. Cada
mordaza cubre 90°. El par de ese asiento sigue abierto. Sobre los extremos
ya mecanizados, el tope de
2 500 N cubre la axial mayorada de 1 000 N y la fricción a μ = 0,10 cubre
el sentido opuesto. En CIG-TOR el par mayorado es 193,8 N·m sobre el apoyo
de premecanizado Ø64,6 mm. A μ = 0,10 los dos platos suman 141,0 N·m y no
lo cubren; a μ = 0,15 suman 211,5 N·m y sí. Un plato a μ = 0,10 aporta
1 500 N axiales y no cubre los 2 000 N mayorados; los dos platos sí. Las
dos lunetas igualan la radial mayorada de 3 000 N y no dejan reserva. El
patín de estudio es un cuadrado de 20 mm, el ancho del anillo excéntrico:
3,75 MPa con 1 500 N y 2,5 MPa con 1 000 N. No es un patín medido y la
precarga no se sube. En
CIG-RECT el par mayorado es 32,0 N·m en el Ø64 mm nominal y 30,0 N·m en el
Ø60 mm. A μ = 0,10 los dos platos suman 94,0 N·m; la nariz sola aporta
17,0 N·m y no cubre el par del apoyo. Una luneta de 1 000 N no cubre la
normal de muela de 1 500 N. El caso no fija cuántas lunetas hay, así que
no se suma un par. En CIG-TAL las dos V a μ = 0,10 suman 960 N y no cubren
el avance escrito de 1 358 N. El tope de 2 500 N cubre la componente X
máxima, 926,412 N. En CIG-DEB la fricción de una V a μ = 0,10 es 480 N y
cubre, por separado, el corte mayorado de 54 N y el chorro de 50 N. La
guía de UT-CIG-DEB-01 se diseña con el muelle en la dirección del contacto.
Los 40 N son la consigna del muelle: el rozamiento no está medido y la
inducción no se libera. CIG-TERM
deja en cada secuencia ocho apoyos radiales y reacción axial nula en el
extremo libre. Los 5 000 N y el chorro de 200 N no entran: 0,45 MPa no es
una fuerza y el peso no se reparte. CIG-EXC conserva su cierre y no se
recalcula. Esos casos elásticos están escritos y no se ejecutan.

La búsqueda de fichas del 2026-11-06 está en
[busqueda-huecos-catalogo-2026-11-06.json](../data/fabricacion/busqueda-huecos-catalogo-2026-11-06.json).
Esas fichas no miden el forjado del proveedor, el patín ni el rozamiento
del talón, y no dan la ducha ni la tasa de electroerosión. Atling da a la luneta AX7 un agarre
de 45–320 mm y un rodillo de Ø62 mm; eso no es el contacto con el muñón.
Röhm da a la mordaza blanda AB de plato 125 una longitud de 62 mm, una
altura de 38 mm y un ancho de 26,5 mm; es la cota de la mordaza, no el
agarre de esta forja. Kempf, en el GMO, deja que la fuerza del muelle
determine en gran parte la rebaba y publica conductos desde Ø0,8 mm; no da
40 N ni guía ni rozamiento. Una segunda búsqueda con Exa abre el
folleto ALFING BAZ-2: vigila el caudal de temple y publica 700 mm, 200 mm
y 30 kg, sin orificios ni dirección, y esa longitud no cubre la caja de
726,7 mm. El catálogo ONA CS-HS muestra cobre sobre acero y Ra 1,00 µm,
no esta culata ni una tasa. La residencia de electroerosión lateral sigue
vacía. El peso y la deformación tras la descarga quedan para otra parte.

La deformación de la característica que queda tras descargar sigue sin
calcular. El protocolo del JSON fija propósito del FEM donde haga falta,
estados, condiciones de contorno, salidas, equilibrio, refinamiento y
sensibilidad. No se han generado mallas ni resuelto esos modelos. Los medios disponibles
y la licencia Ansys no acreditada constan en el contexto; no se trasladan
mallas de la culata anterior. Ningún útil se declara capaz.

Cada operación tiene cuatro auxiliares separados. Los intervalos 0,8–1,5
veces el nominal exploran duración, sin cubrir colisiones ni errores de modelo.
Preparación se reserva por fila y se amortiza en lotes de lanzamiento de 20
para recursos individuales; en lavado CIG el lote es seis. Se conserva
preparación independiente incluso cuando compartirla pudiera reducirla.
El resultado de tiempos no selecciona dotación industrial ni personal.
El [recuento de estudio por puesto](distribucion-planta.md#recuento-nominal-de-puestos)
usa estas residencias y conserva sus términos abiertos.

La suma que consume el barrido parcial medido de culata es 176889,146 s; queda reserva lateral sin retirar. No es la
alternativa lateral: su subtotal conocido queda en el resultado, sin
residencia de electroerosión, y ese término sigue abierto. La suma del
cigüeñal que consume el premecanizado desarrollado de CIG-02M es 12028,885 s.
Con el R de estudio, 26664,863 s, da 38693,748 s. El antecedente secuencial
que todavía llevaba la fila axial es 6631,741 s y no se suma. Tampoco entra
la residencia de 6732,099 s del acabado a Ø60,0 mm: su corte de más es
758,266 s, no un segundo premecanizado. La preparación amortizada añade respectivamente 465 y 1020 s/pieza
de ocupación equivalente distribuida entre recursos, no residencia de cada
pieza en la primera tanda. El lavado CIG ocupa 202 s por ciclo de seis:
residencia de cada pieza 202 s y ocupación específica 33,67 s/pieza. Para
llegadas equiespaciadas cada a segundos, la espera de formación de lote es
2,5a de media y 5a máxima; no se fija a ni se simula la planta. La ocupación
por recurso se conserva en el resultado, sin sumar máquinas distintas como
si fueran una sola ni convertir residencia en cadencia.

La estimación cubre recepción, corte, manipulación y controles propuestos,
desbarbado, inducción/temple, rectificado, equilibrado, lavado y salida;
no cubre colas, retención ni transporte interpuesto no definido. El límite
dominante de culata es acceso/tiempo lateral; el de cigüeñal incluye montaje
excéntrico, control interior, receta térmica y R. Son propuestas utilizables
para continuar el estudio, con adopción en planta bloqueada por esas comprobaciones.

Recalcular desde las entradas y las fuentes guardadas:

```powershell
& scripts/uv.ps1 run --locked python scripts/calcular_ruta_completa.py
```

Los subtotales parciales anteriores conservan su función de antecedente;
no se suman otra vez al escenario. Este desarrollo incorpora las seis
intenciones del encargo como propuestas y escenarios condicionados, sin
atribuir resultados físicos, cerrar FEM o modificar los requisitos.

## Desarrollo pendiente del montaje excéntrico CIG-02M

La [lectura específica en Fusion](../data/fabricacion/geometria-montaje-excentrico-fusion.json)
reidentifica preforma y objetivo por cuerpo, caras y volumen; los originales
no se modificaron. Hay dos fases de eje colineales, 0/180/180/0; las cuatro
orientaciones de carga de CIG-EXC no son cuatro fases distintas. El tramo
cilíndrico de cada muñequilla mide 38 mm; eso no acredita hombros, radios ni
acceso del portaherramientas.

La [comprobación reproducible](../data/fabricacion/comprobacion-montaje-excentrico.json)
compara las firmas y ordena las cuatro muñequillas por X.

`estudio/estados-ciguenal-hipotesis/` conserva cinco STEP y un F3D con los
estados hipotéticos de entrada CIG-02M y tras cada muñequilla. Propiedades y
pruebas están en `estados_hipoteticos`. Conservan los extremos y enlaces de
la preforma: no constituyen preparación vigente ni sustituyen los originales.

La serie anterior de propuesta A se conserva en
[estados-ciguenal-propuesta-A](../data/cad/estudio/estados-ciguenal-propuesta-A/estados-propuesta-A.f3d)
y en sus cinco STEP. No es la serie medida en `estados_propuesta_A` ni se suma
a sus masas.

La propuesta A tiene cinco estados derivados con preparación y cajeras,
entrada y salidas de muñequillas en orden 1→4→2→3. El conjunto vigente está en
[reserva-local](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/estados-propuesta-A.f3d)
y sus cinco STEP. Propiedades y pruebas están en `estados_propuesta_A` del JSON
de geometría. H0–H4 anteriores se conservan como antecedente funcional de la
criba B y de sus masas; no son los estados de esta propuesta ni se suman.
Las masas nuevas usan 7.800 kg/m³ homogéneos; centros e inercias están en
el JSON dueño. Cada reimportación devuelve un sólido conectado y conserva
el objetivo por diferencia booleana vacía. La diferencia de volumen máxima
es 17,356 mm³ (4,72×10⁻⁶ relativo); no se afirma identidad exacta del STEP.
SHA-256 comprueba originales intactos.

La preparación propuesta pasa a Ø154 en brida X=[−658,7;−642], cara
X=−658,7, y Ø34 en nariz X=[−76;72]. Cuatro cajeras de 20×8×1,5 mm
abiertas desde esa cara, con centros transversales a radio 60, conservan
el objetivo. Son cotas de estudio, sin capacidad acreditada.
La [reserva de recepción](suministro-preformas.md#geometría-y-variaciones)
se mide respecto al objetivo: 1,20 radial y 2,40 axial después de descontar
variación y descentrado; no exige conservarla después de preparar.
Ø155/35 no garantiza limpieza en el bruto mínimo. Ø154/34 deja 0,20 mm
radial de saneado respecto a la envolvente mínima Ø154,4/34,4; la cara
−658,7 deja 0,40 axial frente al mínimo −659,1. Esto no demuestra limpieza
física: verificar recepción, alineamiento, piel e incertidumbre antes del uso.
La nariz deja 0,40 axial frente al mínimo 72,4. El tramo de contacto candidato
[32;72] mide 40 mm; las huellas cargadas quedan para B. No se añaden centros.

Los enlaces se recortan contra el offset exterior normal de 0,30 mm del
objetivo existente, dentro de ventanas limitadas al cilindro medido y
3,2 mm por lado en principales, 1,2 en muñequillas. Las ventanas exactas
y las pruebas de disponibilidad y conservación de reserva están en el JSON.
Los brazos fuera de ellas permanecen intactos. En cada ventana se prueba
que no falta material de esa envolvente antes ni después de retirar y que
la retirada no intersecta el objetivo. No se prolonga una pasada cilíndrica
sobre los enlaces. El radio cóncavo del objetivo es 1,5 mm y el offset deja
R1,2: SNMG r1,6 no puede terminar ese contorno. Intervención mínima de
estudio: mantenerla para desbaste cilíndrico y usar punta r0,8 para enlaces;
la geometría local permite el radio, pero mango, flancos y acceso completo
siguen pendientes en C. No se adopta aún una referencia comercial nueva.

Existe una excepción en la transición del quinto apoyo a nariz: al ampliar
la ventana hasta X=−77,3 faltan ya en la preforma 66,991 mm³ del offset.
La propuesta termina su ventana en X=−80,5 y conserva la transición para
CIG-02E. El final sigue contenido; no se acredita 0,30 normal allí ni se
modifica el requisito para aparentar cumplimiento. A cierra construcción,
propiedades y conservación geométrica en las ventanas; sigue abierta la
reserva/acabado de esa transición extrema y el presupuesto metrológico de
transferencia. La comprobación `transicion_quinto_apoyo` del JSON dueño
identifica un cono, no un acuerdo R1,5: preforma X=[−80,5;−76], R34,5→R30;
objetivo X=[−78;−76], R32→R30. Ambos siguen r=−x−46 mm.
La reserva normal nominal del cono final es cero. CIG-04 ordena no invadir
acuerdos: no se extiende aquí la reserva radial 0,30±0,05 del muñón ni
su Ra. El cilindro con reserva R32,3 encuentra ese cono en X=−78,3;
esa intersección geométrica no acredita una salida de herramienta.
Asignarlo a CIG-02E no resuelve el saneado: cualquier retirada sobre el
cono coincidente elimina objetivo. El usuario autorizó resolverlo por
criterio de ingeniería: se desarrolla reserva local para tornearlo, sin
cambiar el objetivo final. El derivado y su presupuesto se definen en
[suministro](suministro-preformas.md#reserva-local-de-la-transición-del-quinto-apoyo).
Se cierra el diagnóstico de reserva y alcance de CIG-04; no el acabado
físico ni A. La serie vigente de cinco estados incorpora ya esta reserva en
`data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/`; la anterior
se conserva. Se regeneran masas, centros e inercias en `estados_propuesta_A`
del JSON dueño. Cada estado y su reimportación conservan objetivo íntegro,
un sólido conectado y 21 puntos interiores de las normales del cono.
Originales verificados por SHA. Los cinco anillos ideales se recomprueban
contra los cinco STEP nuevos: las 25 intersecciones son vacías. Esta prueba
no acredita fijaciones, capacidad ni transferencia de referencias.

Tool Library, perfil default autenticado, permitió seleccionar SDJCR 2020K 07
(catálogo 5749569) y añadir DCMT 07 02 08-PM 4335 mediante su conexión CSW;
indica 1/1 insertos. La ficha del conjunto confirma RE=0,7938 mm,
ángulo 55°, espesor 2,38125 mm, círculo inscrito 6,35 mm, incidencia 7°
y ángulo de posición 93°. El catálogo del mango muestra sección 20×20,
longitud 125 y anchura funcional 25 mm. Es un candidato real de radio
nominal 0,8, compatible en tamaño con R1,2; no se hereda sin contraste
el avance del desbaste. La exportación STEP básica y detallada aparece
deshabilitada en esta sesión. No hay conjunto comercial importado ni
prueba de acceso de sus flancos, mango y torreta en Fusion. La criba propia
de envolventes, en `acceso_herramienta_local`, usa las cotas
guardadas del catálogo y dejó `reserva-local/herramienta-envolventes.step`;
no es CAD del fabricante. La esfera de punta r0,7938, separada 0,01 mm,
no intersecta el objetivo en 21 puntos del cono, cuatro puntos de muñequillas
y 28 de enlaces finales; tampoco la reserva en 17 puntos de enlaces R1,2
de H4 reimportado. Son muestras locales, sin barrido continuo ni entrada/salida.
Las cajas de plaquita y mango incluyen vacío por posición de punta y forma
de cabeza desconocidas y presentan intersecciones: no permiten demostrar
acceso ni concluir imposibilidad. Resultados y dimensiones en
`acceso_herramienta_local` del JSON dueño. El siguiente paso es reducir esas
envolventes con posición punta–cabeza comprobada y verificar recorridos sobre
los estados; la torreta sigue sin dimensiones ni conclusión de acceso.

#### Acceso con cabeza comercial y límite físico

La sesión autenticada de ToolLibrary permite recuperar el STEP detallado
del [SDJCR 2020K 07](https://toollibrary.sandvik.coromant.com/#/detail/catalog/5749569).
Se conserva el archivo original descargado y su SHA-256 en
`recorrido_sdjcr_comercial` del JSON dueño. Fusion verifica dos sólidos y
la esquina activa: ya no se depende de las cajas simétricas anteriores.
El STEP contiene una plaquita de referencia r0,396875; la elegida es
r0,79375 (0,7938 redondeado en la consulta anterior). Se obtiene su centro
conservando vértice teórico y tangentes. Esto ubica el mango; no demuestra
la geometría completa de la plaquita elegida ni su asiento bajo carga.

`recorrido_sdjcr_comercial` comprueba 6.960 poses de cabeza sobre
los cinco estados: intervalo cilíndrico parcial, aproximación y
retirada radial. No incluye los arcos de enlace ni pasadas de desbaste.
El diagnóstico del mismo JSON aísla la intersección con el objetivo
final, H4 y cinco anillos ideales y ensaya dos orientaciones físicas del
mismo mango. El caso M1, X=−526 mm, radio del centro de punta 31,09375 mm,
ángulo relativo 210°, intersecta el objetivo en 732,686 mm³ con la primera
orientación. La segunda orientación tampoco resuelve el recorrido completo:
el máximo contra objetivo sigue siendo 3.099,345 mm³ en cada muñequilla.
Este choque es de cabeza real contra material final y no un falso positivo
de caja ni una interferencia únicamente con bruto por retirar. El recorrido
ensayado queda rechazado. No se afirma que toda orientación posible del
conjunto sea imposible.

En el diagnóstico no hay intersección cabeza/anillos ideales en las poses
muestreadas. Los pasos son 30° y menos de 2 mm axiales; las entradas/salidas
usan cinco radios discretos. Una colisión aislada basta para rechazar esa
pose. La ausencia de colisión entre muestras no prueba barrido; no se
asigna una holgura continua sin distancia mínima y cota de movimiento entre
muestras. Faltan plaquita elegida, enlaces y montaje completo, incluida
torreta; C sigue abierta por impedimento físico demostrado en esta solución.

Corrección mínima propuesta: SDJCR/L 1212K 07, sección 12×12, WF16 y LF125,
con el mismo tamaño de plaquita DC..0702.., identificado en la tabla de
catálogo enlazada en el JSON. Reduce WF respecto al 2020 y permite estudiar
ambos sentidos sin cambiar la pieza. Es candidato, no sustituto validado:
requiere cotas de cabeza propias, acceso a ambos hombros y rigidez del mango
menor. No se reduce arbitrariamente la cabeza del STEP 2020 para declararlo
viable. La capacidad mecánica y los tiempos quedan condicionados.

#### Definición vigente de C y causa del fallo

La auditoría está en
`redefinicion_C` del JSON geométrico.
Sus entradas firmadas, pruebas y resultados únicos están ahí. Verifica transformaciones de ocurrencias
identidad en el STEP y el objetivo, y comprueba la transformación del centro
de punta en cada pose. No se ha encontrado un error de orientación o unidades
que explique las colisiones anteriores.

Sí se corrige su alcance: las caras cilíndricas objetivo miden 38 mm; los
ensayos anteriores excluían 1,2 mm por extremo sin fundamento geométrico y
sus aproximaciones partían de esos extremos interiores. Por tanto, eran
recorridos parciales. El choque interior conserva validez. La auditoría
recorre ahora M1 de X=−545 a −507 mm con paso de 0,5 mm y ambas orientaciones
en cada posición, a 30° angulares. En nueve muestras, X=−528 a −524 mm,
ninguna orientación queda libre durante la vuelta muestreada. No se afirma
que esos extremos sean fronteras exactas de una zona continua.

En X=−526 mm y 210°, la intersección de 732,686 mm³ queda en
X=[−503,500;−501,483] mm: invade la mejilla situada al otro lado del cilindro,
que acaba en X=−507. El mango se prolonga axialmente hacia esa mejilla cuando
la punta alcanza el centro del tramo. El fallo afecta a la cabeza/mango;
reducir solo el radio de punta no lo resuelve. La ubicación de punta r0,79375
se infiere del arco r0,396875 y las tangentes conservadas: sigue pendiente
confirmar la plaquita elegida como parte del conjunto, sin atribuir al STEP
una plaquita que no contiene.

La definición de cierre de C pasa a ser:

| Comprobación | Qué debe demostrar | Diagnóstico vigente |
| --- | --- | --- |
| C1 · superficies | Cilindros íntegros, ambos enlaces y reservas por operación; transición de CIG-02E separada | Cuatro cilindros identificados; en M1, rampa exterior (`E1+E2`), barrera neutra en las 9 capas radiales hasta H4, ascenso accesible por el acuerdo de H4 ($\theta \in [0^\circ,\,32,7436^\circ]$, $\xi^* = 0,649061\text{ mm}$) y volumen inaccesible en sombra bajo el techo $r = 32,60\text{ mm}$ ($222,011449\text{ mm}^3/\text{hombro}$) cuantificados en `c_pendientes_c1_c6_1212`, con traslación verificada a M4, M2 y M3 ($0,0\text{ mm}^3$ contra `state_out`) |
| C2 · conjunto | Plaquita elegida, asiento, cabeza, mango, salida y sujeción en el mismo sistema, con mano y giro compatibles | Conjunto comercial `SDJCR 1212K 07-S` (`5749426`) + `DCMT 07 02 08-PM 4335` (`7080700`, STEP oficial del fabricante importado en `reserva-local`) + tornillo `5513 020-03` (`M2.5`, llave `5680 051-02` `7IP`, $TQ = 0,9\text{ N·m}$) y fijación 3-2-1 del mango $12\times 12\text{ mm}$ ($L = 60\text{ mm}$) verificados en BRep con holgura $0,000000\text{ mm}$ en asiento basal, paredes a $7^\circ$ y cono del tornillo (`c_pendientes_c1_c6_1212`) |
| C3 · acabado | Acceso a cada punto para toda una vuelta y conexión segura entre corte, entrada y retirada | Con `DCMT 07 02 08-PM 4335` ($r_\varepsilon = 0,79375\text{ mm}$), cilindro $r = 30,00\text{ mm}$ hasta la barrera del collar de H4 ($\xi_{\text{prog}} = -0,161661\text{ mm}$) más conexión `R1+R2` al corredor $R_c = 33\text{–}100\text{ mm}$, y barrido completo $0^\circ\text{–}90^\circ$ del acuerdo $R = 1,50\text{ mm}$ frente a `ciguenal-estudio.f3d` ($0,0\text{ mm}^3$ de intersección en plaquita y mango) comprobados en `c_pendientes_c1_c6_1212` |
| C4 · desbaste | Pasadas intermedias: filo dentro del volumen a retirar, resto libre y material protegido intacto | Apertura/avance (`c4_apertura_filo_completo_1212`), rampa `E1+E2`, retirada `R1+R2` y relevo 3-2-1 (`c4_enlaces_retirada_relevo_1212`), más las 9 capas radiales hasta la barrera dura de H4, tramo accesible del acuerdo de H4, descarte de guiñada $\psi \in [4^\circ,\,6^\circ]$ y traslación BRep a M1, M4, M2 y M3 (`c_pendientes_c1_c6_1212`) comprobados; la [sombra reconstruida sobre los ocho hombros reales](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/sombra) mide 222,011448729 mm³ por hombro e intersecta 0 mm³ con el final |
| C5 · montaje | Paso frente a apoyos activos, carcasas, fijaciones y torreta; margen entre muestras o barrido | El [barrido medido de M-R1](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3), con útil comercial, cuello, bloque 3-2-1 y brida Ø80 completos, da 0 mm³ frente a los anillos activos y las cinco carcasas Ø240×20 en M1/M4/M2/M3. Holguras mínimas acotadas: anillos 26,390804–26,460140 mm; carcasas 16,726116–16,809510 mm; parte no cortante frente a toda fase de la pieza final 0,620680–0,630370 mm. La plaquita conserva el cierre C1–C4 y añade 405 poses vacías por muñequilla. Unidad funcional nominal; no torreta comercial seleccionada. El [registro de páginas del 2026-11-06](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/consulta_comercial) no trae plano de disco exterior, espesor y útil 12×12; Exa no estaba disponible en esa consulta |
| C6 · corte | Cargas y condiciones compatibles con material, perfil, salida y rigidez | Fuerzas de Kienzle en 3 componentes ($F_c, F_f, F_{p,\text{eff}}$ con efecto de radio de punta) y flexión del mango $12\times 12\text{ mm}$ ($E = 210\text{ GPa}$, $R_{p0,2} = 850\text{ MPa}$, $L = 60\text{ mm}$) cuantificadas en `c_pendientes_c1_c6_1212` ($\delta_b = 0,0185\text{–}0,0222\text{ mm}$, $\sigma_{\text{tot}} \le 24,09\text{ MPa}$, $SF \ge 35,3$ en $a_p = 0,25\text{–}0,30\text{ mm}$, y frontera del rompevirutas `-PM` frente a `-PF`) |

La unidad cilíndrica de desbaste de M1 ya está incorporada más adelante y
no depende de repetir esta auditoría. Los subcriterios técnicos de C1–C6
con el candidato `SDJCR 1212K 07-S` quedan cuantificados y cerrados en su
frontera geométrica y mecánica en `c_pendientes_c1_c6_1212` (al final del
bloque C4), conservando las verificaciones previas de estados y anillos sin
regenerar preformas ni modificar los requisitos de la pieza.

La alternativa concreta comprobada es **SDJCR 1212K 07-S**, catálogo
[5749426 de ToolLibrary](https://toollibrary.sandvik.coromant.com/#/detail/catalog/5749426),
con STEP detallado oficial conservado y firmado. Es distinta de la propuesta
anterior sin sufijo; no se le asigna automáticamente su WF16. El nuevo STEP
contiene una transformación de la plaquita respecto al mango, aplicada antes
de obtener la esquina activa. No se escala la cabeza del 2020.

La criba del JSON geométrico comprueba su mango contra objetivo
final en M1: 77 posiciones de paso 0,5 mm, 12 fases angulares y dos
orientaciones, 1.848 poses. Cada posición tiene una orientación sin
intersección en las muestras. Asignar una orientación a cada mitad, con
cambio en X=−526, también da intersección nula; hay muestras con ambas
orientaciones libres entre X=−537 y −515. Esto elimina el bloqueo de cabeza
del 2020 en la prueba comparable y convierte al 1212K 07-S en candidato
prioritario de C, cuyo cierre de detalle para C1–C6 se documenta en los
apartados siguientes.

#### Transferencia medible y aceptación de estudio A/C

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

La transferencia propuesta para B mantiene ambos extremos sujetos y el
giro parado mientras un soporte sustituto toma carga antes de retirar el
anterior. Medir el eje principal sobre dos apoyos premecanizados separados,
la posición axial respecto a la cara preparada y la fase por el vector del
eje principal al centro de una muñequilla. Ajustar y verificar en ambos
extremos la excentricidad y fase antes de girar; repetir tras indexar y
tras descargar. Para CIG-02E, tomar primero ambos apoyos y el tope axial,
verificar la transferencia y solo entonces liberar el extremo a cortar.
Esta es una secuencia condicionada: faltan contactos que permitan ejecutarla
y capacidad metrológica acreditada. El procedimiento y presupuesto propuestos
se concretan arriba; no se acredita repetibilidad.

La propuesta calculable de preparación y B está en `propuesta_contactos_B`
del JSON de geometría y `propuesta_B` de la comprobación enlazados arriba.

`propuesta_contactos_B` comprueba originales por SHA-256 y trabaja con cuerpos temporales. Sus
cotas Ø155/35 y cara −659,2 quedan como antecedente nominal de B,
sustituidas para los estados de A por la preparación anterior. No se
trasladan sus contactos ni resultados resistentes a las nuevas huellas sin
recomprobar. CIG-02E retira las cajeras antes de llegar al objetivo, después
de transferir eje y fase a los apoyos. La geometría no demuestra resistencia
del labio, saneado real ni repetibilidad.

El contraste externo propone Ø154,4/34,4: coincide con la envolvente mínima,
pero no deja saneado radial garantizado; por eso no se adopta. Tampoco se
adoptan reparto entre tres perros, tensiones supuestas 100/65 MPa, apoyo
único ni presupuesto de excentricidad con sumandos sin asignación unívoca.
Se mantiene el contraste conservador de un diente a par total y las parejas
de apoyo como hipótesis B, pendientes de equilibrio completo y resistencia.

La variante B usa discos partidos con alojamiento excéntrico del apoyo
principal: el rodamiento exterior gira sobre el eje de muñequilla y el
casquillo interior acompaña al eje principal a radio 44. Una transmisión
mecánica común impone fase con los platos; no se atribuye seguimiento a una
luneta fija. Se concretan cinco posiciones de anillo, ancho 20 y radio
exterior 90, con pared geométrica mínima y márgenes axiales guardados en
el JSON. Fusion da intersección nula anillo/pieza en los 25 pares de estado
y posición. Esto cubre solo los anillos ideales en posición nominal, sin
carcasas, cierres, transmisión ni herramienta. El agujero geométrico Ø64,7
deja 0,05 radial sobre Ø64,6: sirve para comprobar envolvente, **no es un
ajuste funcional acreditado**. Requiere casquillo regulable y verificación
del juego, deformación y fase; ese juego no puede adoptarse como error
aceptable de posición.

En orden 1→4→2→3, las parejas activas son apoyos 1–2, 4–5, 2–3 y 3–4.
Los restantes permanecen capturados pero descargados radialmente; el cálculo
no reparte la carga entre cinco restricciones rígidas. Las reacciones y
presiones proyectadas se calculan para los 6 kN de corte mayorado, sin
confundirlas con el equilibrio completo que incluirá peso, precarga e
inercias. En cada traslado: parar, retirar herramienta, mantener las dos
pinzas, cerrar la nueva pareja y verificar toma de carga antes de descargar
la anterior. Para reindexar 180°, descargar los anillos, mantener ambas
pinzas, ajustar solidariamente las excéntricas y volver a tomar carga;
verificar fase y eje en ambos extremos antes del giro. El bloqueo y la
medición de esa transmisión siguen sin representar: B permanece abierta.

El arrastre propuesto utiliza dientes axiales en las cajeras, con flancos
para ambos sentidos. Cada diente se contrasta con todo el par estático de
corte, usando el radio mínimo de su huella, sin asumir reparto entre dientes
ni platos. La presión media calculada no demuestra arrancamiento del labio,
resistencia del diente, fijación, holgura ni par de aceleración y frenado.
La precarga axial debe mantener el asiento en arranque y parada; no se
dimensiona a partir de esta presión tangencial. La dependencia siguiente
es resolver ese labio y la fijación junto con el ajuste del casquillo y la
transmisión común; aumentar el apriete no sustituye esas comprobaciones.

La fricción ideal sigue sin superar el corte supuesto: además de los
181,8 N·m en Ø60,6, la primera pasada en Ø65 exige 195 N·m con la misma
fuerza mayorada. Este último valor tampoco acredita el pico de entrada.
Un extremo aporta solo 72 N·m ideales; no se puede suponer reparto uniforme
durante arranque, frenado o pérdida de contacto. No queda descartada toda
variante de doble plato, pero ninguna está acreditada. El arrastre positivo
sobre exceso que retirará CIG-02E es una hipótesis que exige huella,
resistencia, contacto y retirada completa demostrados; no autoriza marcar
la pieza final ni añadir centros. No se aumenta el apriete para cerrar la
desigualdad. El recorrido orbital de un apoyo al eje principal sería 88 mm
en cada coordenada transversal, sin que ese recorrido dimensione su mecanismo.

Para reducir cambios de fase, puede estudiarse el orden 1→4→2→3 (numeración
por X creciente): dos cortes separados en fase A y dos en B, con una
reindexación de 180°. No es un torneado axial continuo entre muñequillas.
Cada traslado de apoyo y la reindexación requieren husillo detenido,
herramienta retirada y pieza sostenida por ambos extremos; antes de retirar
un apoyo debe estar establecido el soporte sustituto. Falta definir esos
contactos, por lo que esta secuencia aún no es ejecutable. Conservar
CIG-01→CIG-02A→CIG-02M→control y transferencia→CIG-02E. Antes de destruir
las referencias de extremo en CIG-02E, transferir fase y eje a superficies
premecanizadas verificadas. La reserva de rectificado no garantiza corregir
errores de posición. ±0,05° de fase equivale a ±0,0384 mm tangenciales del
centro de muñequilla a radio 44 mm; no es un presupuesto completo asignable
al ajuste. El reparto propuesto entre sincronismo, transferencia y descarga
está en `transferencia_referencias_AC`; falta acreditar su cumplimiento.

El contrapesado debe resolver fuerza y momento en dos planos para cada
estado, incluyendo platos móviles, mordazas y contrapesos. Igualar solo la
fuerza centrífuga de la preforma deja sin comprobar el par dinámico. Sin
desequilibrio residual, retención, contactos y curva de par no hay intervalo
de rpm admisible. CIG-EXC concreta las comprobaciones de equilibrio y
contacto previas al caso elástico; no se ha ejecutado FEM.

La consulta autorizada de fuentes primarias mantiene como alternativa de
estudio el giro sobre eje principal con seguimiento de herramienta:
[CMZ](https://www.cmz.com/en/eccentric-turning/) publica el principio, sin
límites que acrediten aquí excentricidad, aceleración, carga ni tiempo.
Las [lunetas especiales Morari](https://www.morari.it/home/en/special-applications/steady-rests/-special-steady-rest-for-crankshaft-machining)
no acreditan públicamente el seguimiento orbital requerido, y los centros
de [fresado NILES-SIMMONS](https://nsh-usa.com/niles-cm-crankshaft-milling-machines/)
son una familia a contrastar, sin compatibilidad demostrada con estos extremos.
La patente [US6973861B2](https://patents.google.com/patent/US6973861B2/en)
aporta un precedente conceptual, no un amarre comercial seleccionado.
La ampliación de fuentes identifica [HELLER RFK](https://us.heller.biz/machines-and-solutions/crankshaft-camshaft-production-systems/):
platos hidráulicos sincronizados para rotación y unidades de fresado que
siguen mediante interpolación lineal, con fresado exterior e interior de
muñequillas. Sustenta comparar ese proceso conservando el giro sobre el eje
principal; no demuestra la configuración para esta pieza ni la ausencia
de centros. La ficha del fabricante, consultada el 2026-11-04, publica
longitud y volteo máximos: RFK 10, 500 mm y 200 mm; RFK 15, 600 mm y 200 mm;
RFK 30, 1 250 mm y 290 mm; RFK 30-2-2000, 2 000 mm y 350 mm; RFK 30-2-4500,
4 500 mm y 485 mm. El fresado interior RFK 100/150/300 repite 500/600/1 250 mm
y 200/200/290 mm. Todas quedan por debajo de los 523,555195 mm de giro
libre medidos en el relevo. La [serie N20/N30 CM](https://niles-simmons.de/en/products/specialmachines/n20cm-n30cm/)
declara husillos sincronizados, hasta dos lunetas de CN y sujeción
personalizada. En la misma ficha, N20 CM admite pieza de 500 o 850 mm y
650 mm sobre la guía del carro; N30 CM admite hasta 2 400 mm y 780 mm sobre
esa guía. 850 mm de pieza no cubre los 900 mm entre platos. 780 mm de
volteo de bancada no publica corredera excéntrica de 44 mm, anillos Ø180 mm
ni la estación M-R1. El [fresado en duro](https://niles-simmons.de/en/substitution-of-grinding-processes-in-crankshaft-machining-niles-simmons-industrieanlagen-gmbh-introduces-new-technology-hard-milling/)
descrito por el mismo fabricante para N20 CM y N30 CM limita el círculo de
vuelo a 310 mm y la longitud a 1 350 mm, por debajo del relevo de este
conjunto. Ninguna de esas fichas
selecciona la máquina.

El [catálogo RÖHM](https://www.roehm.biz/fileadmin/content/pdf/products/en/06_Power_chucks_cylinders_steady_rests_2020.01_en_web.pdf)
describe el plato combinado KKHFR para cigüeñales, con mordazas retráctiles
y arrastre frontal, y platos de indexado para ejes excéntricos. Es una base
para concretar el arrastre candidato, sin demostrar que su huella se quede
en el material retirado ni que opere aquí sin centros. El balanceo en un
plano del [plato excéntrico HAINBUCH](https://www.hainbuch.com/fileadmin/Mediendatenbank/English/Service/Downloads/Installation-manuals/Chucks/Eccentric-Chuck/HAINBUCH-Eccentric-chuck-Adjustable-via-C-Axis-Installation-manual.pdf)
no se traslada al conjunto de dos platos y pieza. Ninguna referencia cierra
el balanceo en dos planos por estado. Estas fuentes no justifican elegir
entre las variantes por ciclo o coste. Antes de seleccionar, la propuesta
de proveedor debe identificar agarres sin centros y retirada de sus huellas,
soportes y cargas, movimiento y sincronismo, envolvente completa y curva
de par a las rpm propuestas. No se ha solicitado una oferta ni un ensayo.

Tool Library se comprobó autenticada el 3 de noviembre en el perfil default,
en la aplicación `#/home/v2`: bienvenida de usuario y dos conjuntos guardados
(broca de cigüeñal y lateral de culata), además del selector de herramientas
de torneado. Esto sustituye la limitación anterior de sesión en Tool Library;
no demuestra una selección para muñequillas ni exportación a Fusion. La
búsqueda exacta del portaherramientas devuelve una fila Released; sus
dimensiones de catálogo se conservan en CIG-02A de `operaciones-estudio.json`.
Se conserva como candidato de los apoyos CIG-02A el conjunto DSDNN 2020K 12
+ SNMG 12 04 16-PR 4425. La consulta guardada de un apoyo no acredita acceso
a hombros de muñequilla. CIG-02M usa el conjunto verificado SDJCR 1212K 07-S
+ DCMT 07 02 04-PM 4335. La plaquita R0,8 no entra en esa residencia.

El total del cigüeñal consume una vez la residencia de estudio hasta Ø60,6 mm,
5.973,833 s, dentro de `ciguenal_sin_montaje_excentrico_acreditado`. El resto
del escenario aporta 6.055,052 s y la suma integrada sin R es 12.028,885 s.
R de estudio, 26.664,863 s, la deja en 38.693,748 s. El tiempo adoptable de
CIG-02M sigue vacío. El antecedente secuencial de 6.631,741 s conserva la
fila axial de 144,689 s de corte y 576,689 s de residencia, y no se suma.
Los 6.732,099 s con acabado a Ø60,0 mm tampoco. Esos 5.532,099 s son el corte
total con acabado; la diferencia contra el premecanizado es el corte de
758,266 s. Esa pasada gasta la reserva que CIG-04 rectifica después de la
inducción. La máquina no queda cualificada y el FEM del montaje no se ejecuta.

## Cribas de los límites esenciales

Las entradas de estas cribas están en
[operaciones-estudio.json](../data/fabricacion/operaciones-estudio.json),
`limites_esenciales`; el script de ruta reproduce sus resultados. Fusion MCP
confirmó documento temporal, cuerpo, caras y volumen de las cuatro revisiones
de estudio. Las importaciones se cerraron sin guardar y queda el documento
inicial sin modificar. Los índices nuevos no sustituyen los de otras lecturas.
Tool Library mostró en la sesión T3 el conjunto lateral guardado con
AA3B05-40 25 101 y RA245-076R25-12H; sigue siendo el comparador que no
resuelve el acceso. ToolGuide abrió la selección de material, sin restaurar
un resultado de corte nuevo. Se conservan las consultas anteriores: no se
declara transferencia a Fusion ni compatibilidad de la esfera funcional Ø5.

En CUL-E-02, los planos en y = ±90 mm tienen 30.830,978 y 30.026,730 mm².
Son áreas recortadas de cara, sin los huecos; no son un dominio rectangular de centros de herramienta.
Con paso 0,1 mm y vf = 254,648 mm/min, A/p da 143.392,597 s de acabado
plano ideal. No incluye retirada de la reserva, contorneado, aceleraciones,
entradas ni transiciones. Este cálculo ideal no sustituye el tiempo parcial del barrido medido. Sigue elegida como
candidata la esfera Ø5 con las dos orientaciones documentadas; la cobertura
parcial no permite liberar el lateral ni su voladizo resistente. Completar
el sólido intermedio y las envolventes de husillo y amarre es desarrollo
geométrico adicional, no una corrección por factor de tiempo.

PF-CIG-02 da 30,313 kg con densidad uniforme de 7.800 kg/m³. Su centro de
volumen está prácticamente en el eje principal. Al desplazar el giro 44 mm,
vc = 120 m/min en Ø60,6 implica 630,317 rpm y aproximadamente 5.811 N de
desequilibrio sin contrapeso. La caja de la preforma da una cota conservadora
de giro de 292,985 mm de diámetro para la pieza sola: no incluye platos ni
contrapesos. No demuestra que el conjunto quepa en 350 mm.

El montaje excéntrico requiere lunetas de seguimiento orbital; una luneta
fija sobre el eje principal impide ese giro. Antes de cada cambio se detiene
el giro y se sostiene la pieza con ambos extremos; el muñón en corte queda
libre. La criba con Ft = 3 000 N, radio eficaz supuesto 32 mm y 15 000 N
por plato dejaba 144 N·m disponibles a μ = 0,15, por debajo de
2×3 000×0,0303 = 181,8 N·m. Ese contraste queda como antecedente. El cierre
vigente está en `comprobacion-montaje-excentrico.json`: el par de diseño de
las pasadas de C6 es 16,133 N·m y la fricción de un solo extremo a μ = 0,10
lo cubre, sin subir el apriete. La máquina no queda seleccionada. El [torneado excéntrico de CMZ](https://www.cmz.com/en/eccentric-turning/)
ofrece un principio alternativo de seguimiento de herramienta; no acredita
esta pieza ni permite seleccionar máquina o tiempo. Las rpm calculadas no
son un límite admisible. Los estados intermedios, contrapesado en dos planos,
sincronismo y barridos del útil siguen condicionando CIG-02M.

UT-CIG-DEB-01 sigue como candidato, sin liberar inducción. El estudio pide
un muelle de fuerza constante de 40 N desde el tope libre hasta 0,275 mm de
retracción. Guía, rozamiento y apoyo del talón no están definidos, así que
esa cifra no es la fuerza de contacto. El área del talón no es cota del
estudio. El calibre Ø4,95–5,05 y la probeta seccionada juzgarán pared y
filo; no demuestran esa cadena de fuerza. La entrada retiene el filo esos
0,275 mm, de modo que queda 0,05 mm dentro de la pared en Ø4,95 y el cuerpo
deja 0,125 mm en el lado excéntrico. En el cruce el talón pierde la pared, el
muelle lleva el filo al tope libre y el corte es al retroceder; al recuperar
la pared el filo vuelve a la holgura y sale. Esa relación es la geometría
pedida al útil; no está recorrida en pieza. La carrera axial cubierta por
4,2 mm vale para las cuatro redes y para los dos extremos de diámetro. Al
preparar cada cuchilla, y de nuevo si el husillo alcanza 0,135 N·m, la probeta
secciona 75,342°, 83,509° y 87,441°, con una entalla de 0,15 mm que la óptica
tiene que ver y otra menor que queda fuera de la silueta. La óptica pedida
enfoca 19,325–78,564 mm. Sus 5,319 píxeles teóricos para 0,15 mm cuentan el
muestreo si el contraste existe. Una rebaba adherida que no entre en la
silueta de esa pieza no la detectan ni la probeta ni el filtro. Cada
sentido exige al menos 0,385 L recogidos en 10 s; el aire filtrado ocupa
los 5 s siguientes y el papel seco es el
testigo. Esas comprobaciones añaden 40 s al banco y no están ejecutadas. El
tiempo de banco queda en 1014,133 s/pieza, auxiliares incluidos, sin duración
de retención. Un fallo de silueta, filtro, calibre, volumen, testigo o probeta
vigente deja la pieza fuera de inducción.
[COFA-X](https://www.heule.com/en/tools/deburring/x-bores/cofa-x) mantiene el
mínimo publicado Ø5: no cubre toda la ventana. No se adopta AFM sin flujo y
retirada de medio definidos.

El [revenido descrito por Bodycote](https://www.bodycote.com/what-we-do/precision-heat-treatment/hardening-and-tempering-atmosphere-vacuum/tempering/)
fundamenta ajustar propiedades después del temple, pero no ratifica 170 °C/2 h
para esta inducción localizada. La [ficha Ovako del 42CrMo4](https://steelnavigator.ovako.com/steel-grades/42crmo4/),
revisada el 2026-11-02, recomienda tras la inducción un alivio a 150–180 °C
en aire y no publica permanencia. [GH](https://www.gh-ia.com/processes/hardening/steel-crankshafts)
sitúa unos 10 kHz en muñequillas y apoyos y un revenido posterior sin
temperatura ni tiempo; sus ciclos de instalación no se copian.
[ROCHO QZCH150](https://www.rochoinduction.com/products/induction-hardening-system/crankshaft-hardening-system.html)
publica 150 kW, 1500 mm, giro 50–400 mm y 300 kg, sin frecuencia, y una
dureza comercial de 50–55 HRC que no sustituye 54–58 HRC. El cigüeñal de estudio es de coche. BAZ-2 y FAST-NG publican hasta 0,7 m
y 30 kg, así que la masa cabe y la caja de 726,7 mm no. La FLEX 1.5 queda descartada: su página de producto la presenta para
camión, autobús y agricultura, y este cigüeñal es de coche. GH y ROCHO quedan como comparadores. Ninguna ficha selecciona
la máquina. Caer en 54–58 HRC no omite el revenido.
R comprende carga, calentamiento, permanencia, enfriamiento y descarga.
La permanencia de ejemplo, tomada de la práctica general de revenido de
inducción, es de al menos 3.600 s a temperatura dentro de la banda Ovako.
7.200 s sería solo la hipótesis de 2 h y no se adopta. El
[cálculo de los tramos de horno](#datos-del-baño-y-del-horno) da
R de estudio = 26.664,863 s bajo sus condiciones explícitas. No es un
ciclo medido ni permite adoptar una ocupación R/B sin lote y recurso.
Los 9×10 s de temple y 180 s de enfriamiento continúan como hipótesis; no
demuestran manipulación segura. Tras el tratamiento se retiene si la retirada
necesaria sale de 0,15–0,45 mm; la profundidad austenizada no acredita d450.

Las sumas reproducidas son 285.474,369 s de residencia secuencial CUL y
12.028,885 s de CIG sin R, sin colas ni retenciones. Con R de estudio,
26.664,863 s, el cigüeñal queda en 38.693,748 s. El antecedente de
6.631,741 s no se suma. Preparación separada: 465 y 1.020 s/pieza
respectivamente. No se descuentan preparaciones compartidas: no está
definida una agrupación que conserve referencias y herramienta. Los casos
propios de extremos, torneado y excentricidad se conservan; el equilibrio
entre V no los sustituye. Su equilibrio rígido de hipótesis está calculado
y no acredita capacidad. La comprobación elástica permanece bajo el
protocolo de [rigidez](rigidez-amarres.md), sin ejecutar FEM. El diámetro
de agarre en bruto, el talón, el área de luneta, la ducha y la cualificación
de máquina siguen fuera de este cálculo. Esas dependencias impiden trasladar
los tiempos a planta.

## Datos del baño y del horno

El [cálculo de baño y horno](../scripts/calcular_bano_horno.py) dimensiona
la capacidad térmica del baño y los cinco tramos de R. Las
[condiciones](../data/fabricacion/condiciones-bano-horno.json) distinguen
datos de fuentes y elecciones de diseño; el resultado reproducible está
en `bano_horno` de
[soluciones-procesos-posteriores.json](../data/fabricacion/soluciones-procesos-posteriores.json).
Es un escenario calculado de una pieza aislada, sin seleccionar máquina
ni introducirlo en el modelo de planta.

**Identidad de la referencia y ámbito europeo.**
[UCON Quenchant A](https://www.dow.com/en-us/pdp.ucon-quenchant-a.85938z.html)
es un producto comercial de Dow, no un organismo norteamericano ni una
norma. Su manual aporta datos del fabricante: la procedencia del documento
no convierte esos datos en una aprobación regulatoria ni invalida por sí
sola su uso bibliográfico. Las propiedades deben corresponder al producto,
la dilución y la temperatura que se modelan, con unidades coherentes.

Hay referencias de fabricantes europeos, como
[RENOQUENCH QZS de FUCHS España](https://www.fuchs.com/es/es/producto/product/22775-RENOQUENCH-QZS-SERIES-THERMISOL-QZS-SERIES/)
y [THERMASOL de CONDAT](https://www.condat-lubricants.com/product/quenching-oils-polymers/heat-treatment-quenching-polymers/).
La existencia de esas gamas no demuestra equivalencia de rho, cp,
concentración o severidad con UCON A. No se trasladan las curvas de Dow
a otro fabricante por compartir la denominación PAG.

Para comprar, importar o utilizar el fluido en España deben revisarse
la ficha de seguridad vigente y las obligaciones aplicables al producto
y al papel de la empresa conforme a
[REACH](https://echa.europa.eu/regulations/reach/understanding-reach) y
[CLP](https://echa.europa.eu/support/mixture-classification).
Esta comprobación es distinta de citar una fuente técnica extranjera.
La referencia de propiedades no acredita el cumplimiento de un producto
todavía no seleccionado ni constituye por sí sola una norma de proceso.

**Baño.** Se conservan PAG al 5–10 %, inicio antes de 0,5 s y presión de
ducha 0,45±0,05 MPa del ejemplo de Shandong. FUCHS recomienda 25–40 °C
para medios PAG en *Quenching: Selection Criteria and Influencing
Parameters*, p. 7, sección 2.2.3; el original está registrado en C6 con
ID `6418f81b8b609575312d91f68777950d7cf9c8c83397ad6762c7958ab9cbcc83`.
Dentro de esa recomendación la consigna vigente es **30 °C**. El
dimensionamiento conserva dos ventanas de 5 K: el tanque no supera
**35 °C** y el retorno medio de 10 s no supera **40 °C**. Esas cotas
fijan el volumen y el caudal. No autorizan a iniciar el bloque de nueve
zonas a 35 °C. El inicio vigente de ese bloque es **30,7 °C como máximo**.
No se atribuyen al PAG los 30–35 °C que A3TS cita para PVP.

La energía por muñón es `E = q'' π D L t`, con el diámetro previo al
rectificado, 3,587 MW/m² y 13,102 s. Los nueve suman **3,520 MJ**.
Se dimensiona con 25 % de margen, **4,400 MJ**, sin descontar el calor
que retenga el núcleo. Se prescribe que el fluido tenga al menos
980 kg/m³ y 3.500 J/(kg·K): son límites de diseño asumidos, no propiedades
certificadas de una mezcla comercial. Para la peor zona y una ducha de
10 s se calcula `Q ≥ 1,25 E / (ρ cp · 5 K · 10 s)` y se redondea al
siguiente múltiplo de 10 L/min: **290 L/min por muñón activo**.
El salto medio de retorno de esa zona resulta 4,962 K; no se ha calculado
el pico instantáneo. La presión no se convierte en caudal.

La envolvente de propiedades se comprueba ahora contra una dilución
identificada: **UCON Quenchant A al 10 % en volumen**. Su manual de Dow,
p. 32 impresa (PDF 33), contiene curvas de calor específico y gravedad
específica de la solución. En 25–40 °C se leen límites gráficos
conservadores de 0,97 Btu/(lb·°F) y 0,995 de gravedad específica respecto
al agua a 60 °F. Tras convertir y redondear de nuevo hacia abajo, se usan
**4.000 J/(kg·K) y 990 kg/m³** para esta comprobación. Su capacidad
volumétrica mínima de referencia, **3,96 MJ/(m³·K)**, supera los
3,43 MJ/(m³·K) empleados para dimensionar. Se mantienen 290 L/min,
300 L y 25 kW; no se recorta el equipo con una lectura gráfica. El
manual está archivado en C6 con ID
`47f5859f73986b9efbb1a4c05c66a6b2da0b2f51dea69f5da827e9ad8e46b856`.

Esto fundamenta el balance para una referencia de dilución, sin
certificar cualquier PAG genérico ni seleccionar UCON A para el proceso.
La tabla 11 del mismo manual, p. 22, recomienda generalmente menos de
20 psig (0,138 MPa) para spray abierto indirecto y advierte que la presión
excesiva puede retirar la película. El propio texto permite variaciones
según instalación, pero **no ratifica 0,40–0,50 MPa para este producto**.
Esa compatibilidad debe resolverse antes de adoptarlo como fluido; no se
cambia silenciosamente la presión del estudio. Las recomendaciones de
tanque de 5–8 minutos de caudal se refieren allí a inmersión, no a esta
ducha abierta.

El reparto calculado mantiene **una sola zona activa**. Cada fila de
`bano_horno.bano.zonas` identifica su caudal mínimo, el caudal por unidad
de área y la cobertura axial requerida `L + 3 mm`: llano y 1,5 mm a cada
lado. Este último margen de cobertura no se añade a la energía del llano;
en el extremo con cono es holgado respecto a los 17 acuerdos medidos.
Diez segundos a 60 rpm son diez vueltas, sin que eso demuestre película
continua ni homogeneidad de impacto. Este reparto no obtiene h(T). La
referencia de estudio usa cuatro salidas en un solo cabezal activo; está
especificada en la configuración de catálogo de abajo y no cualifica la
película.

La peor zona exige **287,805 L/min realmente entregados** frente a
290 L/min del redondeo. Solo queda un **0,757 % de déficit admisible de
caudal total** bajo las propiedades conservadoras del dimensionamiento;
no es una tolerancia de desuniformidad local. La capacidad volumétrica
mínima necesaria a 290 L/min es 3,404 MJ/(m³·K). Si la indicación de caudal
tuviera un 5 % de incertidumbre relativa, habría que prescribir al menos
`287,805 / 0,95 = 302,952 L/min`, redondeados a **310 L/min nominales**.
Ese ejemplo no modifica el caudal mínimo térmico ni selecciona bomba o
caudalímetro: especifica qué prestación debe demostrarse en la ducha
activa. Un caudal indicado de 290 L/min sin su incertidumbre no acredita
el mínimo entregado.

El volumen útil sale de `V ≥ 1,25 ΣE / (ρ cp · 5 K)`: **256,583 L
mínimos y 300 L de diseño**. Aun sin enfriador, una pieza elevaría el
tanque bien mezclado 4,276 K desde 30 °C, por debajo de 35 °C. Se exige
**25 kW útiles de extracción térmica**, frente a 24,447 kW calculados
para recuperar los 4,400 MJ en 180 s. Son capacidad útil de tanque y
potencia térmica, no volumen geométrico con resguardos ni consumo
eléctrico de un equipo seleccionado. Se conservan los 9×10 s y los
180 s del escenario; el balance no demuestra que sean una curva de
temple suficiente para obtener HRC o d450.

Se comprueba además el balance transitorio del tanque con las nueve
energías, 13,102 s de calentamiento, 10 s de ducha y 20 s de indexado por
zona. El nodo supone mezcla perfecta, consigna de 30 °C y enfriador
termostático con 25 kW útiles mientras la temperatura supere la consigna.
La aportación uniforme durante la ducha da **30,557 °C** de máximo. Un
pulso con toda la energía de cada zona al inicio da la envolvente de
**30,799 °C**. Sin enfriador durante toda la pieza, el máximo es
**34,276 °C**. Se conserva el dimensionamiento adiabático de 300 L;
el cálculo dinámico no se usa para reducir el tanque.

El bloque dura 387,918 s con la receta redondeada y tiene una carga media
de diseño de 11,344 kW. Quedan **13,656 kW de margen medio** hasta los
25 kW útiles para cargas auxiliares, sin acreditar con ello sus picos.
El calor de bomba, tuberías, paredes y ambiente no está medido ni se
introduce como dato inventado: debe caber en ese margen y comprobarse
su transitorio. El caso sin enfriador solo mantiene el tanque por debajo
de 35 °C durante toda la pieza si arranca a **30,72 °C o menos**, bajo
los mismos supuestos. Es una comprobación de reserva energética, no una
autorización de producir con una avería. Estos resultados verifican la
conservación de energía del nodo, no la mezcla efectiva ni la temperatura
local del retorno o la distribución de chorros.

El retorno medio se acopla a la temperatura media del tanque durante cada
ducha: `Tret,media = Ttanque,media + E/(rho cp Q · 10 s)`. No basta sumar
la subida de retorno a una entrada supuesta constante. El contraejemplo
de la zona 1 abriendo a 35 °C, con aporte uniforme y 25 kW útiles, da
**35,557 °C en el tanque y 40,240 °C de retorno medio**: supera el techo
de tanque usado para dimensionar y el retorno de diseño. Aumentar solo
el caudal no elimina el calentamiento del tanque.

El balance mantiene el inicio del bloque en **30,7 °C como máximo**, con
la consigna en 30 °C. El límite teórico
adiabático es 30,7236 °C y se redondea hacia abajo. Esta condición se
refiere a temperatura real: el límite superior resultante de la lectura
y su incertidumbre debe quedar por debajo de 30,7 °C. Con ese inicio,
el caso conservador de pulsos y enfriador parado alcanza **34,976 °C
en el nodo del tanque y 39,615 °C de retorno medio máximo** en las
nueve zonas. La comprobación es del balance acoplado bajo sus supuestos;
no se presenta como ensayo de la instalación ni acota el retorno
instantáneo de un pulso. La secuencia no se considera válida si arranca
a 35 °C.

**Horno.** La [medición de Fusion](../data/fabricacion/geometria-termica-ciguenal.json)
da 3,552 litros de cuerpo y 0,377 m² de superficie exterior de modelo,
sin contar los cilindros y conos de radio ≤10 mm de los taladros.
Al añadir la reserva cilíndrica y descontar conservadoramente sus coronas en ambos hombros se obtienen **27,880 kg y
0,376609 m²**. Se incluye hasta 5 kg de útiles en la capacidad térmica,
sin añadir su superficie. El aire se prescribe a **177±3 °C y 5 m/s**
en dirección transversal al eje longitudinal. El reloj de permanencia
empieza al alcanzar **160 °C de modelo**, con margen respecto al suelo
Ovako de 150 °C, y dura **3.600 s** dentro de 150–180 °C. Se termina el
enfriamiento a **50 °C**; es un objetivo de proceso, no un umbral de
seguridad de contacto manual.

Se integra `C dT/dt = h(T) A (Taire − T)`, con `C = (mpieza + 5 kg) cp`.
La masa usa densidad típica Ovako de 7.800 kg/m³, no una pesada.
Se mantienen como hipótesis cp = 600 J/(kg·K) y k = 30 W/(m·K), más
desfavorables que los valores típicos Ovako citados en las condiciones.
cp alarga las duraciones; k solo interviene en la comprobación de Biot.
El útil comparte idealmente el nodo de la pieza, su cp y su temperatura
inicial de 20 °C; no es un cálculo de conducción a través de los apoyos.
Churchill–Bernstein proporciona h para flujo cruzado de aire sobre un
cilindro usando propiedades aproximadas a temperatura de película y
0,220690 m de diámetro, la diagonal de la caja transversal. La masa
procede del sólido, no de ese cilindro. La correlación da 17,557–20,419
W/(m²·K); se reduce su conductancia al **50 % como margen de diseño**
por exposición y apoyos. Ese factor no es una medición del cigüeñal.
Bi con V/A y el h máximo sin reducir vale **0,00646 < 0,1**: admite la
aproximación capacitiva bajo ese contorno, sin demostrar uniformidad de
aire real entre brazos. El horno está precalentado, con aire y paredes
entre 174 y 180 °C; su arranque en frío no es tiempo de esta pieza. La
bajada se hace fuera del horno, en un puesto con aire y alrededores a
20 °C. Se omiten radiación y convección natural bajo esos contornos; no
se supone que unas paredes calientes se enfríen instantáneamente.

La subida se calcula desde 20 hasta 160 °C con aire a 174 °C, el extremo
inferior prescrito. Tras la hora, el modelo llega a 166,370 °C en ese
caso. La bajada se calcula desde 180 °C, el máximo permitido, hasta
50 °C con aire de 20 °C. No se utiliza la menor temperatura final del
caso de calentamiento para acortar el enfriamiento. **R es una suma
envolvente de tramos de dimensionamiento, no una trayectoria térmica
única**: no se afirma que después de esa hora la pieza pase a 180 °C.
Tampoco es una cota superior validada para cualquier instalación.

La inversión del mismo modelo alcanza 150 °C en **10.767,691 s**,
3.187,026 s antes del tiempo asignado hasta 160 °C. Manteniendo C/A,
aire, propiedades y correlación, el factor de conductancia mínimo para
alcanzar 150 °C al final de ese calentamiento es **0,385808**, frente
al 0,5 del escenario. Esto cuantifica un margen del nodo térmico; no
es un mapa de temperaturas ni una fracción de superficie libre medida.
El reloj de permanencia debe arrancar cuando el mínimo de carga
representativa alcance 160 °C y exige 3.600 s continuos dentro de
150–180 °C. Una salida de banda no completa la permanencia prescrita.
Una uniformidad de catálogo medida en cámara vacía no verifica ese
criterio con el cigüeñal cargado. Se prescriben por separado 5 m/s en
el horno y 5 m/s en el puesto exterior de enfriamiento; la segunda
velocidad no queda implícitamente heredada de la primera.

| Tramo de R de estudio | Duración, s | Fundamento |
| --- | ---: | --- |
| Carga | 60,800 | Asignación elemental mecanizada |
| Calentamiento | 13.954,717 | Integración térmica hasta 160 °C |
| Permanencia | 3.600,000 | Una hora a temperatura |
| Enfriamiento | 8.988,546 | Integración térmica desde 180 hasta 50 °C |
| Descarga | 60,800 | Asignación elemental mecanizada |
| **R de estudio** | **26.664,863** | **Suma de los cinco tramos** |

Cada carga o descarga asigna un presupuesto máximo de 44 s a puerta, toma/suelta, posicionamiento
y comprobación, más dos trayectos de 0,8 m a 0,1 m/s con aceleración
0,25 m/s², 8,4 s por trayecto. Son elecciones de secuencia, no un
cronometraje. Los plazos son abrir 10 s, tomar/soltar 10 s, posicionar
8 s, cerrar 10 s y comprobar 6 s. Cada maniobra debe quedar confirmada
dentro de su plazo; si no, la secuencia se detiene y no acredita un ciclo
de 60,8 s. El cálculo distingue los **16,8 s cinemáticos** de los
**44 s de presupuesto de actuadores y control**. Los tiempos de garras
base vacías de un catálogo no verifican ese presupuesto con la pieza,
los dedos, las válvulas y el PLC. La descarga incluye el traslado en caliente al puesto de
enfriamiento y la liberación final: su término agrupa acciones anteriores
y posteriores al enfriamiento, no una espera adicional dentro del horno.
Si se traslada también el útil de 5 kg, la masa movida considerada es
32,880 kg. Newton da un mínimo de **8,220 N inerciales** a 0,25 m/s²,
sin rozamiento. Para una elevación vertical con esa aceleración hacia
arriba se necesitan al menos **330,666 N**, y a 0,1 m/s la potencia
gravitatoria es **32,245 W**. Son demandas mínimas del cuerpo trasladado.
La comprobación de un eje concreto, con inercia, resistencia en vacío,
transmisión, carrera y coeficiente de carga, se desarrolla en la
configuración de catálogo de abajo. La capacidad del eje no verifica
por sí sola la puerta, el agarre o los plazos auxiliares.
El refinamiento de 0,25 a 0,125 K cambia las rampas menos
de 0,001 s; se comprueban además el balance del baño y la solución
analítica de Newton con conductancia constante. El JSON conserva la
sensibilidad a cp, velocidad de aire y factor de transferencia: la
precisión de integración no elimina la incertidumbre física de estos
parámetros.

La expresión de referencia sigue siendo **6.631,741 s + R**. Al sustituir
este R de estudio resulta **33.296,604 s**, sin colas ni retenciones,
con las hipótesis de esa tabla y sin convertirlo en capacidad industrial.
No se suman los 180–220 °C de autorevenido ni las 4–8 h de espera máxima
del ejemplo, ni se añade un horno de obtención del +QT.

El balance del líquido queda respaldado para la referencia UCON A al
10 % vol; faltan el fluido definitivo y su compatibilidad con la presión
de la ducha. Siguen sin verificarse la distribución local y h(T) de
temple, el campo térmico del horno cargado y el cumplimiento de los
plazos de manipulación en la instalación elegida. Estos pendientes impiden
declarar una receta industrial completa. No dejan vacíos numéricos en
este dimensionamiento térmico, cuyas condiciones están prescritas, pero
sí condicionan su validez física y su transferencia a producción.

### Configuración de referencia con catálogos europeos

La [configuración de equipos](../data/fabricacion/catalogos-bano-horno.json)
y su [verificación calculada](../data/fabricacion/verificacion-catalogos-bano-horno.json)
concretan las interfaces del estudio. Se reproducen con
`scripts/uv.ps1 run --locked python scripts/calcular_catalogos_bano_horno.py`.
Las fichas originales están en el almacén externo C8, identificadas en el
JSON de configuración. Son referencias para diseñar; no constituyen una
compra ni una cualificación del proceso.

**Ducha: cuatro PNR Italia AAU 2780 B31**, cono lleno de 90°, conexión
1″ BSP y AISI 316L. Se prescribe un único cabezal activo con cuatro salidas
cardinales alrededor del muñón, centradas axialmente y a 100 mm de la
superficie. El cabezal sigue los nueve centros medidos, incluidas las
muñequillas excéntricas de ±44 mm. El resultado guarda las 36 posiciones
de salida que debe alcanzar el cabezal; no representa 36 boquillas activas.

La fila AAx 2780 de la p. 19 del
[catálogo PNR](https://www.pnr.eu/wp-content/uploads/2024/06/PNR-ITALIA-catalogue-nozzles-accessories.pdf)
da 63,7, 78 y 101 L/min por salida a 2, 3 y 5 bar **con agua**.
Interpolando `Q=k√p` con el menor coeficiente de esas filas se obtienen
**360,267 L/min a 4 bar** para las cuatro salidas; a 5 bar la tabla da
**404 L/min**. Después de reservar un 5 % quedan **342,253 L/min**,
un **18,92 %** por encima de los 287,805 L/min térmicos requeridos.
El 5 % es una reserva de estudio, no una corrección certificada para PAG.
La presión debe existir en las cuatro entradas: a 5 bar la interfaz de
bomba exige **404 L/min más las pérdidas del circuito**, con potencia
hidráulica ideal de **3,367 kW**, sin rendimiento ni pérdidas añadidos.
No se selecciona una bomba a partir de esa potencia ideal.
Con el caudal inferior de 342,253 L/min, el máximo de tanque del caso sin
enfriador que arranca a 30,7 °C (34,976 °C) más la subida media de la
peor zona da una **cota de retorno medio de 39,181 °C**, inferior a 40 °C.
Esta combinación de máximos es conservadora dentro del balance de tanque
mezclado, con la energía de diseño y sin calor auxiliar; sigue condicionada
al caudal y capacidad térmica reales de la mezcla.

Para cada sector de ±45°, el cono necesario se obtiene maximizando
`tan²θ=(s²+r² sin²δ)/(R−r cosδ)²`, con `s=(ancho+3)/2`,
`R=r+100 mm` y visibilidad `R cosδ>r`. El caso mayor exige
**42,561° de apertura completa**, frente a los 90° nominales.
Así queda comprobada la cobertura geométrica del cilindro ideal, incluido
el margen axial de 1,5 mm por extremo. No demuestra densidad uniforme de
impacto ni la cobertura real de los radios. La distancia de 100 mm genera
sobrepulverización: el caudal total recogido no se identifica con el que
incide en el llano ni demuestra el coeficiente de temple `h(T)`.

El cuerpo BSP mide 27 mm de largo y 45 mm de diámetro, con llave de
40 mm; se envuelve también el hexágono en el cálculo de interferencias.
La separación mínima entre esos cuerpos y la caja global del cigüeñal es
**6,3 mm**. Esta comprobación excluye colector, racores, soportes e
inductor, cuyos volúmenes deberán respetar ese espacio. No se confunde el
diámetro exterior de 45 mm con un orificio de salida.

**Horno: Carbolite Gero LGP 4/500**, referencia europea con cámara
800 × 800 × 800 mm y 9 kW eléctricos. La
[ficha oficial, p. 4](https://www.carbolite.com/files/450711/product-data-sheet-lgp.pdf)
admite **50 kg por balda**: la pieza con reserva y el máximo de 5 kg de
útiles suman **32,880 kg**, dejando **17,120 kg** de margen.
Se prescribe para pieza y soportes una envolvente máxima H × W × D de
250 × 200 × 726,7 mm; las holguras totales respecto a la cámara son
550, 600 y **73,3 mm**. Esa envolvente es un requisito del útil, no un útil
ya construido. Debe incorporarse una balda apropiada: la dotación de
catálogo es cero. La cámara nominal no acredita las intrusiones de balda,
guías y puerta ni sus dimensiones útiles.

La estabilidad publicada es ±0,5 °C y la uniformidad **±5 °C a 250 °C**.
Ninguna garantiza el contorno 177±3 °C del cálculo. Tampoco se publica la
velocidad local del aire. Por tanto queda comprobado el encaje nominal y
la carga, pero **no se sustituye R por los 60 min de calentamiento del
catálogo** ni se presenta el horno como térmicamente cualificado a 177 °C.
El mapa cargado y la velocidad local son condiciones concretas de
aceptación del horno, junto con el criterio de temperatura de pieza ya
definido arriba. El ciclo sigue exigiendo medir carga representativa.

**Transferencia: Festo ELGA-TB-RF-120-1000-20H-L**, horizontal, a cota
común y exterior al horno. Se usa el carro largo **L** y la guía **RF**
del [catálogo 2013/09, pp. 24–28](https://ftp.festo.com/public/pneumatic/SOFTWARE_SERVICE/Documentation/2013/EN/ELGA-TB_EN.PDF).
El carro estándar tiene la mitad de capacidad My/Mz y no pasa esta
comprobación. La carrera de 1.000 mm supera los **786,7 mm** mínimos
obtenidos de la longitud de pieza más 30 mm de separación en cada extremo;
el montaje completo debe mantener esa carrera libre.

Se limita la masa móvil, incluyendo todos los útiles y adaptadores, a
32,880 kg, y la posición de su centro de carga respecto al carro a
`ex≤0,6 m`, `|ey|≤0,005 m`, `ez≤0,2 m`. La medición de Fusion y la
reserva de mecanizado sitúan el centro de masa de la pieza en
`x=−369,019 mm`, prácticamente sobre el eje nominal transversal.
Con 0,25 m/s² resultan 322,445 N de peso y momentos máximos
Mx=1,612, My=195,111 y Mz=0,041 N·m. Aplicando coeficiente 2 a la suma
de utilizaciones publicada por Festo resulta **0,96454≤1**.
Este margen exige respetar el voladizo y el centrado prescritos; no admite
añadir útiles fuera de los 5 kg ni fuerzas de proceso no calculadas.

El avance de 165 mm/vuelta exige **36,36 rpm** a 0,1 m/s.
La fórmula de inercia del fabricante incorpora carro, correa, carrera y
carga; añadiendo motor y adaptador, el par de dimensionamiento con
coeficiente 2 es **6,564 N·m**, inferior a los 34,1 N·m del eje.
Se adopta como referencia de motor **EMMT-AS-100-L-HS-RS, 5255534**:
su [ficha 2026](https://ftp.festo.com/public/PNEUMATIC/SOFTWARE_SERVICE/DataSheet/EN_GB/5255534.pdf)
publica 7,2 N·m nominales, 10,8 N·m en reposo e inercia de salida
5,77 kg·cm². La comparación no sustituye una curva continua del conjunto.
El adaptador **EAMM-A-N80-100A, 8063607**, ofrece interfaz N80 para
ELGA-TB-...-120 y 100A en el lado motor, coincidente con la interfaz
100A de la ficha EMMT. El [catálogo EAMM-A 2026](https://ftp.festo.com/Public/PNEUMATIC/SOFTWARE_SERVICE/Documentation/2026/EN_US/EAMM-A_ENUS.PDF)
publica 47 N·m transmisibles y 147 kg·mm² de inercia, incluida en el
cálculo. La tabla de combinación ELGA-120 rotula 100A como motor de
terceros: se comprueba la coincidencia de interfaces publicadas por separado,
sin acreditar una combinación homologada ni el montaje integral. El encaje
completo queda sujeto a los planos de eje, adaptador y motor.

Se prescribe motor fijo exterior a horno y ducha, ambiente 20 °C y
altitud ≤1.000 m, dentro del intervalo sin reducción de prestaciones.
El montaje térmico debe equivaler a la placa de acero de medición de
300 × 300 × 20 mm de la ficha; motor y placa no gravan el carro.
Quedan el variador y el cableado del conjunto. La ficha actual no lleva
marca de retirada, pero no acredita existencias inmediatas. Se descarta
el EMMS-AS-140-LK-HS-RSB 560905 inicialmente examinado porque su ficha
sí lo marca en retirada. El catálogo histórico del eje tampoco acredita
existencias actuales.

Con 1 m de recorrido, 0,1 m/s y 0,25 m/s² cada trayecto dura **10,4 s**.
Dos trayectos más los 44 s auxiliares presupuestados dan **64,8 s por
carga o descarga**. La variante de recorrido produciría
**R=26.672,863 s**, 8 s más que la referencia; el JSON la conserva aparte
y **no la convierte en un ciclo verificado del Carbolite**. Puerta,
agarre y comprobaciones siguen sujetos a sus plazos y confirmaciones.

Estas referencias resuelven el dimensionamiento de caudal nominal,
cobertura ideal, capacidad por balda, carrera, carga combinada de guía y
par. Para transferirlas al proceso quedan identificadas comprobaciones
de producto y montaje: caudal/ángulo con el PAG elegido y `h(T)`, volumen
del cabezal completo, balda y soporte reales, mapa térmico cargado y
maniobras auxiliares. No se reconstruyen esas garantías a partir de
fichas que no las publican.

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

La lectura sin modificación mediante el MCP de Fusion del 2026-10-26
se realizó sobre «Culata entrega v1» y «Ciguenal entrega v3», versiones de
los documentos de entrega asociadas a las
[copias locales verificadas](../results/definicion-piezas/revision-entrega-fusion.json).
En la culata se
comprueban el plano inferior en z = 0, los dos cierres superiores en
z = 80,559 mm, los planos laterales en y = ±90 mm y la cara exterior de
extremo en x = −591,419 mm. En esta copia sus índices son 800, 279/282,
28/275 y 35 respectivamente; no sustituyen a los Fxxx de la referencia
original. Se identifican catorce caras cilíndricas Ø11 de distribución y
los ocho alojamientos inclinados. Estas posiciones describen el modelo,
no son cotas ni datums de aceptación. La inversión del paso 5 deja la
parte inferior orientada al acceso. Esa lectura no acredita por sí sola el
paso de herramienta; el acceso de guía y caja de CUL-E-02 está en el diseño
de estudio.

En el cigüeñal se comprueban las caras extremas normales al eje principal,
el cilindro de brida, el extremo opuesto y los cinco apoyos coaxiales.
La muñequilla próxima a la brida, correspondiente a F163 de la referencia
original, fija la fase del estudio. Su contacto y la precarga opuesta están
en el [diseño de estudio](diseno-fabricacion-estudio.md). Ese contacto no
convierte en adoptado el útil: [rigidez-amarres.md](rigidez-amarres.md)
deja UTIL-CIG-03 fuera de la cuota. Las ocho superficies de muñón asociadas
a las redes tienen una boca cada una; el apoyo correspondiente a F174 no
tiene boca. La lectura no añade centros ni acredita una sujeción completa.
Las estaciones del portaherramientas de P-CIG-5-C están en el diseño de
estudio; la aproximación cilíndrica anterior, que no las incluía, no es el
estado del acceso. Los documentos de entrega de aquella lectura permanecen
sin modificar.

Las decisiones de materiales y tratamientos se consultan en el documento del
caso; los bloques y lavados aceptados, en producción preliminar. Aquí no se
recalculan sus magnitudes: se utilizan sus funciones y decisiones del caso,
sin presentar sus hipótesis numéricas como capacidad o encaje acreditados.

Los precedentes de JLR y GROB y su alcance están en el
[catálogo inicial](../data/distribucion-planta/fuentes/fuentes.json).
Respaldan estudiar mecanizado, lavado y control dentro de cada familia, pero
no transfieren geometría, ciclo ni estaciones al caso. En particular, la
instalación de asientos/guías del ejemplo GROB queda fuera de nuestra ruta.

Se contrastan además cuatro fuentes primarias, abiertas el 2026-10-26. Las
copias, citas y localizadores se conservan en
[rutas-fuentes.json](../data/distribucion-planta/fuentes/rutas-fuentes.json).

| Fuente y pasaje | Aportación al recorrido | Límite de la aplicación |
| --- | --- | --- |
| [Menon, Machine Shop](https://www.menon.in/machinshop.html), Features | Declara líneas de culata, taladrado robotizado y lavado, además de carga/descarga automatizada | La página reúne culatas y bloques; no permite asignar todos sus taladros a nuestra culata ni copiar sus capacidades |
| [IIC, Cylinder Head Manufacturing and Assembly](https://www.oemsupplier.com/project/cylinder-head-manufacturing-and-assembly/), recepción, mecanizado, inspección y limpieza | Describe recepción e identificación de fundiciones, varias operaciones de mecanizado, verificación y limpieza de culatas | Incluye ensamblaje y pruebas de otra frontera; no obliga a instalar componentes ni a reproducir su plan de inspección |
| [ALFING, Crankshafts for large engines](https://mafade.alfing.de/en/products/crankshafts/crankshafts-for-large-engines), Mechanical processing y Finishing and assembly | Enumera fresado, torneado, taladrado profundo, desbarbado, rectificado y equilibrado; describe lavado y comprobación de suciedad residual | Son cigüeñales grandes y procesos variables; no se transfieren tamaño, máquinas, dentado o montaje de accesorios al caso |
| [AVL Schrick, The theory behind our expertise](https://www.avl.com/en/locations/avl-schrick-performance-components/theory-behind-our-expertise), Crankshafts | Sitúa tratamiento térmico, incluida inducción, antes de acabados como rectificado y desbarbado | Refuerza una precedencia ya elegida; no acredita la receta del caso ni obliga a incorporar nitruración |

Estas evidencias respaldan las familias de operaciones y la precedencia
tratamiento–acabado. La propuesta de posición relativa de los apoyos y la
comparación I/U siguen siendo razonamientos del diseño; las fuentes no
demuestran su optimalidad. El orden de estudio y las transferencias de
amarre de este documento son propuestas propias apoyadas en las superficies
de entrega, no prescripciones de esas fuentes. La recuperación de
calidad no está adoptada. La receta inicial de inducción es una propuesta de estudio; no está cualificada.

El STEP comercial [SDJCR 1212K 07-S, catálogo 5749426](https://toollibrary.sandvik.coromant.com/#/detail/catalog/5749426)
se ha recuperado en ToolLibrary autorizada e importado por MCP Fusion.
La huella y resultados únicos están en `diagnostico_1212_comercial` y
`diagnostico_1212_r04` del JSON geométrico. El segundo corresponde al
conjunto comercial R0,396875. Respeta transformaciones de ocurrencias.
Cada orientación fija falla: 42 poses de corte y 21 de entrada o salida
por muñequilla contra el objetivo. M1: punta x=−512,156 mm, ángulo 0°,
contacto axial −505,5 a −501,573 mm, en el hombro opuesto.

La alternativa física ensayada divide el cilindrado: orientación +1 en
mitad izquierda y −1 en derecha, rotación real 180° sobre radial. Exige
estación y giro/corte compatibles, cambio con pieza parada y retirada.
Con referencia R0,79375, cabeza/mango pasan 348 poses por muñequilla contra
objetivo y H4. En H0 hay 228 poses de corte con intersección por muñequilla
(máximo 6,723 mm³); desaparecen tras retirar la reserva correspondiente.
No acredita desbaste. El conjunto íntegro con la plaquita STEP R0,396875
pasa 468 poses por muñequilla contra objetivo y otras 468 contra H4,
3744 total, incluyendo posiciones radiales junto al cambio central.
Es muestreo sin holgura continua acreditada; no valida R0,79375 elegida.
El siguiente área es desbaste de reserva y enlace R1,2 con orientación
dividida, después barrido y montaje completo. Rigidez 12×12 sin demostrar.
C sigue abierta; no cambian tiempos ni capacidad industrial.

#### Desbaste candidato por capas con el conjunto real 1212

El diagnóstico `diagnostico_desbaste_1212` del JSON geométrico mide sobre el STEP montado y sin desplazar
la plaquita R0,396875.
El alcance posterior de cabeza desde el centro de punta es 11,552621 mm;
el labio delantero, 0,397379 mm. Sobre los 35,60 mm entre tangencias,
el intervalo axial conservador común es [a+1,2+11,552621;
b−1,2−11,552621], de anchura 12,494758 mm. Es un intervalo para estudiar
el relevo; no acredita su movimiento, fijación ni espacio para girar.
La rotación de 180° de este mismo SDJCR no lo convierte en un SDJCL.

Se parametrizan AMBOS enlaces con centro de arco (a+1,2;31,2) y
(b−1,2;31,2), radio de reserva cóncava 0,9 mm y trayectoria del centro
de punta de radio 0,503125 mm. Las 1.824 poses (5° sobre enlace y 30°
de fase) no intersectan el final con cabeza ni plaquita completa.
Esto cierra la definición de esa trayectoria candidata, no su reserva,
barrido ni ejecución. La fórmula de reserva debe contrastarse con el
sólido offset antes de autorizar su retirada. Los enlaces permanecen
sin retirar en los estados de capas.

La entrada central directa a radio de superficie 30,3 mm queda rechazada
sobre H0: la cabeza interfiere 3,222747 mm³ en cada orientación a fase cero.
La intersección de plaquita, 9,185628 mm³, se registra aparte y NO se
considera automáticamente viruta legítima. El choque de cabeza no puede
resolverse restando toda la futura viruta antes de entrar.

La corrección mínima comprobada para ese choque es reducir la penetración:
primer radio de superficie 32,25 mm (0,25 mm de profundidad), centro de
punta a 32,646875 mm. La cabeza no intersecta H0 en esa pose; el contacto
de plaquita es 0,096255 mm³, pendiente de clasificar por filo activo.
`capas_cilindricas_1212` construye 72 semipasadas ideales
ordenadas: M1, M4, M2, M3; nueve capas radiales hasta 30,3 mm, izquierda
y derecha en cada capa, desde el centro hacia cada tangencia. El último
incremento radial es 0,20 mm. Los datos únicos están en
`capas_cilindricas_1212`; se exportan ocho STEP candidatos en
`data/cad/estudio/estados-ciguenal-propuesta-A/desbaste-candidato/`.
Cada estado resta solo su semianillo cilíndrico al anterior; conserva
el final (<0,01 mm³ de pérdida) y un único sólido conectado. La cabeza
pasa tres poses axiales de cada semipasada, fase cero, contra el estado
anterior sin haber restado todavía esa capa. No se ha validado la reserva
completa por sólido offset ni la plaquita fuera del filo activo.

Son sólidos candidatos, NO estados de desbaste ejecutable certificados.
Las pruebas de 1.848 poses en M1, las 3.744 contra objetivo/H4 y estas
pruebas de capas tienen coberturas distintas y no se suman. No hay cota
de holgura que permita extenderlas entre muestras. El corredor central
de M1 se mide en el apartado C4 siguiente; estos cinco radios no lo
sustituyen. El cambio de orientación exige parar husillo, conservar el
apoyo de pieza, retirar por ese corredor y fijar antes de reentrar. La
fijación sigue sin acreditar. La entrada profunda rechazada no descarta
las capas pequeñas con la 1212 ni exige otra herramienta.

Los 72 estados quedan como candidatos ideales, con `estado`
`candidato_ideal_sin_enlaces_ni_relevo`. El filo y la apertura del tramo
cilíndrico de M1 están en los apartados C4 posteriores. De este candidato
quedan los enlaces, la retirada hasta el corredor y el relevo. C2–C3
conservan su alcance de muestreo. C5 y C6 quedan cuantificados en el cierre de estudio siguiente; a igual
voladizo, la relación de inercia de sección 12/20 es 0,1296 y no acredita
igual rigidez. El 2020 se rechaza solo en las orientaciones probadas. No se
actualizan tiempos adoptables.

#### C4: reserva completa y corredor libre de M1

Los tres pasos siguientes al cierre de «C4: apertura central por filo completo desde H0» (recorrido de enlaces y hombros de M1 fuera del soporte cilíndrico desde X = −544 mm y X = −508 mm a radio de centro 32,55 mm, conexión de retirada hasta el corredor central 33–100 mm en fase cero y definición del mecanismo y fijación 3-2-1 del relevo con husillo parado) quedan resueltos y acotados en «C4: enlaces y hombros de M1, retirada conectada al corredor y fijación del relevo» (`c4_enlaces_retirada_relevo_1212`).

No se reclasifica el filo recto ni se rehace la apertura desde H0. Los tres bloques pendientes del área C tras `c4_enlaces_retirada_relevo_1212` (bolsillo profundo bajo el techo $r = 32,60\text{ mm}$ de H4, las 9 capas radiales hasta H4 y traslación a M4/M2/M3 en `C1/C4`; conjunto comercial completo con plaquita `DCMT 07 02 08-PM 4335` y tornillo en `C2` más barrido de acabado y conexión `R1+R2` en `C3`; paso frente a los anillos activos de `propuesta_contactos_B` en `C5` y fuerzas de Kienzle en 3 componentes + rigidez del voladizo $12\times 12\text{ mm}$ en `C6`) quedan resueltos y acotados al final de esta sección en «C1–C6: bolsillo bajo collar de H4, traslación a M4/M2/M3, conjunto comercial R0,79375, acabado, holgura frente a anillos y rigidez 12×12» (`c_pendientes_c1_c6_1212`). Los apartados intermedios conservan la evidencia de cada prueba previa.

La comprobación está en
`c4_verificacion_1212` del JSON geométrico dueño. Reutiliza el importador y
las transformaciones del diagnóstico anterior; no exporta estados nuevos.

Se define como sólido protegido H4 completo de la serie `reserva-local`,
no solo el final: conserva las reservas premecanizadas de esa propuesta,
el cono y todo el material exterior a las ventanas. El volumen autorizado
es H0 menos H4. En las 72 retiradas encadenadas, tanto la parte exterior
a ese volumen como la intersección con H4 dan 0 mm³. H4 está contenido
en H0 y en el resultado de las 72 retiradas, con diferencia vacía. Queda
cerrado el subcriterio de conservación de reserva completa para esas
retiradas ideales (umbral 0,01 mm³), bajo la definición nominal vigente
de H0/H4. Esto no acredita que la plaquita genere esas retiradas.
El residuo autorizado al terminar es 9.862,325 mm³: la secuencia no llega
a H4. Los enlaces candidatos tampoco invaden H4 con cabeza o plaquita
en 152 poses a fase cero; ese resultado es discreto y no acredita que
retiren el residuo ni un barrido de corte.

Se identifica físicamente el arco superior real R0,396875 y sus dos caras
incidentes en el STEP: plano superior, normal local aproximadamente +Y,
y flanco cónico con componente normal Y = −0,1218693434. Esta geometría
ideal corresponde a incidencia de 7° y desprendimiento de 0° respecto
al plano tangencial nominal. No describe el rompevirutas, hone ni la
microgeometría del filo comercial. Con la transformación usada, en fase
cero la normal superior pasa a (0,0,−signo): cambiar orientación exige
invertir también la velocidad tangencial relativa para conservar la misma
incidencia de corte. La orientación dividida no demuestra corte con un
único sentido de husillo.

La cara superior y el flanco delimitan el filo candidato activo; el resto
de plaquita es cuerpo protegido y los otros bordes son inactivos hasta
justificar su participación por avance y sentido de giro. No se ha
separado todavía por sólidos esa zona activa durante la penetración.
Por tanto los 0,096255 mm³ de contacto inicial con H0 siguen sin poder
clasificarse como viruta: podrían incluir penetración de flanco o filo
inactivo. No se resta material para hacer pasar la herramienta.

Se cierra un corredor **libre**, reversible, en el centro de M1,
X=−526 mm, fase cero y cada orientación fija: radio del centro de punta
33→100 mm contra H0, usando cabeza/mango y plaquita reales. La API mide
la distancia mínima de sólidos persistentes; se avanza como máximo
`distancia − 0,001 mm`. Para traslación rígida, la distancia solo puede
bajar como máximo el desplazamiento; así cada intervalo completo queda
libre con guarda nominal de 0,001 mm, incluido el extremo 100 mm. La
primera distancia es 0,103125 mm. La guarda es numérica, no una holgura
industrial cualificada. El corredor también vale contra los estados
posteriores que solo retiran material de H0. No incluye giro del sólido,
otras fases, amarre ni torreta.

El procedimiento condicionado de relevo es: parar husillo, mantener pieza
sostenida por el montaje sin liberar sus referencias, retirar por el corredor
hasta radio 100, cambiar orientación y fijarla, invertir el sentido de giro
si se conserva esta transformación y reentrar por el corredor inverso.
Solo están probados los dos tramos de traslación libre. Faltan la conexión
del corte al radio 33 y el barrido físico del cambio a radio 100; no se
autoriza girar allí por disponer de dos extremos libres. El sostén sigue
condicionado al montaje B, cuya capacidad no se acredita aquí.

La secuencia completa se **rechaza para adopción ejecutable** por prueba
insuficiente de contacto cortante y relevo, sin descartar la herramienta.
Quedan cerrados conservación de reserva de las 72 retiradas ideales y
corredor libre continuo de M1 bajo las hipótesis anteriores. El avance,
el sentido y el filo del tramo cilíndrico quedaron en la apertura central.
Desde esta comprobación sigue abierta la conexión del corte con el radio
33 mm, ya contada en el pendiente del principio de C4. La preparación de
filo comercial, hone y rompevirutas sigue fuera del radio del STEP. No se
actualizan rpm, tiempos, rigidez ni capacidad de montaje o torreta.

##### C4: rechazo localizado del contacto y barrido geométrico de relevo

La continuación está en `c4_contacto_relevo_1212`
en el JSON geométrico dueño. No modifica originales ni final ni exporta CAD.
Reproduce las 72 booleanas y examina el stock que dejan, sin atribuirles
extracción por filo.

Se reidentifica el arco superior por centro y radio y se recuperan sus
caras incidentes reales. La cuña macroscópica entre plano superior y cono
tiene 83° (incidencia 7°, desprendimiento 0°). Para velocidad material
local unitaria −Y, el producto normal por velocidad es −1 en el plano
y +0,121869 en el punto medido del cono: el material llega a la cara
superior y se separa del flanco en esa cinemática tangencial ideal.
En fase cero esto exige velocidad material global +signo Z y giro
alrededor de +X con signo igual al de la orientación. El avance candidato
desde el centro hacia cada extremo es −signo X. Esta convención define
giro y avance, pero el producto en un punto no clasifica todos los bordes
activos ni acredita contacto durante avance o penetración radial.
El arco superior es candidato activo; el cono es incidencia y los demás
bordes siguen protegidos hasta demostrar su participación en la extracción.

El rechazo queda localizado: incluso después de retirar idealmente cada
semicapa queda plaquita dentro del stock. En M1, capa 9, orientación +,
X=−543,8 y radio de centro 30,696875 mm, hay 0,999948 mm³ de solape,
incluyendo 0,976208 mm² de flanco cónico expuesto al stock. La caja del
contacto es X=[−544,196875;−543,8], Y=[30,3;32,5], Z=[44;46,38125] mm.
En el relevo central de la misma semicapa, X=−526, quedan 0,028884 mm³
y 0,231990 mm² de flanco. Los contactos laterales se reproducen en las
cuatro muñequillas y ambas orientaciones. La cabeza no intersecta en las
48 comprobaciones guardadas. Estos contactos no demuestran imposibilidad
de la herramienta: demuestran que la extracción ideal declarada no basta
para alojar su cuña. Ampliar una booleana para eliminar esos contactos
no constituye solución probada por corte.

El residuo se define exactamente como `(H0 menos las 72 retiradas) menos
H4`; el script lo reconstruye y localiza por las cuatro ventanas axiales,
guardando volúmenes y cajas. Las ventanas no cubren todo el residuo: se
guarda también el volumen exterior a ellas. No se declara imposible ese
residuo ni se propone una herramienta nueva: falta un recorrido de filo
que lo cubra conservando H4, incluyendo las bandas omitidas al recortar
1,2 mm en cada extremo de las pasadas actuales. Los tramos medidos eran
ya cilíndricos, según la auditoría anterior; ese recorte no prueba acceso
ni acabado de sus extremos. Permanecen 9.862,325 mm³ autorizados por retirar.

Se cierra un subcriterio adicional **solo geométrico**: el conjunto
comercial puede pasar continuamente entre ambas orientaciones a radio
100 en el centro de M1, girando π alrededor de Y global por el centro de
punta, contra H0. La cota usa distancia de sólidos y desplazamiento máximo
`R·Δángulo`; R se toma de las ocho esquinas de la caja del conjunto, de
modo que incluye superficies curvas. Ocho mediciones adaptativas cubren
el intervalo con guarda nominal de 1 mm. No se ha representado mecanismo
de giro, fijación, apoyo ni torreta: este barrido no autoriza giro libre.
El corredor 33–100 conserva su guarda anterior de 0,001 mm; la conexión
corte–33 sigue sin probar, por lo que no hay retirada ejecutable completa.

El requisito funcional de separación es que la cota inferior geométrica
supere la suma peor caso de errores de posición, transferencia, geometría
comercial/montaje y desplazamiento bajo carga, más el margen residual
exigido. No hay valores acreditados para todos esos términos. Ni 0,001 mm
ni el nuevo 1 mm se declaran holgura funcional cualificada. El segundo
solo mejora el margen nominal del tramo de reorientación aislado.

Se mantiene **rechazo de adopción de la secuencia**, ahora con penetración
de incidencia localizada y barrido de relevo aislado resuelto. Para cualquier
corrección se exige parar husillo antes de retirar para reorientar, mantener
la pieza sostenida y sus referencias, cambiar mediante mecanismo definido,
fijar funcionalmente y solo entonces establecer el sentido de giro nuevo.
No se permite inversión en contacto. La clasificación del filo y el stock
del tramo cilíndrico quedaron en la apertura central. Desde este rechazo
siguen la conexión al corredor desde los extremos y la fijación del relevo,
que son el pendiente del principio de C4. Esta prueba no los sustituye.

##### C4: apertura desde H0 y límite del modelo de arco

La evidencia `c4_secuencia_fisica_1212` del JSON geométrico parte de
H0 sin restar los cilindros ideales. Conserva el stock por pertenencia a H0
menos la unión acumulada de bandas barridas por el arco interior real.
Concede una revolución completa a cada pose de traslación: es una cota
optimista para buscar material residual, no una trayectoria física aprobada.

En ambas orientaciones, la apertura central a X=−526 mm llega a radio de
centro 32,825 mm y encuentra puntos de arista recta dentro de H0, fuera del
barrido del arco y fuera de H4. La alternativa con incrementos radiales de
0,005 mm y desplazamiento axial de 0,1 mm hasta 1 mm encuentra esa misma
clase de contacto a radio 32,790 mm. Los puntos y poses están en el dato
dueño. El contacto pertenece al filo recto contiguo al arco. No es choque
inactivo ni rechazo del conjunto. El apartado siguiente incorpora ese filo
y cierra la apertura central. Esta prueba no se repite. Los enlaces, la
retirada y el relevo siguen en el pendiente del principio de C4. No se
deduce una imposibilidad física de una limitación del simulador.

##### C4: apertura central por filo completo desde H0

La evidencia vigente para esta unidad es `c4_apertura_filo_completo_1212`
del JSON geométrico.
Reidentifica el plano de desprendimiento y sus ocho bordes periféricos
por vecindad y normales de incidencia. En esta importación, el arco
23/cara 8 y la recta 13/cara 2 comparten la cara superior 5. Los índices
solo identifican esta reimportación: se guardan extremos, normales y firma.
La recta de pendiente local 0,62486935 es tangente al arco R0,396875;
su contacto corresponde al filo activo. La otra recta adyacente queda
fuera del dominio engranado en esta unidad.

Ambos signos parten independientemente de H0 a X=−526 mm. Se aproxima
desde radio de centro 100 mm hasta la primera tangencia a 32,896875 mm;
después se penetra en espiral a 0,005 mm por vuelta hasta 32,55 mm.
El giro de pieza tiene signo X igual al de pose: material hacia signo Z.
Sigue avance axial hacia menos signo X a 0,01 mm por vuelta, hasta
X=−544 o −508 mm. No hay inversión en contacto ni revolución anticipada.
Al terminar la apertura, el dominio local engranado del arco y la recta
es u=[−0,393713; 0,668918] mm. El stock conserva su dependencia azimutal;
no se presenta como un cilindro terminado.

La prueba continua compara el retroceso de los flancos a incidencia 7°,
tan(7°)=0,122785 por profundidad tangencial, con una cota 0,000418 de
variación del perfil durante el retraso angular, incluyendo ambos avances.
Las secciones del contorno exterior retroceden respecto al filo; el
radio cilíndrico del punto situado detrás del filo aumenta además por
curvatura. Así se separa la incidencia del material ya cortado. Delante
del primer paso se conserva H0; el filo alcanza el material antes que
su flanco. Solo el borde genera el perfil histórico: no se resta el
volumen de la plaquita. Las caras se clasifican por sus superficies
analíticas; puntos interiores o discretizaciones de aristas no se usan
como prueba de libertad.

Los booleanos verifican H0 contra el cilindro real R32,5 sobre todo el
soporte axial ocupado por el conjunto durante el recorrido, con margen
radial de 1 nm. La envolvente conservadora de todo el corte da 0 mm³
contra H4 antes de cualquier recorte. La separación continua de cabeza
queda acotada inferiormente en 0,862039 mm para todo ángulo. La definición
del stock conserva H0 hasta cada paso de filo y después elimina solo por
encima del mínimo histórico del perfil en ese azimut, dentro de H0.

Queda comprobada esta unidad geométrica de apertura y avance recto para
ambos signos. El avance llega junto a los enlaces y no los recorre. Los
tres pasos que quedan están al principio de C4. No se acredita evacuación
de viruta ni realización del montaje, ni se adopta CAM. Los 9.862,325 mm³
anteriores pertenecen al diagnóstico de cilindros ideales; no son el
residuo calculado de este recorrido.

##### C4: causa del contacto postcilindro en ambos extremos de M1

La evidencia `c4_barrido_filo_1212` del JSON geométrico
separa el error de representación del posible choque durante el proceso.
En M1 capa 9, X=−543,8 y −508,2 mm, la revolución del tramo interior del
arco superior comercial alcanza material axialmente exterior al cilindro
ideal. Su dominio local X respecto al centro es aproximadamente
[−0,396865; +0,210302] mm. La transformación conserva orientación
(determinante +1) y lleva el centro a (X, radio de centro, Z de muñequilla);
el centro del arco no es el punto de contacto más interior.

Se construye una envolvente conservadora con 48 anillos axiales: cada radio
interior se toma como el mayor radio de la curva circular dentro de la
franja, más 0,000001 mm. Por ello se deja material respecto al barrido del
arco, sin ampliar arbitrariamente la retirada para alojar la cuña. Contra
el estado ideal de M1, cada extremo permite retirar adicionalmente
165,277883 mm³, sin invasión de H4. El solape de plaquita pasa de
0,999948 mm³ a cero por diferencia de volúmenes; la cabeza tampoco penetra.
Con 24 franjas se obtiene la misma ausencia de solape, retirando menos
material (164,711624 mm³). Son cotas interiores de la envolvente de
revolución, no una aproximación convergida del volumen de viruta.

Así, el contacto anterior no constituye prueba de impedimento físico:
el cilindro ideal omite la acción lateral de la punta. La historia desde
H0 del tramo cilíndrico quedó después en la apertura central. Esta
envolvente sigue siendo una revolución estacionaria en la posición final
y no recorre enlaces ni retirada. No se exportan nuevos candidatos CAD ni
se sustituyen los 72 estados ideales por estados supuestamente mecanizados.

Para la cinemática tangencial se mantienen normal superior −signo Z,
velocidad material +signo Z y avance hacia el extremo −signo X. Los 7°
de incidencia y 0° de desprendimiento son efectivos solo sin componente
de avance. Con avance axial f por revolución, la velocidad relativa
normalizada por la tangencial incorpora signo·f/(2πr) en X. Cada normal
de flanco de un movimiento nuevo se evalúa con esa velocidad.

Desde los extremos de la apertura central, el pendiente del principio de
C4 es recorrer cada enlace, retirar por el volumen cortado hasta el
corredor 33–100 mm y, solo entonces, parar, sostener, reorientar y fijar.
Se rechaza un movimiento que toque H4, un contacto entrante que no
pertenezca al filo activo, un flanco o una cabeza sobre stock no retirado,
o un corredor que pierda su guarda. No hay impedimento físico que
justifique sustituir herramienta o modificar pieza. No se generaliza esta
envolvente a otras muñequillas ni se atribuyen capacidad, rpm o tiempos.

##### C4: enlaces y hombros de M1, retirada conectada al corredor y fijación del relevo

La evidencia vigente para estos tres pasos de M1 es
`c4_enlaces_retirada_relevo_1212` en
[`geometria-montaje-excentrico-fusion.json`](../data/fabricacion/geometria-montaje-excentrico-fusion.json).
Parte de los extremos $X_c = -544\text{ mm}$ ($\text{signo}=+1$)
y $X_c = -508\text{ mm}$ ($\text{signo}=-1$), a radio de centro $R_c = 32,55\text{ mm}$,
ya cerrados en `c4_apertura_filo_completo_1212`, sin reclasificar el filo ni
rehacer la apertura desde H0.

En BRep de M1 ($Y=0,\,Z=44\text{ mm}$), H0 presenta el cilindro $r = 32,50\text{ mm}$
en $X \in [-545,0;\,-507,0]\text{ mm}$, los toros de enlace $R = 34,0\text{ mm},\,r = 1,5\text{ mm}$
en $X \in [-546,5;\,-545,0]$ y $[-507,0;\,-505,5]\text{ mm}$ ($r \in [32,50;\,34,00]\text{ mm}$
para excursión axial fuera del cilindro $\xi = |X + 526| - 19,0 \in [0;\,1,5]\text{ mm}$) y los
hombros planos en $X = -546,5$ y $-505,5\text{ mm}$ ($r \in [34,00;\,35,50]\text{ mm}$, ya en la
cota axial final del objetivo, con sobreespesor axial nulo en H0). En H4 de la
serie `reserva-local`, el recorte dentro de la ventana cilíndrica de radio
$32,60\text{ mm}$ deja el cilindro inferior $r = 30,30\text{ mm}$, el toro inferior
$R = 31,5\text{ mm},\,r = 1,2\text{ mm}$ en $\xi \in [0;\,1,20]\text{ mm}$ ($r \in [30,30;\,31,50]\text{ mm}$)
y el hombro plano en $X = -546,2$ y $-505,8\text{ mm}$ ($r \in [31,50;\,32,60]\text{ mm}$), pero
conserva un techo cilíndrico en $r = 32,60\text{ mm}$ desde
$\xi = \sqrt{1,5^2 - 1,4^2} = \sqrt{0,29} = 0,53851648\text{ mm}$ ($X = -545,538516$ y
$-506,461484\text{ mm}$) hasta $\xi = 1,20\text{ mm}$ y coincide íntegramente con H0 para
todo $r \ge 32,60\text{ mm}$ ($0,0\text{ mm}^3$ de $\text{H0}\setminus\text{H4}$ por encima de
$r = 32,60\text{ mm}$).

1. **Recorrido de los dos enlaces fuera del soporte cilíndrico y frontera con H4 en el resto del enlace y hombro:**
   - **Tramo admisible fuera de $[-545,0;\,-507,0]\text{ mm}$ (`E1 + E2`):**
     en ambos signos, el avance axial `E1` continúa desde $|X_c + 526| = 18,00\text{ mm}$ hasta
     $18,60\text{ mm}$ ($X_c = -544,60$ y $-507,40\text{ mm}$) a $R_c = 32,55\text{ mm}$, $f_x = 0,01\text{ mm/rev}$
     ($60$ vueltas), y enlaza con la rampa oblicua `E2` sobre el toro de enlace desde
     $|X_c + 526| = 18,60\text{ mm},\,R_c = 32,55\text{ mm}$ hasta $|X_c + 526| = 19,14\text{ mm}$
     ($X_c = -545,14$ y $-506,86\text{ mm},\,R_c = 32,766\text{ mm}$) con $f_x = 0,01\text{ mm/rev}$ y
     $f_r = +0,004\text{ mm/rev}$ ($54$ vueltas, pendiente $dR_c/d|X_c| = 0,40 > \max_{\xi \le \sqrt{0,29}} dr_{\text{H0}}/d\xi = 0,384655$).
     El labio del mango y el arco de punta salen $0,537379\text{ mm}$ y $0,536875\text{ mm}$ fuera del
     cilindro $[-545,0;\,-507,0]\text{ mm}$. En todo el tramo solo engranan `arco_activo` y
     `recta_activa` ($u \in [-0,387706;\,+0,664613]\text{ mm}$), mientras `otra_recta_adyacente`
     permanece fuera de H0; se verifica $\max |f'(u)| = 4,571002 \le L = 20,118228$,
     $(f_r + |f'|f_x)/(2\pi r_{\min}) \le 0,00024369 < \tan(7^\circ) = 0,12278456$, intersección de la
     envolvente de revolución de corte con H4 igual a $0,0\text{ mm}^3$ ($0,478968\text{ mm}^3$ sobre H0
     por signo) y holgura radial continua de $360^\circ$ del mango frente a H0 de al menos
     $0,762040\text{ mm}$ sobre todo el soporte axial ocupado ($[-545,537379;\,-514,447379]$ y
     $[-537,552621;\,-506,462621]\text{ mm}$).
   - **Bloqueo geométrico del bolsillo profundo del enlace ($\xi \in [0,538516;\,1,20]\text{ mm}$) y del hombro:**
     por el ángulo de posición de $93^\circ$ del `SDJCR 1212K 07-S`, el borde secundario
     `otra_recta_adyacente` (`arista 16`) asciende desde $(u_0,\,v_0) = (-0,396331;\,+0,020771)\text{ mm}$
     hasta $(-0,041340;\,+6,794404)\text{ mm}$ inclinado $3^\circ$ hacia la pared frontal ($du/dv = \tan 3^\circ$).
     Cualquier pose con $R_c < 32,996875\text{ mm}$ que rebase $|X_c + 526| = 19,143729\text{ mm}$ a
     $R_c = 32,55\text{ mm}$ (o $\theta > 16,512^\circ$ en el enlace real de H4 centrado en
     $X = -545,0$ y $-507,0\text{ mm}$) hace que `otra_recta_adyacente` y su flanco (`cara 3`)
     invadan el collar protegido de H4 en $r \in [32,60;\,35,50]\text{ mm}$: $0,027559\text{ mm}^3$ en
     $X_c = -545,50\text{ mm},\,R_c = 32,55\text{ mm}$; $0,171564\text{ mm}^3$ en la tangencia
     $X_c = -545,803125\text{ mm},\,R_c = 32,55\text{ mm}$; $0,834877\text{ mm}^3$ en
     $X_c = -546,20\text{ mm},\,R_c = 32,55\text{ mm}$; y $0,133052\text{ mm}^3$ en el extremo de $90^\circ$
     del enlace real de H4 ($X_c = -545,803125\text{ mm},\,R_c = 31,50\text{ mm}$), donde además el
     mango invade H0 en $0,036399\text{ mm}^3$. El muestreo previo `enlaces_reserva_H4` de
     `c4_verificacion_1212` dio $0,0\text{ mm}^3$ porque situó el centro del arco en
     $a + 1,2 = -543,8\text{ mm}$ y $b - 1,2 = -508,2\text{ mm}$, dentro del cilindro.

2. **Retirada conectada hasta el corredor central ($R_c = 33\text{–}100\text{ mm}$, fase cero):**
   - **Retirada radial `R1` en el extremo del corte:** desde $X_c = -545,14$ y $-506,86\text{ mm}$,
     el centro de punta se retira de $R_c = 32,766\text{ mm}$ a $R_c = 33,00\text{ mm}$ con
     $f_r = +0,005\text{ mm/rev}$ y $f_x = 0$ ($46,8$ vueltas; también verificada desde
     $X_c = -544,0$ y $-508,0\text{ mm}$, $R_c = 32,55 \to 33,00\text{ mm}$ en $90,0$ vueltas), con
     $\tan\alpha_{\text{req}} = 2,475\times 10^{-5} \ll \tan(7^\circ)$, holgura mínima contra H4 al
     inicio de $0,034833\text{ mm}$ y holgura al alcanzar $R_c = 33,00\text{ mm}$ de $0,093373\text{ mm}$
     frente a H0 y frente a la cota superior conservadora del estado residual (`0,103125 mm`
     desde $X_c = -544,0$ y $-508,0\text{ mm}$).
   - **Retorno axial continuo `R2` al corredor central con husillo parado en fase cero ($\theta = 0$):**
     tras detener y enclavar el husillo en $\theta = 0$, el conjunto completo se traslada
     axialmente a $R_c = 33,00\text{ mm}$ desde $X_c = -545,14$ y $-506,86\text{ mm}$ hasta
     $X_c = -526,00\text{ mm}$. Con cota de Lipschitz $|\Delta d| \le |\Delta X_c|$ y guarda de
     $0,001\text{ mm}$ ($95$ pasos certificados por signo), la distancia mínima 3D del conjunto
     completo es $0,093373\text{ mm}$ frente a H0 y frente al sólido residual conservador,
     llegando a $(X_c = -526,00\text{ mm},\,R_c = 33,00\text{ mm})$ con $0,103125\text{ mm}$ frente a H0
     y $0,450000\text{ mm}$ frente al cilindro residual ya abierto, donde empalma continuamente
     con el corredor radial $R_c \in [33,0;\,100,0]\text{ mm}$ de `c4_verificacion_1212`
     ($63,586939\text{ mm}$ y $61,202912\text{ mm}$ en $R_c = 100,0\text{ mm}$).

3. **Mecanismo y fijación 3-2-1 del relevo con husillo parado, pieza sostenida y referencias conservadas:**
   - **Condición de estado de la pieza:** el relevo se ejecuta exclusivamente en
     $X_c = -526,0\text{ mm},\,R_c = 100,0\text{ mm}$ con el husillo principal detenido y enclavado
     en fase cero ($\theta = 0$, freno/bloqueo de eje C activo) y el cigüeñal sostenido entre
     el plato excéntrico ($e = 44\text{ mm}$) y el contrapunto sin abrir garras ni perder las
     referencias axial ni angular.
   - **Fijación 3-2-1 del mango $12\times 12\text{ mm}$ sobre caras BRep reales:**
     1. *Apoyo primario basal (3 puntos, restringe $T_z,\,R_x,\,R_y$):* `Face 19` del mango
        ($y_{\text{loc}} = 0,0\text{ mm}$, $y_{\text{rel}} = -12,0\text{ mm}$, área $1.429,373\text{ mm}^2$,
        normal exterior $-\text{signo}\cdot Z$), con apriete superior sobre `Face 16`
        ($y_{\text{loc}} = 11,95\text{ mm}$, área $1.341,994\text{ mm}^2$).
     2. *Apoyo secundario lateral (2 puntos, restringe $T_x,\,R_z$):* `Face 17` trasera del mango,
        opuesta al filo (`x_loc = -0,05 mm`, $x_{\text{rel}} = +11,552621\text{ mm}$, área
        $1.399,013\text{ mm}^2$, normal exterior $+\text{signo}\cdot X$, que recibe la componente
        axial de corte), con cuña lateral sobre `Face 20` ($x_{\text{loc}} = -12,0\text{ mm}$, área
        $1.347,064\text{ mm}^2$).
     3. *Tope terciario axial-radial (1 punto, restringe $T_y$ / radio $R_c$):* `Face 24` de cola
        del mango ($z_{\text{loc}} = 0,0\text{ mm}$, $z_{\text{rel}} = +124,603233\text{ mm}$, área
        $142,490\text{ mm}^2$, normal exterior $+Y$).
   - **Cota de voladizo y envolvente BRep del portaherramientas:** se fija un voladizo libre
     $L_{\text{voladizo}} = 60,0\text{ mm}$ desde el centro de punta, un cuello guiado estrecho en
     $z_{\text{rel}} \in [60,0;\,98,0]\text{ mm}$ (contenido en $X \in [-545,54;\,-506,46] \subset [-548,5;\,-503,5]\text{ mm}$,
     donde H0 tiene $r \le 35,50\text{ mm}$ frente a $r_{\text{cuello}} \ge 92,55\text{ mm}$) y un cuerpo de
     amarre $36\times 36\text{ mm}$ en $z_{\text{rel}} \in [98,0;\,125,0]\text{ mm}$ más brida de indexación
     $\varnothing 80\text{ mm}$ en $z_{\text{rel}} \in [125,0;\,145,0]\text{ mm}$ ($r_{\min} = 130,55\text{ mm}$ en
     $R_c = 32,55\text{ mm}$, exterior al radio orbital máximo de $130,0\text{ mm}$ de los contrapesos
     de H0 alrededor de M1, con $0,0\text{ mm}^3$ de H0 fuera de $r = 129,0\text{ mm}$). Durante el
     corte, el conjunto no cortante (`holder + bloque`) mantiene holgura mínima 3D frente a H0
     de $0,946915\text{ mm}$ en $X_c = -544,0$ y $-508,0\text{ mm}$ y de $1,162370\text{ mm}$ en
     $X_c = -545,14$ y $-506,86\text{ mm}$.
   - **Mecanismo de relevo verificado en $R_c = 100,0\text{ mm},\,X_c = -526,0\text{ mm}$:**
     - *Alternativa `M-R1` (unidad indexable $0^\circ / 180^\circ$ alrededor de $+Y$ con topes rígidos y enclavamiento):*
       el barrido continuo $\psi \in [0,\,\pi]$ del conjunto completo (`plaquita + mango + bloque + brida`),
       certificado por cota de Lipschitz ($L_{\text{rot}} = 150\text{ mm/rad}$, guarda $10,0\text{ mm}$,
       $6$ pasos), mantiene una distancia mínima 3D a H0 de $60,042173\text{ mm}$ si el eje de giro
       pasa por el centro de punta $(-526,0;\,100,0;\,44,0)\text{ mm}$ y de $61,839341\text{ mm}$ si
       pasa por el eje geométrico del mango $(-520,397379;\,100,0;\,50,0)\text{ mm}$, seguido en este
       segundo caso de la compensación lineal del carro $\Delta X = -11,205242\text{ mm}$ y
       $\Delta Z = -12,0\text{ mm}$ en $R_c = 100,0\text{ mm}$ (holgura final $61,202912\text{ mm}$).
     - *Alternativa `M-R2` (bloque doble con dos estaciones 3-2-1 fijas a $180^\circ$):* dos
       alojamientos 3-2-1 opuestos sobre el carro transversal separados $\ge 65,0\text{ mm}$ en $X$
       ejecutan el relevo en $R_c = 100,0\text{ mm}$ por traslación lineal entre estaciones
       precalibradas sin giro mecánico ($63,586939\text{ mm}$ de holgura en $R_c = 100,0\text{ mm}$ y
       $0,103125\text{ mm}$ en $R_c = 33,0\text{ mm}$).
   - Esta definición y comprobación geométrica del mecanismo y de la fijación 3-2-1 del mango no
     acredita una torreta comercial concreta en máquina (`C5`) ni rigidez bajo carga de corte (`C6`).

##### C1–C6: bolsillo bajo collar de H4, traslación a M4/M2/M3, conjunto comercial R0,79375, acabado, holgura frente a anillos y rigidez 12×12

La evidencia reproducible de este bloque es `c_pendientes_c1_c6_1212` en
[`geometria-montaje-excentrico-fusion.json`](../data/fabricacion/geometria-montaje-excentrico-fusion.json),
sobre la serie de estados `reserva-local` intacta (9 archivos CAD verificados por SHA-256).

1. **C1 / C4 · Barrera dura neutra ($\beta = 3^\circ,\,\psi = 0^\circ$) en las 9 capas radiales hasta H4, bolsillo en sombra bajo el techo $r = 32,60\text{ mm}$ y traslación a M4, M2 y M3:**
   - **Ecuación exacta de la barrera frontal bajo el collar de H4:** con los extremos BRep medidos de `otra_recta_adyacente` (`arista 16`), $(u_0,\,v_0) = (-0,39633075;\,+0,02077087)\text{ mm}$ y $(u_3,\,v_3) = (-0,04134003;\,+6,79440423)\text{ mm}$, la pendiente respecto a la radial es exactamente $du/dv = \tan 3^\circ = 0,0524077793$ ($\beta = 3,000000^\circ$; el signo de $u_3$ que daba $3,697^\circ$ queda corregido en esta ecuación y en `c_pendientes_c1_c6_1212`). Para no invadir la esquina del collar protegido de H4 en $(r = 32,60\text{ mm},\,\xi_c = \sqrt{0,29} = 0,53851648\text{ mm})$, el centro del arco de punta debe cumplir:
     $$\xi_{\text{prog}}(R_c) \le \xi_c + \tan 3^\circ\,(32,60 - R_c) - \frac{r_\varepsilon}{\cos 3^\circ}, \qquad \frac{r_\varepsilon}{\cos 3^\circ} = 0,39741965\text{ mm}\;\;(r_\varepsilon = 0,396875\text{ mm}),$$
     lo que genera una envolvente meridiana máxima independiente del radio de punta:
     $$\xi_{\max}(r) = \xi_c + \tan 3^\circ\,(32,60 - r),$$
     desde $\xi_{\max}(32,60) = 0,538516\text{ mm}$ hasta $\xi_{\max}(30,30) = 0,659054\text{ mm}$, cortando el toro cóncavo de H4 ($\xi_{\text{H4}}(r) = \sqrt{1,44 - (31,50 - r)^2}$) en:
     $$r^* = 30,490684\text{ mm}, \qquad \xi^* = 0,649061\text{ mm}, \qquad \theta^* = 32,743647^\circ.$$
   - **Verificación BRep de las 9 capas radiales hasta H4 y del tramo accesible del acuerdo de H4:**
     - En las **capas 1 a 8** ($r_{\text{cut}} \in [32,25;\,30,50]\text{ mm}$, $R_c \in [32,646875;\,30,896875]\text{ mm}$), cada semipasada avanza axialmente hasta $\xi_{\text{prog,barrera}}(R_c) \in [0,138640;\,0,230354]\text{ mm}$ ($|X_c - X_{\text{mid}}| \in [19,138640;\,19,230354]\text{ mm}$), donde el punto de tangencia inferior ya ha rebasado $\xi = 0$ y la arista a $3^\circ$ apoya exactamente sobre la frontera $\xi_{\max}(r)$ sin tocar H4 (**`0,0 mm³` de intersección de plaquita y `0,0 mm³` de mango contra H4** en las 8 capas, y holgura radial mínima del mango frente a H0 de $0,762040\text{ mm}$ en capa 1).
     - En la **capa 9** ($r_{\text{cut}} = 30,30\text{ mm}$, $R_c = 30,696875\text{ mm}$), la pasada cilíndrica llega a $\xi_{\text{prog}} = 0,0\text{ mm}$ ($|X_c - X_{\text{mid}}| = 19,000000\text{ mm}$) y a continuación asciende por el arco de acuerdo de H4 ($R_{\text{tray}} = 1,20 - 0,396875 = 0,803125\text{ mm}$) para todo $\theta \in [0^\circ,\,32,743647^\circ]$ hasta $(\xi_{\text{prog}} = 0,434396\text{ mm},\,R_c = 30,824424\text{ mm})$, con **`0,0 mm³` de intersección de plaquita y mango contra H4** en todo el tramo ($0^\circ,\,16^\circ,\,32,7436^\circ$). Rebasar $\theta^*$ hace que `otra_recta_adyacente` invada el collar de H4 ($0,006743\text{ mm}^3$ en $\theta = 45^\circ$ y $0,133052\text{ mm}^3$ en $\theta = 90^\circ$).
   - **Volumen del bolsillo bajo el techo $r = 32,60\text{ mm}$ y descarte cuantificado de guiñada $\psi \in [4^\circ,\,6^\circ]$:**
     - Del volumen total del bolsillo entre $\xi_c = 0,538516\text{ mm}$ y el hombro de H4 en $\xi = 1,20\text{ mm}$ bajo $r \le 32,60\text{ mm}$ ($245,556773\text{ mm}^3$ por hombro), la envolvente neutra ($\beta = 3^\circ$) evacua **$23,545325\text{ mm}^3$ por hombro** y deja en sombra bajo el collar **$222,011449\text{ mm}^3$ por hombro** ($444,022898\text{ mm}^3$ por muñequilla; $1.776,091592\text{ mm}^3$ en las 4 muñequillas), desglosados en $132,377710\text{ mm}^3$ sobre la corona anular $r \in [31,50;\,32,60]\text{ mm}$ y $89,633739\text{ mm}^3$ sobre la enjuta del acuerdo $r \in [30,490684;\,31,50]\text{ mm}$.
     - Una guiñada moderada $\psi \in [4^\circ,\,6^\circ]$ ($\beta = 3^\circ + \psi \in [7^\circ,\,9^\circ]$) **se descarta**: para alcanzar siquiera $(\xi = 1,20\text{ mm},\,r = 31,50\text{ mm})$ pasando bajo $(32,60;\,0,538516)$ se necesita $\beta \ge \arctan((1,20 - 0,538516)/1,10) = 31,0205^\circ \implies \psi \ge 28,0205^\circ$, lo que destruye la incidencia lateral de $7^\circ$ del flanco cónico ($\alpha_{\text{lat,eff}} = 7^\circ - \psi = -21,0205^\circ < 0$, talonamiento masivo). Con $\psi = 6^\circ$ ($\alpha_{\text{lat,eff}} = 1^\circ$ marginal), el límite sube solo a $\xi_{\max}(30,30) = 0,902839\text{ mm}$ ($\theta^* = 46,56^\circ$), dejando igualmente **$179,006129\text{ mm}^3$ por hombro** ($72,89\,\%$) sin vaciar, y el giro del mango $12\times 12\text{ mm}$ abate su esquina trasera $\Delta v \approx 11,55\sin 6^\circ - 12(1 - \cos 6^\circ) = 1,141\text{ mm}$ (o $0,887\text{ mm}$ en el extremo del cabezal), agotando la holgura radial de $0,762040\text{ mm}$ frente a H0.
     - La [sombra reconstruida sobre los ejes confirmados en el BRep](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/sombra), en Xmid=−526/−184/−412/−298 mm para M1/M4/M2/M3, mide **222,011448729 mm³ por hombro** (4 caras) y su intersección con P-CIG-5-C es **0 mm³ en los ocho hombros**. El volumen sombreado pertenece al espacio exterior del objetivo final; esta medición no ordena cambiar la ventana de preforma ni modifica los estados de corte.
   - **Traslación verificada en BRep a las cuatro muñequillas (`M1 -> M4 -> M2 -> M3`):**
     aplicando la transformación de eje excéntrico $(Y_{\text{pin}},\,Z_{\text{pin}})$ y el intervalo axial $[a,\,b] = [X_{\text{mid}} - 19,\,X_{\text{mid}} + 19]\text{ mm}$ de cada muñequilla sobre los pares de estados `H0 -> H1` (`M1`, $X_{\text{mid}} = -526\text{ mm}$, $Y=0, Z=+44$), `H1 -> H2` (`M4`, $X_{\text{mid}} = -94\text{ mm}$, $Y=0, Z=+44$), `H2 -> H3` (`M2`, $X_{\text{mid}} = -382\text{ mm}$, $Y=0, Z=-44$) y `H3 -> H4` (`M3`, $X_{\text{mid}} = -238\text{ mm}$, $Y=0, Z=-44$), la comprobación booleana 3D en `Xc_capa9_cilindro` ($\xi_{\text{prog}} = 0$) y `Xc_capa9_cruce_acuerdo_barrera` ($\theta^* = 32,743647^\circ$) arroja **`0,0 mm³` de invasión de plaquita y `0,0 mm³` de mango contra el estado de salida `state_out`** en ambos signos (`+1` y `-1`) de las cuatro muñequillas.

2. **C2 · Conjunto comercial completo `SDJCR 1212K 07-S` (`5749426`) + `DCMT 07 02 08-PM 4335` (`7080700`) + tornillo `5513 020-03`:**
   - **STEP oficial del fabricante de la plaquita de acabado:** se incorpora y firma en
     [`DCMT-070208-PM-4335-fabricante.stp`](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/DCMT-070208-PM-4335-fabricante.stp)
     (`30.172` bytes, SHA-256 `2e7c7b9e3987d7680fd92742703788a16fcf2a8a1d8a288143342a3297efb460`, `1` sólido BRep, `14` caras, `29` aristas, volumen $84,671917\text{ mm}^3$, $IC = 6,35\text{ mm}$, espesor $S = 2,38125\text{ mm}$, agujero $D_1 = 2,80\text{ mm}$, radio de punta real $r_\varepsilon = 0,79375\text{ mm}$, incidencia $\alpha_n = 7^\circ$, ángulo de punta $55^\circ$, longitud de filo $LE = 6,9519\text{ mm}$).
   - **Asiento CSW y posición exacta del centro de punta `NOSE_08`:** al aplicar la misma transformación rígida CSW de la ocurrencia `IsoTurningInsert:1` del STEP `SDJCR-1212K07-S-fabricante.stp` (sistema de coordenadas de asiento invariantemente referido al círculo inscrito $IC = 6,35\text{ mm}$), las caras de la plaquita `7080700` encajan sobre el alojamiento del mango con **distancia BRep $0,000000\text{ mm}$** en el apoyo basal (`Face 4` del mango, $y = 9,61875\text{ mm}$, área $29,9874\text{ mm}^2$ frente a $28,1173\text{ mm}^2$ de la base de plaquita) y **distancia BRep $0,000000\text{ mm}$** en las dos paredes laterales a $7^\circ$ del bolsillo (`Face 5`, normal $[-0,832541,\,-0,121869,\,-0,540392]$, y `Face 6`, normal $[0,051946,\,-0,121869,\,-0,991184]$). El centro del arco de punta activo ($r_\varepsilon = 0,79375\text{ mm}$) queda determinado sin inferencia en coordenadas locales del mango:
     $$\text{NOSE}_{08} = (-11,16638963;\;12,00000000;\;-123,86265913)\text{ mm},$$
     desplazado $0,85950436\text{ mm}$ desde $\text{NOSE}_{04} = (-11,60262135;\,12,0;\,-124,60323251)\text{ mm}$ sobre la bisectriz de $27,5^\circ$, situando las tangentes extremas del filo en $X_{\min} = -11,960140\text{ mm}$ ($WF = 5,960140\text{ mm}$) y $Z_{\min} = -124,656409\text{ mm}$ ($LF = 124,656409\text{ mm}$, $LPR = 14,656409\text{ mm}$).
   - **Tornillo de sujeción y par de apriete de catálogo:** el repuesto oficial de Sandvik Coromant para `SDJCR 1212K 07-S` (`5749426`) es el tornillo avellanado **`5513 020-03`** (rosca métrica **`M2.5`**, llave Torx Plus **`5680 051-02`** tamaño **`7IP`**, par de apriete nominal **$TQ = 0,9\text{ N·m}$**). Su representación BRep coaxial con el taladro roscado del mango (`Face 2` / `Face 3`, eje $(X = -8,549001\text{ mm},\,Z = -119,419214\text{ mm})$, $R = 1,025\text{ mm}$) y con el avellanado cónico de la plaquita `7080700` verifica excentricidad $0,000000\text{ mm}$, contacto $0,000000\text{ mm}$ con asiento y plaquita, y cabeza enrasada en $Y_{\max} = 12,000000\text{ mm}$ (**saliente sobre la cara de desprendimiento igual a $0,000000\text{ mm}$**).

3. **C3 · Barrido de acabado con `DCMT 07 02 08-PM 4335` ($r_\varepsilon = 0,79375\text{ mm}$) y conexión `R1 + R2` al corredor central:**
   - **Acabado cilíndrico bajo el techo congelado de H4 ($r = 32,60\text{ mm}$):** para la pasada de acabado cilíndrico a $r_{\text{cut}} = 30,00\text{ mm}$ ($R_c = 30,79375\text{ mm}$), la barrera neutra bajo el collar de H4 vale $\xi_{\text{prog,barrera}}(30,79375) = \sqrt{0,29} + \tan 3^\circ(32,60 - 30,79375) - 0,79375/\cos 3^\circ = -0,161661\text{ mm}$ (en M1: $X_c \in [-544,838339;\,-507,161661]\text{ mm}$, dejando la tangencia del radio de punta en $\xi = -0,161661\text{ mm}$ y el borde frontal a $0,633178\text{ mm}$ dentro del acuerdo). En todo ese recorrido, la intersección BRep de la plaquita `7080700` y del mango contra el collar de H4 y contra `ciguenal-estudio.f3d` (`final`) es **`0,0 mm³`**, con distancia mínima del mango a H4 de $1,701475\text{ mm}$ y a `final` de $2,001475\text{ mm}$.
   - **Barrido completo $0^\circ\text{–}90^\circ$ del acuerdo cóncavo $R = 1,50\text{ mm}$ frente a `ciguenal-estudio.f3d` (`final`):** en la geometría objetivo `final`, el acuerdo cóncavo ($R_{\text{toro}} = 31,50\text{ mm},\,r_{\text{acuerdo}} = 1,50\text{ mm}$) desemboca en el hombro plano $\xi = 1,50\text{ mm}$ abierto hasta $r = 35,50\text{ mm}$, donde la pared del contrapeso retrocede a $\xi = 3,50\text{ mm}$ para $r > 35,50\text{ mm}$. Frente a esa esquina $(r = 35,50\text{ mm},\,\xi = 1,50\text{ mm})$, el centro de punta en $R_c = 31,50\text{ mm}$ dispone de $\xi_{\text{prog,max}} = 1,50 + 4,00\tan 3^\circ - 0,79375/\cos 3^\circ = +0,951805\text{ mm} > \xi_{\text{prog}}(\varphi = 90^\circ) = 1,50 - 0,79375 = +0,706250\text{ mm}$ (holgura axial del flanco secundario al hombro de $+0,245555\text{ mm}$). La verificación BRep sobre el arco completo $\varphi \in \{0^\circ, 15^\circ, 30^\circ, 45^\circ, 60^\circ, 75^\circ, 90^\circ\}$ ($R_{\text{tray}} = 0,70625\text{ mm}$) confirma **`0,0 mm³` de intersección de la plaquita `7080700` y `0,0 mm³` del mango contra `final`** en ambos signos (`+1` y `-1`), con holgura mínima del mango a `final` de $1,656859\text{ mm}$ en $\varphi = 90^\circ$.
   - **Conexión segura de entrada/salida `R1 + R2` al corredor central $R_c = 33\text{–}100\text{ mm}$:** desde el extremo de acabado bajo H4 ($\xi_{\text{prog}} = -0,161661\text{ mm}$), la retirada radial `R1` ($R_c = 30,79375 \to 33,00\text{ mm}$) llega a $R_c = 33,00\text{ mm}$ con $0,0\text{ mm}^3$ de intersección (holgura mínima del conjunto a `final` de $0,867911\text{ mm}$ y a H4 de $0,012630\text{ mm}$), y el retorno axial `R2` en fase cero a $R_c = 33,00\text{ mm}$ hasta $X_c = X_{\text{mid}}$ mantiene holgura mínima de $1,906250\text{ mm}$ frente a H4 y $2,206250\text{ mm}$ frente a `final`, empalmando en $(X_{\text{mid}},\,R_c = 100,0\text{ mm})$ con $60,695134\text{ mm}$ de holgura a H4 y $63,560744\text{ mm}$ a `final`.

4. **C5 · Paso del conjunto completo `[plaquita + mango + bloque 3-2-1]` frente a las parejas de anillos activos de `propuesta_contactos_B` en M1, M4, M2 y M3:**
   - **Verificación BRep 3D de `M-R1` frente a los apoyos activos en las cuatro muñequillas:** reconstruyendo en su posición global de cada muñequilla los dos anillos excéntricos ideales activos de `propuesta_contactos_B` ($\varnothing_{\text{ext}} = 216\text{ mm}$, anchura $16\text{ mm}$: anillos `1` y `2` en M1, `4` y `5` en M4, `2` y `3` en M2, `3` y `4` en M3), la distancia mínima 3D entre el conjunto completo `assy_relevo` (`plaquita + mango + cuello + bloque 36×36 + brida Ø80`) en configuración `M-R1` y los dos anillos activos es:
     - **En corte capa 1** ($R_c = 32,646875\text{ mm},\,\xi_{\text{prog}} = 0,138640\text{ mm}$): **$27,462621\text{ mm}$** en las 4 muñequillas y ambos signos (`+1` y `-1`).
     - **En corte capa 9 en acuerdo** ($R_c = 30,824424\text{ mm},\,\theta^* = 32,743647^\circ$): **$27,406875\text{ mm}$** en las 4 muñequillas y ambos signos, con holgura simultánea del bloque no cortante a la pieza `state_in` de $1,170604\text{ mm}$.
     - **En el corredor central** ($X_c = X_{\text{mid}}$): **$35,447379\text{ mm}$** en $R_c = 33,00\text{ mm}$ y **$39,513554\text{ mm}$** en el punto de relevo $R_c = 100,00\text{ mm}$ para las 4 muñequillas.
   - **Descarte de `M-R2` co-radial estrecho ($\Delta X = 65\text{ mm}$) y envolvente radial al eje principal:** cuando la estación activa de un bloque doble co-radial `M-R2` ($\Delta X = 65\text{ mm}$) corta en $\xi_{\text{prog}} = 0,434396\text{ mm}$ ($|X_{\text{act}} - X_{\text{mid}}| = 19,434396\text{ mm}$, $R_c = 30,824424\text{ mm}$), la estación pasiva desplazada $65\text{ mm}$ queda a $|X_{\text{inact}} - X_{\text{mid}}| = 45,565604\text{ mm}$ al mismo radio $R_c = 30,82\text{ mm}$, dentro del soporte axial del muñón/contrapeso adyacente (**distancia a pieza $0,000000\text{ mm}$ —colisión directa— y holgura al anillo activo de solo $0,648436\text{ mm}$**). Por tanto, `C5` selecciona como solución ejecutable **`M-R1`** (estación única indexable $0^\circ / 180^\circ$ alrededor de $+Y$ en $R_c = 100\text{ mm}$), mientras que `M-R2` exigiría retracción radial independiente de la estación pasiva a $R_c > 130\text{ mm}$ o separación axial $\Delta X \ge 155\text{ mm}$ fuera del cigüeñal. El [cierre medido con las carcasas y la unidad M-R1 completa](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3) sustituye las cotas radiales anteriores de 182,63/248,53 mm: incluyendo la brida Ø80, el radio máximo queda en **199,347711–199,347717 mm en apertura de corte** y **261,777598–261,777604 mm durante el relevo**. Las cotas anteriores no contenían la extensión transversal de la brida. Se conserva la estación y sus dimensiones; la envolvente de giro supera Ø523,555195 mm, sin margen físico añadido. Las holguras e intersecciones frente a anillos, carcasas y pieza están en ese JSON; no se selecciona una torreta comercial.

5. **C6 · Fuerzas de corte de Kienzle en 3 componentes, rigidez del mango $12\times 12\text{ mm}$ en voladizo $L = 60\text{ mm}$ y frontera del rompevirutas `-PM`:**
   - **Parámetros mecánicos y triaxiales de corte (`42CrMo4+QT`, ~300 HB):** con los coeficientes específicos de Kienzle contrastados para `42CrMo4+QT` ($k_{c1.1} = 1.900\text{ N/mm}^2,\,m_c = 0,25$ de catálogo Sandvik ISO P / CMC 02.2; $k_{f1.1} = 334\text{ N/mm}^2,\,m_f = 0,67$ y $k_{p1.1} = 271\text{ N/mm}^2,\,m_p = 0,48$ de Klocke/König y Degner/Dubbel) más el factor de proyección radial y *ploughing* en el arco de punta cuando $a_p \le r_\varepsilon$ ($F_{p,\text{eff}} = \max(F_{p,\text{Kienzle}},\,\eta_{p/c} F_c)$ con $\eta_{p/c} \in [0,65;\,1,20]$) y las propiedades del mango de acero bonificado $12\times 12\text{ mm}$ ($A = 144\text{ mm}^2$, $I_x = I_z = 1.728\text{ mm}^4$, $W = 288\text{ mm}^3$, $E = 210\text{ GPa}$, $R_{p0,2} = 850\text{ MPa}$, rigidez en punta $k = 3EI/L^3 = 5.040,0\text{ N/mm}$ para $L = 60\text{ mm}$):

     | Régimen evaluado | $a_p$ (mm) | $f_n$ (mm/rev) | $F_c$ (N) | $F_f$ (N) | $F_{p,\text{eff}}$ (N) | $F_b = \sqrt{F_c^2 + F_f^2}$ (N) | Deflexión $\delta_b$ ($L=60$, mm) | Deflexión radial $\delta_p$ (mm) | $\sigma_{\text{tot}}$ (MPa) | Factor $SF_{R_{p0,2}}$ | Par corte $M_{\text{corte}}$ (N·m) |
     | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
     | Apertura / rampa `E1+E2` (`R0,4`) | 0,30 | 0,0100 | 18,07 | 22,04 | 19,88 | 28,50 | 0,005655 | 0,000040 | 6,076 | 139,89 | 0,588 |
     | Desbaste por capas nominal (`R0,4`) | 0,25 | 0,1000 | 84,50 | 39,09 | 76,05 | 93,10 | 0,018473 | 0,000151 | 19,924 | 42,66 | 2,750 |
     | Desbaste ligero (`R0,4`, $a_{p,\min}$ cat.) | 0,30 | 0,1000 | 101,40 | 46,91 | 86,19 | 111,72 | 0,022167 | 0,000171 | 23,874 | 35,60 | 3,301 |
     | Desbaste medio (`R0,4`) | 0,50 | 0,1000 | 169,00 | 78,19 | 109,85 | 186,20 | 0,036945 | 0,000218 | 39,555 | 21,49 | 5,501 |
     | Acabado reserva `0,30 mm` (`R0,8`, $Ra \le 0,8\,\mu\text{m}$) | 0,30 | 0,0836 | 88,68 | 44,19 | 106,38 | 99,07 | 0,019656 | 0,000211 | 21,377 | 39,76 | 2,660 |
     | Acabado reserva `0,30 mm` (`R0,8`, $f_n = 0,10$) | 0,30 | 0,1000 | 101,40 | 46,91 | 116,61 | 111,72 | 0,022167 | 0,000231 | 24,085 | 35,29 | 3,042 |

   - **Sensibilidad al voladizo $L \in [45,\,60]\text{ mm}$ y par sobre el amarre excéntrico:** aunque la inercia del mango $12\times 12\text{ mm}$ es $0,1296$ veces la del $20\times 20\text{ mm}$, en las profundidades del plan ($a_p = 0,25\text{–}0,30\text{ mm}$, $f_n \le 0,10\text{ mm/rev}$) la tensión máxima en el empotramiento es $\sigma_{\text{tot}} \le 24,09\text{ MPa}$ ($SF \ge 35,3$ frente a $R_{p0,2} = 850\text{ MPa}$) y la deflexión elástica en punta a $L = 60\text{ mm}$ es $\delta_b = 0,0185\text{–}0,0222\text{ mm}$ (que se reduce a $\delta_b = 0,0126\text{ mm}$ en $L = 50\text{ mm}$ y a $\delta_b = 0,0092\text{ mm}$ en $L = 45\text{ mm}$), mientras que el desplazamiento radial directo por compresión axial del mango bajo $F_{p,\text{eff}} \le 116,6\text{ N}$ es de solo $0,23\,\mu\text{m}$ (la desviación dimensional radial procede de la flexión del cigüeñal/apoyos en B y del rizado $\Delta r \approx \delta_b^2/(2R_c) < 0,01\,\mu\text{m}$). Además, el par de corte sobre el eje excéntrico cae a $M_{\text{corte}} = 2,66\text{–}5,50\text{ N·m}$, frente a los $181,8\text{ N·m}$ del desbaste pesado que saturaban los $144\text{ N·m}$ de fricción del doble plato.
   - **Frontera operativa del rompevirutas `-PM` frente a `-PF`:** en `DCMT 07 02 04-PM 4335` (`7080699`, ventana de catálogo $a_p = 0,30\text{–}2,20\text{ mm}$, $f_n = 0,06\text{–}0,17\text{ mm/rev}$), el desbaste a $a_p = 0,30\text{–}0,50\text{ mm}$ y $f_n = 0,08\text{–}0,10\text{ mm/rev}$ entra en catálogo, mientras que en la apertura/rampa a $f_n = 0,01\text{ mm/rev}$ el espesor de viruta es inferior al redondeo de filo CVD ($r_\beta \approx 25\text{–}35\,\mu\text{m}$), dominando el frotamiento (*ploughing*) y la viruta continua sin rotura hasta alcanzar $f_n \ge 0,06\text{ mm/rev}$. En cambio, en `DCMT 07 02 08-PM 4335` (`7080700`, ventana de catálogo $a_p = 0,60\text{–}2,20\text{ mm}$, $f_n = 0,08\text{–}0,23\text{ mm/rev}$), la reserva de acabado de $a_p = 0,30\text{ mm}$ queda a la mitad del mínimo recomendado ($a_{p,\min} = 0,60\text{ mm}$), disparando $F_p/F_c \approx 1,15$ y generando viruta en cinta sin alcanzar la fosa deflectora `-PM`; si se prioriza control de viruta y menor fuerza pasiva en $a_p = 0,30\text{ mm}$ manteniendo el mismo asiento CoroTurn 107 tamaño 07, la alternativa directa de catálogo es el rompevirutas de acabado **`-PF`** (`DCMT 07 02 08-PF` / `04-PF`, $a_{p,\min} = 0,10\text{–}0,15\text{ mm}$).

#### Cierre de estudio de las áreas B, D, E y F del montaje excéntrico CIG-02M

La evidencia reproducible de este cierre conjunto es `cierre_areas_B_D_E_F` en
[`comprobacion-montaje-excentrico.json`](../data/fabricacion/comprobacion-montaje-excentrico.json),
generada por [`calcular_montaje_excentrico.py`](../scripts/calcular_montaje_excentrico.py)
y enlazada en [`casos-comprobacion-amarres.json`](../data/fabricacion/casos-comprobacion-amarres.json) (`CIG-EXC`),
[`operaciones-estudio.json`](../data/fabricacion/operaciones-estudio.json) (`CIG-02M`) y
[`tiempos-ruta-estudio.json`](../data/fabricacion/tiempos-ruta-estudio.json) (`propuesta_excentrica_desarrollada_A_F`).

1. **Área B · Platos, transmisión de par sin deslizamiento, reparto torsional y apoyos orbitales:**
   - **Agarre y presiones sobre las superficies preparadas en `CIG-01`:** en el extremo de brida ($\varnothing 154,0\text{ mm}$, $X \in [-658,7;\,-642,0]\text{ mm}$, $L = 16,7\text{ mm}$, tope axial en $X = -658,7\text{ mm}$) y en el extremo de nariz ($\varnothing 34,0\text{ mm}$, $X \in [32,0;\,72,0]\text{ mm}$, $L = 40,0\text{ mm}$, tope en $X = 72,0\text{ mm}$), la fuerza normal de estudio $N = 15.000\text{ N}$ por plato produce presiones medias sobre mordazas envolventes ($270^\circ$) de **$2,473\text{ MPa}$ en brida** y **$4,681\text{ MPa}$ en nariz** ($\ll 80\text{ MPa}$).
   - **Cierre del déficit de par con las cargas verificadas de `C6`:** sustituyendo el corte pesado hipotético del antecedente ($F_t = 3.000\text{ N} \implies M_{\text{may}} = 181,8\text{ N·m}$) por las fuerzas triaxiales de Kienzle del conjunto `SDJCR 1212K 07-S` ($M_{\text{corte,may}\times 2} = 5,493\text{ N·m}$ en $a_p = 0,25\text{ mm}$ y $10,985\text{ N·m}$ en $a_p = 0,50\text{ mm}$), más el par gravitatorio residual tras contrapesar ($0,122\text{ N·m}$) y el par de aceleración/frenado angular ($J_{\text{rot}} = 0,40\text{ kg·m}^2$, rampa de $2\text{ s}$ hasta $240\text{ rpm} \implies 5,027\text{ N·m}$), el **par envolvente total de diseño es $M_{\text{tot}} = 16,134\text{ N·m}$**. Incluso sin asumir reparto entre cabezales y con el coeficiente de fricción más desfavorable ($\mu = 0,10$), un solo extremo transmite por fricción **$25,50\text{ N·m}$ en nariz ($SF = 1,58$) y $115,50\text{ N·m}$ en brida ($SF = 7,16$)** (con $\mu = 0,15$: **$38,25\text{ N·m}$ en nariz y $173,25\text{ N·m}$ en brida**, suma $211,50\text{ N·m}$), sin necesidad de aumentar el apriete de $15\text{ kN}$. En las cuatro cajeras de arrastre positivo de brida ($20\times 8\times 1,5\text{ mm}$ a $r = 60\text{ mm}$), la fuerza tangencial bajo $M_{\text{tot}}$ es de $268,9\text{ N}$ y la presión cae de $130\text{ MPa}$ a **$8,96\text{ MPa}$ en un solo diente** ($2,24\text{ MPa}$ en 4 dientes).
   - **Reparto torsional y sincronismo `C1–C2`:** con rigidez torsional equivalente del cigüeñal $k_\theta \approx 1,113\times 10^5\text{ N·m/rad}$ entre brida ($X = -650,35\text{ mm}$) y nariz ($X = +52,0\text{ mm}$), el cabezal de brida absorbe el $82,3\,\%$ del par en `M1`, el $61,8\,\%$ en `M2`, el $41,3\,\%$ en `M3` y el $20,8\,\%$ en `M4`, con un desfase torsional elástico máximo bajo corte mayorado de **$0,00138^\circ < 0,006^\circ$** (dentro de la cuota de sincronismo de `transferencia_referencias_AC`).
   - **Reacciones y secuencia en las parejas de anillos excéntricos activos (`1-2`, `4-5`, `2-3`, `3-4`):** bajo $2 F_{yz}$ de `C6` ($227,35\text{ N}$ en $a_p = 0,25\text{ mm}$ y $403,11\text{ N}$ en $a_p = 0,50\text{ mm}$), las reacciones de corte en cada anillo activo son de $99,8\text{–}303,3\text{ N}$ (presión de corte $0,077\text{–}0,235\text{ MPa}$) y, sumando precarga de luneta ($1.500\text{ N}$) y mitad del peso propio ($142,8\text{ N}$), la presión proyectada total es de **$1,35\text{–}1,42\text{ MPa} \ll 80\text{ MPa}$**. Los cambios de pareja activa (`M1: 1-2 -> M4: 4-5 -> M2: 2-3 -> M3: 3-4`) y la única inversión de fase $0^\circ \to 180^\circ$ entre `M4` y `M2` se ejecutan con husillo detenido y enclavado en $\theta = 0^\circ$ manteniendo siempre $\ge 3$ apoyos cerrados.

2. **Área D · Contrapesado dinámico en dos planos sobre `H0–H4` y velocidad admisible:**
   - **Invarianza dentro de cada fase y evolución `H0 -> H4`:** a partir de las masas y centros de masas medidos en `estados_propuesta_A`, en la fase $0^\circ$ (eje $Z = +44\text{ mm}$, corte de `M1` y `M4`) el material retirado está centrado en el propio eje de giro ($r_{\text{loc}} \approx 0$), por lo que el desequilibrio estático respecto al eje activo permanece casi constante en **$U = 1,281798\text{ kg·m}$ (`H0`), $1,281828\text{ kg·m}$ (`H1`) y $1,281868\text{ kg·m}$ (`H2`)** (variación de solo $0,07\text{ g·m}$). Al pasar a la fase $180^\circ$ (eje $Z = -44\text{ mm}$, corte de `M2` y `M3`), las muñequillas `M1` y `M4` ya vaciadas quedan a $88\text{ mm}$ del nuevo eje y sitúan el desequilibrio en **$U = 1,256930\text{ kg·m}$ (`H2`), $1,256971\text{ kg·m}$ (`H3`) y $1,257006\text{ kg·m}$ (`H4`)**.
   - **Contrapesos en dos planos ($X_{\text{CW,B}} = -670\text{ mm}$ y $X_{\text{CW,N}} = +80\text{ mm}$, $R_{\text{CW}} = 110\text{ mm}$):** para anular simultáneamente la fuerza centrífuga resultante y el momento dinámico de cabeceo respecto al centro de masas ($x_G \approx -371,0\text{ mm}$), el plano de brida toma el $60,13\,\%$ y el de nariz el $39,87\,\%$, dando masas de contrapeso de **$m_{\text{CW,B}} = 6,942\text{ kg}$ en brida** y **$m_{\text{CW,N}} = 4,598\text{ kg}$ en nariz** a $R_{\text{CW}} = 110\text{ mm}$ (fijados con 4 tornillos `M12` clase 10.9 y tope radial positivo). El desequilibrio residual máximo en los 5 estados es $U_{\text{res}} \le 0,012468\text{ kg·m}$ con contrapeso fijo (o $\le 0,0050\text{ kg·m}$ con tope de dos posiciones $0^\circ / 180^\circ$).
   - **Intervalo de velocidad admisible adoptado ($180\text{–}300\text{ rpm}$, nominal $n = 240\text{ rpm}$):** a **$n = 240\text{ rpm}$** ($\omega = 25,133\text{ rad/s}$, $v_c = 45,69\text{ m/min}$ en $\varnothing 60,6\text{ mm}$ y $45,24\text{ m/min}$ en $\varnothing 60,0\text{ mm}$), la fuerza centrífuga residual cae de $5.584\text{ N}$ (a $630\text{ rpm}$ sin contrapesar) a solo **$7,88\text{ N}$** ($3,16\text{ N}$ con ajuste de 2 posiciones; $12,31\text{ N}$ a $300\text{ rpm}$), reduciendo la excitación dinámica en un **$99,86\,\%$**.

3. **Área E · Envolvente de giro completo y especificación funcional de máquina:**
   - **Antecedente anterior al cierre de carcasas:** el barrido alrededor del eje activo registraba radio máximo de contrapesos de pieza $128,95\text{ mm}$ ($\varnothing = 257,9\text{ mm}$), anillos excéntricos $\varnothing 180\text{ mm}$ (carcasa de luneta $\varnothing \approx 240\text{ mm}$), platos con contrapeso $\varnothing 320\text{ mm}$ y radio máximo de la unidad indexable `M-R1` respecto al eje principal de bancada de $182,63\text{ mm}$ en corte y $248,53\text{ mm}$ en el punto de relevo $R_c = 100\text{ mm}$ (**diámetro de volteo libre requerido $\ge 497,1\text{ mm}$**, holgura 3D a anillos activos $\ge 27,407\text{ mm}$ y a pieza en relevo $\ge 60,042\text{ mm}$). Los radios de M-R1 y el diámetro libre de este antecedente quedan sustituidos por la medición del sólido completo enlazada en C5.
   - La envolvente única del torno excéntrico, la que contiene la estación M-R1 medida con brida Ø80 mm y sin atribuirla al Haas ST-30LY: distancia útil entre platos $\ge 900\text{ mm}$, volteo sobre bancada mayor que $\varnothing 523{,}555195\text{ mm}$ y sobre carro $\ge 380\text{ mm}$, sincronismo electrónico `C1–C2` ($\le \pm 0,002^\circ$) con bloqueo hidráulico en $\theta = 0^\circ$, dos lunetas de rodamiento anular $\varnothing 180\text{ mm}$ con carcasa $\varnothing 240\text{ mm}$ y estación indexable `M-R1` ($0^\circ / 180^\circ$ en $R_c = 100\text{ mm}$). El mínimo previo de Ø520 mm sobre bancada no contiene por sí solo la envolvente medida de M-R1, superior a Ø523,555195 mm. La diferencia booleana deja 103,738276 mm³ fuera del cilindro de radio 260 mm, y ese volumen es solo de la brida Ø80. El mango, el cuello y el bloque 3-2-1 quedan dentro. Una brida de Ø69,650 mm cabe dentro del radio de 260 mm con 0 mm³ fuera ([`cierre-geometria-proceso.json`](../data/fabricacion/cierre-geometria-proceso.json#/intencion_3/brida_dentro_de_260)); no sustituye la brida medida y no se selecciona torreta comercial.

4. **Área F · Secuencia reproducible y tiempos de operación para `CIG-02M` a $240\text{ rpm}$:**
   - Por cada muñequilla a $n = 240\text{ rpm}$ ($4\text{ rev/s}$):
     - *Capa 1 ($r_{\text{cut}} = 32,25\text{ mm}$) + rampa exterior `E1+E2` (`04-PM`):* $1.076,913\text{ rev} = 269,228\text{ s}$.
     - *Capas cilíndricas 2 a 8 ($r_{\text{cut}} = 32,00 \to 30,50\text{ mm}$, 14 semipasadas, `04-PM`):* $3.164,000\text{ rev} = 791,000\text{ s}$.
     - *Capa 9 ($r_{\text{cut}} = 30,30\text{ mm}$) + ascenso acuerdo H4 ($\theta^* = 32,7436^\circ$, `04-PM`):* $532,920\text{ rev} = 133,230\text{ s}$.
     - *Subtotal premecanizado a $\varnothing 60,6\text{ mm}$ (reserva para `CIG-03`/`CIG-04`):* **$4.773,833\text{ rev} = 1.193,458\text{ s}$ por muñequilla** (**$4.773,833\text{ s}$ en las 4 muñequillas**).
     - *Escalón exterior $r \in [35,50;\,31,50]\text{ mm}$ + barrido $0^\circ\text{–}90^\circ$ del acuerdo $R = 1,50\text{ mm}$ y cilindrado a $\varnothing 60,0\text{ mm}$ con `DCMT 07 02 08-PM`:* $758,266\text{ rev} = 189,566\text{ s}$ por muñequilla (**$5.532,099\text{ s}$ de corte total en las 4 muñequillas**).
   - Sumando los auxiliares desglosados para las 4 muñequillas (`aproximacion = 240 s`, `cambios = 180 s`, `manipulacion = 420 s`, `control = 360 s`; total $1.200\text{ s}$), la residencia de estudio de `CIG-02M` queda en **$5.973,833\text{ s/pieza}$ hasta la reserva $\varnothing 60,6\text{ mm}$** (o **$6.732,099\text{ s/pieza}$ incluyendo el acabado con `R0,8`**), más $2.400\text{ s/lote}$ de preparación ($120\text{ s/pieza}$ en lote de $20$), situando la residencia secuencial completa de la ruta de cigüeñal con este desarrollo en **$12.028,885\text{ s} + R$** (resto vigente del escenario $6.055,052\text{ s} + R$, ya con los $40\text{ s}$ de secado de conductos, más $5.973,833\text{ s}$ de `CIG-02M`). La tabla principal queda en $6.631,741\text{ s} + R$. Antes de ese secado la tabla era $6.591,741\text{ s} + R$; el texto citaba un resto de $6.041,219\text{ s}$ y una suma de $12.015,052\text{ s}$, calculados con una exclusión de `CIG-02M` que ya no es la del script.
