# Método de verificación virtual del cigüeñal

Este método desarrolla CIG-02E y la distancia a exterior de los conductos,
con el criterio vigente de informar salidas, distancia e incertidumbre sin
imponer espesor resistente. No adopta un amarre, trayectoria o cambio de
diseño. El desbarbado conserva su limitación actual, sin desarrollo adicional.
La [ruta](rutas-fabricacion.md#cigüeñal) y el
[diseño de estudio](diseno-fabricacion-estudio.md) conservan sus antecedentes.

## CIG-02E: cálculo condicional y evidencia pendiente

Reproducir desde la raíz:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_verificaciones_cig02e.py
.\scripts\uv.ps1 run --locked python -m pytest tests/test_verificaciones_cig02e.py tests/test_distancia_geometrica.py
```

El cálculo consulta el almacén mediante `almacen_datos` y devuelve las huellas
de los documentos consumidos; imprime el resultado sin modificar datos ni
tiempos de ruta. Las huellas identifican antecedentes, no validan sus valores.
Las posiciones y el diámetro de apoyo proceden de la propuesta documental;
su contraste geométrico nominal en H4 se describe más abajo.

Hay dos antecedentes de cargas que no deben confundirse:

| Antecedente | Alcance y uso en esta comprobación |
| --- | --- |
| `casos-comprobacion-amarres.json#/definicion_operativa/CIG-EXT` | Fuerzas hipotéticas Ft=2.000, Fr=1.000 y Fa=±500 N, mayoradas ×2; normal total supuesta 15 kN. Se conservan como escenario heredado, sin acreditarlas como fuerzas reales ni cotas superiores |
| `comprobacion-montaje-excentrico.json#/cierre_areas_B_D_E_F/area_B_amarre_transmision_y_apoyos/transmision_par_con_fuerzas_C6` | 16,133 N·m del caso excéntrico C6. No acredita las fuerzas de la herramienta R0,8 en CIG-02E y no se traslada a esta criba |

Con Ft mayorada de 4.000 N, los radios preparados documentados R77 y R17
dan 308 y 68 N·m de **solo corte hipotético**. Para las pinzas propuestas en
Ø64,6, una normal conjunta supuesta de 15 kN ofrece 48,45/96,90/145,35 N·m
con μ=0,10/0,20/0,30, si se consume toda la fricción en par. No se asignan
15 kN a cada pinza. Estos valores son aritmética del escenario: ni fricción
medida ni capacidad del amarre real. No hay reserva global para el escenario
de brida con ninguno de esos coeficientes; eso exige revisar cargas y amarre,
sin demostrar inviabilidad ni autorizar aumentar apriete.

Para incluir simultáneamente fuerza axial y par se usa
`Q = sqrt((1000·T/r)^2 + Fa^2)` y se compara con `μ·ΣN`, con T en N·m y r
en mm. Se exige desigualdad estricta para informar reserva ideal. Es una
condición global necesaria del modelo de Coulomb; no basta para demostrar
estabilidad de contactos locales. Un tope solo descarga fuerza axial en el
sentido en que permanezca en contacto; hasta definirlo se calcula sin ayuda
del tope. Fr, peso y flexión requieren equilibrio y contacto separados.

Las bandas propuestas X=[−625;−610] y [−135;−120] dan centros nominales
−617,5 y −127,5 mm. El script equilibra las fuerzas transversales en esos
centros y muestra reacciones firmadas. El corte fuera de su luz exige
reacciones opuestas: no interpretar ambas como compresión de lunetas
unilaterales. Faltan geometría real de pinzas, reparto de normal, área y
presión de contacto, rigidez y ovalización cargada y descargada. No se aplica
automáticamente el límite de 80 MPa de otros contactos.

En el STEP `H4-tras-M3.step` importado en Fusion, SHA-256
`b17782e0e0e65d44019a2bb3aea6b33b17246fc28510e2d43b7f79e1202e45a5`,
las cinco caras cilíndricas R32,3 tienen intervalos X=[−636,5;−567,5],
[−484,5;−453,5], [−370,5;−339,5], [−256,5;−225,5] y [−142,5;−80,5] mm.
Las bandas propuestas [−625;−610] y [−135;−120] están dentro de la primera
y la última, respectivamente. La primera no presenta bucles interiores en
esta cara; la segunda tiene un bucle de boca entre X=−115,4635 y −109,1401,
fuera de la banda, con separación axial nominal mínima de 4,5365 mm.
[fusion_medir_bandas_cig02e.py](../scripts/fusion_medir_bandas_cig02e.py)
reproduce la lectura e informa todos los bucles y sus extremos. Es una
comprobación topológica nominal de H4: no comprueba el amarre real, las
interferencias del útil, la carga, el par ni la transferencia. La huella y la
firma parcial del cuerpo no establecen identidad BRep completa por sí solas.

La cadena nominal documental B0=−658,7, B′=70 y B=−656,7 mm da
B0–B′=728,7 mm, B–B′=726,7 mm y retirada de brida de 2 mm. El residuo
aritmético nulo comprueba signos; no demuestra transferencia. Medir las tres
relaciones de forma independiente, bajo apriete y tras descargar, conservando
eje A y fase C antes de retirar B0 o las cajeras. La medida de B′ debe ser
independiente del tope. La incertidumbre del residuo requiere sensibilidades
con signo y covarianzas de las medidas compartidas; no sumar tres U ni
aplicar RSS suponiendo independencia. El presupuesto A/C no proporciona el
límite axial. Sin límite de dueño e incertidumbre demostrada, no aceptar ni
rechazar la cadena axial.

### Entrega geométrica necesaria de Terra

| Bloque | Resultado concreto para continuar |
| --- | --- |
| Identidad | Archivo y SHA-256, revisión, unidades, transformación y cuerpos; identidad geométrica de caras, sin trasladar índices Fxxx entre importaciones |
| Trayectoria | Separar cono, labio, cuello, brida y retirada de cajeras. Por tramo: estado previo y posterior, pose del conjunto comercial, filo activo, entrada, corte, enlace y salida |
| Retirada y protección | Generación por el filo activo con giro de pieza, no por disco o toro completo; residuo respecto al objetivo y conservación de Ø64,6 y reservas. Identificar esquina viva pendiente sin añadir radio o ranura |
| Interferencias | Mango y superficies no cortantes contra material previo y útil; pieza/útil en maniobra. Registrar mínimos, poses y errores del kernel. El solape plaquita–material no distingue corte de colisión |
| Continuidad | Barrido continuo o cota justificada del error entre poses. El refinamiento de muestras por sí solo no acredita los intervalos no comprobados |
| Amarre y transferencia | Superficies y longitudes conservadas de las dos pinzas, envolvente constructiva y acceso del tope B′, estados de carga antes y después de soltar cada extremo; arrastre efectivo antes de perder las cajeras |
| Cargas | Puntos y radios efectivos de filo por tramo y estado. Con ellos se revisan los escenarios de equilibrio; las fuerzas y fricción necesitan evidencia propia |

La [ruta](rutas-fabricacion.md) conserva 121,447 s de proceso y 425,447 s de
residencia como equivalente de 180 mm. Ningún tiempo local se añade mientras
no se separe el recorrido que ya comprende extremos, cajeras y transición.

### Propuesta parcial P1: contacto de nariz y transferencia sin perder arrastre

El contraste de 13-11-2026 usa importaciones temporales nuevas de H4,
objetivo y conjunto comercial, sin modificar los documentos abiertos ni los
archivos CAD. [fusion_inspeccionar_transicion_cig02e.py](../scripts/fusion_inspeccionar_transicion_cig02e.py)
registra huellas, transformaciones, cajas y arcos en
`data/fabricacion/resultados/transicion-cig02e.json#/cad`. Son las revisiones
H4 `b17782e0…`, objetivo `ce749954…` y conjunto `38e6a961…`; las huellas
completas están en el registro. La criba antigua `/acceso_local_CIG02E` cita
H4 `380e82cd…`: sus ceros de interferencia no se trasladan como resultados
repetidos sobre el H4 actual. La importación nueva conserva 262/176 caras y
3.662,919064/3.552,029499 cm³ en H4/objetivo.

Se confirman el cono objetivo X=[−78;−76], R32→30, la cara X=−76 y el
cuello R16; H4 entrega cono X=[−78,5;−75], R34,5→31, cara X=−75 y cuello
R17 desde −75 hasta 72. El frente preparado llega a X=73, frente a B′=70
final: no confundir esa retirada de 3 mm con los 2 mm de B0→B. La cara
X=−640 está presente en ambos, con contornos distintos; su presencia no
acredita un tope alternativo. Las bandas Ø64,6 se repiten en esta importación,
incluida la boca exterior a la banda próxima. Se conserva la reserva local y
su limitación de saneado descrita en el diseño.

La nariz candidata de menor Z de la plaquita montada tiene centro nativo
(−14,579394;0,125;−16,573090) mm y ρ=0,79375 mm. Tras situar su Y en cero,
su arco superior recorre −58°→−183° en el plano XZ, 125° continuos. Contiene
los contactos de cara −180°, cono −135° y cuello −90°. Los márgenes hasta el
extremo de arco son 3°, 48° y 32°; **no son ángulos de incidencia** ni prueban
que el flanco, rompevirutas y filo comercial trabajen correctamente.
Para un redondeo convexo tangente a las dos aristas del rombo, el ángulo
interior es 180° menos el barrido del arco: 125° de arco corresponden a un
vértice de 55°, no a uno obtuso. La longitud 1,731694 mm y los puntos
inicio/medio/fin contrastan ese barrido. Se comprueba este criterio además
de seleccionar la nariz por su posición; permanece candidata hasta acreditar
la función cortante y el montaje efectivo.

[calcular_transicion_cig02e.py](../scripts/calcular_transicion_cig02e.py)
contrasta las huellas y define, sin discos ni toros sustraídos, el contacto
continuo ideal en sección meridional, con X y R en mm.
El inicio/final del cono, sus radios, cara, cuello y B′ se extraen del registro
del objetivo y se comprueba su unión nominal; no basta con contrastar la huella
del STEP y usar cotas independientes del resultado medido.
Los contactos son:

- Cono: `C=(x+ρ/√2, −x−46+ρ/√2)`, con x de −78 a −76.
- Enlace convexo cono–cara: `C=(−76,30)+ρ(cos α,sin α)`, α de 45° a 0°.
  El contacto recorre −135°→−180° dentro del arco identificado.
- Cara: centro X=−75,20625; detener su radio en 17,79375 mientras se conserve
  R17. Solo después de terminar el cuello a R16 se estudiaría llegar a
  16,79375. Esta segunda condición deja el rincón redondeado ideal, sin
  terminar la arista viva exigida.

La alternativa P1 separa cono y cara, deja el rincón pendiente y conserva el
cuello durante el primer refrentado. Propone capas de cara −75,25/−75,50/
−75,75/−76, corredor de centro R36, entrada axial desde X+1 en ese corredor,
retirada hacia +X de 1 mm antes del retorno a R36, y enlace entre capas allí.
Esos parámetros se conservan en el cálculo como **candidatos sin comprobar**.
En R36 la caja del conjunto da radio ≥35,20625 mm, pero esa cota por sí sola
no comprueba el resto del retorno ni los estados de material y sus contactos.
Los desplazamientos de desbaste del cono +1,4/+0,7/0 siguen siendo candidatos,
no estados cuya generación se haya demostrado. La llegada inicial al corredor,
el cilindrado completo, la brida y la retirada de cajeras requieren sus propios
tramos. No se emite NC ni se adopta P1 como trayectoria de fabricación.

Para las traslaciones con centro X≥−77,438734 de ese dominio y cualquier
giro alrededor de X, la caja del conjunto tiene X mínimo ≥−78,232484.
Por separación de intervalos, queda a ≥2,267516 mm del extremo X=−80,5 del
apoyo Ø64,6 y a ≥41,767516 mm del anillo conceptual que termina en −120.
El material preparado contiguo incluye además el collar R34,5 hasta
X=−78,5: su separación axial de cajas es solo ≥0,267516 mm. Los extremos
del collar y del apoyo se leen del registro CAD, no se confunden entre sí.
El tramo de cono preparado −78,5→−78 y el resto de material local no quedan
validados por estas separaciones.
En particular falta definir la retirada del collar y su enlace con el apoyo
premecanizado entre −80,5 y −78: iniciar el perfil ideal en −78 no mecaniza
ese tramo. Conservar Ø64,6 no significa que todo el material contiguo esté
acabado.
En la pose inicial del acabado, el punto de nariz a −180° tiene
(X,R)=(−78,232484;32,561266). La sección analítica del cono H4 da allí
R=34,232484: hay 1,671218 mm radiales de penetración en el sobremetal.
No es una pose de llegada libre sobre H4. Ese punto está en el arco candidato;
su penetración no distingue corte posible de colisión de partes no cortantes.
La separación axial al collar sigue siendo una cota entre intervalos, pero no
acredita retirada previa del cono ni aceptación con tolerancias, deflexión o U
sin determinar. No se asigna una tolerancia genérica de plaquita para aceptarla.
Es una comprobación continua axial, independiente del paso de muestreo.
Solo cubre el conjunto importado y anillos contenidos en las bandas: no
carcasas, tornillos, acceso de montaje, otras reservas, giro de orientación,
ni herramienta contra material local previo. No resuelve la intersección
indeterminada de la antigua criba de retirada. Falta verificar mango y partes
no cortantes en entrada/corte/enlace/salida contra estados realmente generados;
el giro ideal no representa el avance helicoidal por revolución.

Para el rincón, el modelo ideal tangente deja en `u=X+76, v=R−16` la región
de `[0;ρ]²` exterior al círculo de centro `(ρ,ρ)`. Su área es
`ρ²(1−π/4)` y su primer momento en v es `ρ³(5/6−π/4)`; al girar resulta
`2π[16·área+momento]=13,743165 mm³`. La desviación es 0,232484 mm **en cada
coordenada**, o 0,328782 mm de distancia sobre la bisectriz. Se precisa así
el antiguo texto de 0,232 mm. Es un diagnóstico del modelo de nariz circular
tangente, no viruta real ni prueba universal contra otras herramientas o
poses. P1 no termina el rincón vivo con esta envolvente. Una operación o
herramienta diferente precisa definición y comprobación propias; reducir el
radio solo reduciría este residuo ideal, sin convertirlo en cero. No se
autoriza radio, ranura ni otra modificación del objetivo.

La transferencia propuesta queda organizada por estados, sin retirar un
contacto antes de disponer de su sustituto:

| Estado propuesto | Referencias, apoyo y transmisión que deben conservarse |
| --- | --- |
| T0 · H4 con extremos capturados | Medir A, B0 y C; las cajeras y el arrastre inicial siguen íntegros |
| T1 · capturar ambas bandas | Pinzas partidas de 15 mm estrictamente en X=[−625;−610] y [−135;−120], fuera de los bucles de boca; medir A/B0/C bajo apriete. Definir accionamiento de ambas o reparto real de par: una pinza pasiva no aporta par motor por ser apoyo |
| T2 · liberar nariz | Las dos bandas deben soportar las reacciones y el arrastre sustituto debe estar efectivo antes de perder cajeras de nariz. Medir tras liberar; se propone acabar B′ y estudiar cono/cara preservando primero R17, sin dar por comprobado el acceso a B′. Todavía no hay tope derecho B′ activo; no terminar el rincón por suposición |
| T3 · transferencia axial | Registrar B0–B′ con medición independiente del tope, colocar contacto en B′ sin mover A/C y repetir bajo carga. B0 sigue disponible hasta comprobar la transferencia |
| T4 · liberar brida y retirarla | Las bandas y el arrastre sustituto siguen efectivos antes de perder sus cajeras. Comprobar A/B′/C y después B–B′; medir al descargar y registrar cambio elástico |

Las pinzas son una arquitectura de estudio pendiente de diseño constructivo,
no un útil seleccionado. El anillo de radios 32,3–40 solo delimita la criba.
Faltan apertura/cierre alrededor de la pieza, acceso y presión de B′,
envolvente de husillos/carcasas, reparto y sincronización de arrastre y
contactos capaces de reacciones transversales de ambos signos. El tope en la
derecha B′ solo puede reaccionar hacia −X: una Fa hacia −X puede separarlo.
Hasta definir precarga y contacto se mantiene la criba sin ayuda axial del
tope, con ambos signos de Fa. No se retira el arrastre anterior hasta comprobar
el sustituto bajo la carga de diseño aún pendiente; esta condición no equivale
a una prueba física realizada.
En T2 tampoco se presume que B0 tenga retención axial bilateral. Faltan el
acceso y colisiones de la herramienta al refrentar X=73→70 y las caras de la
transición X=72→73: el filtro local del script no las cubre completamente.
El cálculo de la cadena axial y los escenarios de fuerza no suplen esa falta.

El cálculo local conserva **solo como hipótesis** Ft=4.000 N y |Fa|=1.000 N
ya mayoradas, ΣN=15 kN total. Los radios preparados 34,5/31/17 mm dan
138/124/68 N·m de corte, sin inercia. En cono, la utilización de Coulomb
conjunta es 0,975 para μ=0,30 y supera 1 para μ=0,10/0,20. Esto no valida
15 kN efectivos en giro ni permite elegir μ=0,30; la brida sigue sin reserva
en el escenario heredado de 308 N·m. Las cargas son inciertas y no se aumenta
apriete para satisfacerlas por aritmética. Faltan equilibrio local, peso,
Fr, presión, rigidez y ovalización; no se cuenta dos veces la normal ni la
capacidad axial y torsional. El límite axial y U siguen sin determinar;
728,7−726,7−2=0 continúa siendo solo la cadena nominal.
Las reacciones tangenciales firmadas son [400;−4.400] N en cono y
[428,571;−4.428,571] N en cara/cuello. La utilización global de Coulomb no
resuelve ese contacto local ni es margen de la pinza próxima. En cuello la
misma aritmética da 0,777 con μ=0,20; tampoco convierte ese coeficiente en
dato de diseño ni acredita estabilidad.
Ambas utilizaciones presuponen que las dos bandas son motrices y pueden
repartirse idealmente las tracciones. Si una es pasiva, su normal no aporta
capacidad de par motor: con un reparto meramente hipotético 50/50, μ=0,30 y
7,5 kN en la motriz, la capacidad de **solo par** sería 72,675 N·m, inferior
a 138/124 N·m. Pasar esa condición necesaria no resuelve la carga axial ni los
contactos. No se fija reparto real o límite de descarga N/2 sin la geometría
de mordazas y su equilibrio.

Se añaden los escenarios de borde de B′ preparado (X=73, R18) y final
(X=70, R16), con 72 y 64 N·m bajo la misma Ft hipotética. En X=73 las
reacciones tangenciales son [1.636,735;−5.636,735] N; el segundo apoyo está
a 200,5 mm del corte. Son escenarios puntuales extremos, no una trayectoria
ni fuerzas reales de ese refrentado. El registro conserva también las
reacciones de Fr y la criba de solo par con una banda motriz hipotética.

La búsqueda autorizada con GPT 6 Luna medium y el contraste directo de las
fuentes oficiales aportan tres referencias, consultadas el 13-11-2026:

- [Sandvik, External turning, Profile turning](https://www.sandvik.coromant.com/en-us/knowledge/general-turning/external-turning):
  exige estudiar acceso y ángulo libre; no acredita este filo ni el rincón.
- [HAINBUCH HYDROK, §2.10.5, p. 23](https://www.hainbuch.com/fileadmin/Mediendatenbank/English/Service/Downloads/Installation-manuals/Stationary-clamping-devices/HAINBUCH-HYDROK-force-operated-Installation-manual.pdf):
  comprobar fuerzas y momentos externos frente al dispositivo. Es un equipo
  estacionario; no transfiere sus capacidades a estas pinzas giratorias.
- [HAINBUCH B-Top, §5.2.3, pp. 32–33](https://www.hainbuch.com/fileadmin/Mediendatenbank/English/Service/Downloads/Installation-manuals/Chucks/Jaw-Chucks/B-Top_with_quick_change-over_adapter_centroteX_M.pdf):
  distingue fuerza inicial y efectiva en giro; no aporta masas, fuerza o
  capacidad para nuestro amarre. Sus factores y ejemplos no se adoptan.

Los originales HAINBUCH se incorporan con el gestor a C7, fuera del repositorio,
SHA-256 `31ab1f4d…` (HYDROK) y `475c7880…` (B-Top), registrados en
`data/fuentes/catalogo.json`. Quedan pendientes de sincronización; no se ha
consultado NotebookLM para este resultado.

**Resultado parcial:** se concreta contacto nominal y separación axial
continua local, con una secuencia de transferencia y sus condiciones de
parada. No se acredita el barrido efectivo, el rincón vivo, el útil cargado,
el arrastre ni la aceptación axial. Completar herramienta alternativa y útil
real excede esta comprobación local proporcionada. Se conservan los estados
CAD, las reservas y los tiempos equivalentes: no hay suplemento ni sustitución
del recorrido de 180 mm, ni nuevo tiempo local contabilizado.
Los tiempos se mantienen porque P1 no se adopta. Una adopción posterior exigiría
descomponer y recalcular corte, enlaces, controles y operación del rincón,
retirando del equivalente lo que ya estuviera incluido.

Las revisiones independientes de Grok 4.7 high (proveedor grok) y Gemini 4
Hydrogen high (proveedor antigravity) son documentales, sin ejecutar Fusion.
Se incorporan collar, reacciones, hipótesis de bandas motrices, casos B′,
lectura del objetivo y límites de entradas/tiempos. Se rebate la interpretación
de Grok de que el arco de 125° sería el vértice obtuso: confunde barrido e
interior; Gemini confirma la relación 125°/55°. Se conserva la objeción de
acceso pendiente sobre H4 señalada por Gemini, sin identificar automáticamente
penetración de un arco candidato con colisión no cortante. No se adoptan sus
cuotas genéricas de tolerancia o descarga N/2 sin datos del útil. Los hallazgos
y su resolución están en `/revision_grok` y `/revision_gemini` del registro.

Reproducir la lectura geométrica mediante MCP Fusion con el script anterior;
después de incorporar su salida en `/cad` mediante `almacen_datos.save`, ejecutar:

```powershell
.\scripts\uv.ps1 run --locked python scripts/calcular_transicion_cig02e.py
.\scripts\uv.ps1 run --locked python -m pytest tests/test_transicion_cig02e.py tests/test_verificaciones_cig02e.py
```

`calcular_transicion_cig02e.py --guardar` incorpora el cálculo y las huellas
del código conservado al mismo registro; no repite Fusion ni escribe los STEP.
La evidencia de lectura procede de la ejecución MCP anterior a su formato con
Ruff. Al reanudar no está disponible Fusion MCP: no se han repetido las medidas
ni se ha ejecutado un nuevo barrido contra el collar o las entradas.

## Distancia de los conductos a exterior

Definir primero los conjuntos medidos. Para la pared completa de un conducto
abierto y la superficie exterior, el contacto en la boca prevista da distancia
global cero. Quitar únicamente la arista común no garantiza una distancia
positiva: puntos interiores arbitrariamente próximos conservan ínfimo cero.
Un cero global en una boca no prueba una salida adicional; tampoco se oculta
seleccionando caras favorables. Las antiguas `distancias_caras` no sustituyen
esta definición.

Terra debe agrupar por eje y adyacencia las caras segmentadas de cada taladro,
identificar bocas previstas, nudos, fondos y puntas, y distinguir pared de
conducto, exterior y superficies artificiales de corte. Cada mínimo debe
conservar ambos puntos XYZ, entidades, unidades, dominio y exclusiones, método,
estado del kernel y evidencia de que el segmento atraviesa material si se
interpreta como ligamento. La distancia entre dos superficies sin esa última
comprobación puede atravesar otro conducto y no representa material macizo.

Como dominio interior complementario se propone la pared expuesta desde el
plano normal a cada eje que pasa por su nudo hasta su fondo, incluida la punta.
Usar la pared real de la unión de ambos taladros: no incluir paredes ficticias
que desaparecen en su intersección ni las tapas artificiales del recorte.
Esta región está ligada a la intersección y los fondos, no a un retiro
arbitrario de la boca. Informar su mínimo como **local nudo–fondo**, junto al
global, sin atribuirle el mínimo de toda la red. No cubre el trayecto
boca–nudo. Cualquier otro dominio necesita una frontera geométrica explícita
y conservar su alcance; no cambia el criterio aceptado por el usuario.

Separar nominal, envolvente tolerada y sensibilidad de punta a 120° en los
resultados. La envolvente no es una incertidumbre estadística ni una
certificación del taladro real. Comprobar identidad y condiciones de cada
antecedente antes de reutilizarlo. Ni ausencia de caras ajenas en un ensayo
anterior ni comunicación positiva dan el mínimo de distancia actual.

### Criba nominal de caras posteriores al cruce

Se importó en un documento nuevo de Fusion `ciguenal-estudio.step`, SHA-256
`ce74995434d7b111fb24bddace6e8ac4be44984560e83a24ed0d108d7399ba44`.
El sólido importado contiene 176 caras y 3.552,029499 cm³. En esa importación,
las 24 primeras caras representan los ocho taladros y sus puntas: las
adyacencias de las caras cilíndricas exteriores identifican ocho bocas en las
caras 95, 103, 111, 125, 139, 147, 155 y 163. Los índices son locales a
esta importación y no deben trasladarse a otra revisión.

Se consultaron las caras cilíndricas posteriores a cada cruce y los conos de
punta completos frente a cada una de las 152 caras restantes, 608 pares por
red. Fusion devolvió los siguientes candidatos nominales:

| Red | Caras de conducto de esta importación | Candidato local, mm |
| --- | --- | ---: |
| 1 | 19, 20, 22, 23 | 13,839 |
| 2 | 13, 14, 16, 17 | 13,815 |
| 3 | 7, 8, 10, 11 | 9,820 |
| 4 | 1, 2, 4, 5 | 13,815 |

[fusion_medir_fondos_conductos.py](../scripts/fusion_medir_fondos_conductos.py)
reproduce la consulta mediante MCP Fusion sobre el STEP importado, comprueba
la huella del archivo, la firma del cuerpo y las adyacencias de boca, y emite
los dos puntos y las caras de cada candidato. La consulta posterior
`isPointOnFace` sin tolerancia explícita rechaza algunos puntos devueltos por
`measureMinimumDistance`, incluidos puntos de borde. Con la tolerancia de
punto comunicada por Fusion, 0,00001 mm, los acepta y su evaluador sitúa los
parámetros dentro de las caras. Esto contrasta la pertenencia con esa tolerancia,
pero no demuestra el mínimo global ni la cota de error. En cada segmento entre esos puntos,
999 muestras interiores resultaron dentro del sólido. El muestreo no demuestra
continuidad entre muestras. La huella del archivo y la firma del cuerpo tampoco
prueban por sí solas identidad BRep completa con el documento activo.

Este dominio está definido por caras topológicas posteriores al cruce, no por
el plano de nudo propuesto arriba; incluye las puntas completas y no cubre el
trayecto entre cada boca y el cruce. Por ello no es el mínimo de la red completa
ni constituye un espesor resistente. La medida es nominal, sin envolvente de
fabricación ni incertidumbre numérica determinada. Las ocho adyacencias
identifican bocas en este CAD, no verifican las salidas de una pieza real ni
de todas las geometrías toleradas.

### Candidatos en el trayecto boca–cruce

Una revisión independiente señaló proximidad entre la pared de entrada de
muñequilla y el acuerdo exterior del apoyo. La consulta de los pares de caras
18–96, 12–112, 6–140 y 0–156 en Fusion devuelve, respectivamente, 2,142;
2,142; 5,943 y 2,142 mm para las redes 1 a 4. El script
[fusion_medir_proximidad_cruces.py](../scripts/fusion_medir_proximidad_cruces.py)
repite esos pares y guarda en su salida coordenadas y comprobaciones. Sus
999 muestras interiores por segmento quedan dentro del sólido. La consulta
sin tolerancia explícita rechaza uno o ambos puntos; al indicar la tolerancia
de punto de Fusion, 0,00001 mm, los acepta, y los parámetros obtenidos están
dentro de ambas caras. Los valores son candidatos, no mínimos globales validados; tampoco cubren
todas las parejas ni incluyen incertidumbre. Identifican una zona que la
criba de fondos anterior no estudia.

La lectura antigua de 10 mm en las redes 1, 2 y 4 y 2 mm en la red 3 para
el nudo frente a ciertas caras planas debe tratarse con cautela: Fusion
devuelve esos puntos en el plano subyacente, pero `isPointOnFace` con la
tolerancia de punto y la prueba paramétrica los rechazan en las caras finitas.
Esa lectura no establece la distancia a la cara recortada
ni la red más próxima al exterior. Los registros históricos se conservan;
no se extrapola esta observación a otras mediciones sin comprobarlas.

### Contraste nominal de los cuatro pares

La repetición en una importación temporal nueva del mismo STEP, en Fusion
2706.1.17, conserva 2,142012052 mm en las redes 1, 2 y 4 y 5,942964512 mm
en la red 3. La medida entre copias temporales de las caras y la distancia
euclídea entre los XYZ coinciden con la medida original en los dígitos
devueltos. Todos los extremos pasan pertenencia con 0,00001 mm y la prueba
paramétrica. Esta concordancia del mismo kernel es un contraste, no una
validación independiente ni una cota de error.

[fusion_contrastar_pares_ligamento.py](../scripts/fusion_contrastar_pares_ligamento.py)
se ejecuta mediante MCP sobre una importación nueva del STEP indicado arriba.
La evidencia íntegra está en el almacén como
`data/fabricacion/resultados/contraste-pares-ligamento.json`: conserva XYZ,
ejes, radios, bocas adyacentes, versión y resultados crudos. No crea ni
modifica geometría. Antes de ejecutarlo se importa el STEP con
`ImportManager.importToNewDocument`; se cierra únicamente ese documento
temporal sin guardar al finalizar. Las caras exteriores son toros de radios
mayor 33,5 y menor 1,5 mm, con eje X.

La recta de cada segmento se intersectó con las 176 superficies subyacentes,
filtrando por pertenencia a la cara finita y parámetro entre sus extremos.
No aparecieron cruces a más de 0,00001 mm de los extremos. Los cruces
devueltos junto a algunos extremos distan menos de 4·10⁻¹⁴ mm de ellos;
se conservan sin borrarlos. Los cuatro puntos medios están dentro del sólido
(`PointInsidePointContainment=0`). Esto mejora el muestreo anterior para esos
segmentos, pero depende del mismo kernel y no acredita una cota de completitud
de intersecciones ni continuidad certificada.

El juicio crítico independiente de Grok 4.7 high confirma que son separaciones
locales alcanzables, no mínimos de la red, y exige conservar puntos y
contrastar el segmento. Gemini 4 Hydrogen high coincide en la cobertura
incompleta y advierte que `getParameterAtPoint` puede proyectar sobre la
superficie: `isParameterOnFace` comprueba ese parámetro, no la pertenencia 3D
del punto original. Se incorporan el contraste de segmentos y el residuo de
reconstrucción XYZ desde UV; la pertenencia sigue comprobándose con
`isPointOnFace`. Los ocho residuos de reconstrucción son menores de
4·10⁻¹⁴ mm: se conservan como diagnóstico, no como precisión acreditada.
Ambas revisiones son documentales, sin ejecución independiente
de Fusion. Sus dictámenes se conservan resumidos en el registro de evidencia.

La [documentación de getParameterAtPoint](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/SurfaceEvaluator_getParameterAtPoint.htm)
explica la proyección al punto más próximo; la de
[isPointOnFace](https://help.autodesk.com/cloudhelp/ENU/Fusion-360-API/files/BRepFace_isPointOnFace.htm)
describe la comprobación con recortes y tolerancia. No se adopta la propuesta
de Gemini de tratar una discrepancia con un cálculo analítico como cota del
error del kernel: esa discrepancia sería un diagnóstico hasta demostrar las
cotas de ambos métodos. Tampoco se califica el margen nominal como estrecho
sin un criterio de aceptación y una envolvente completa.

El resultado proporcionado de esta fase es por tanto parcial: el global de
pared completa frente a exterior tiene distancia cero por las bocas previstas;
los cuatro pares tienen la evidencia nominal anterior. Un mínimo positivo
general requiere definir una exclusión con frontera geométrica y comprobar
todo su dominio, incluido el otro taladro y el resto del exterior. Excluir
solo la arista de boca conserva ínfimo cero. El dominio nudo–fondo sigue siendo
una propuesta distinta, no el dominio de estos cuatro pares. No hay cotas
acreditadas de importación, optimización ni geometría tolerada, ni presupuesto
metrológico: **U permanece sin determinar**. Completar esos elementos excede
una repetición local proporcionada; no se declara cerrada la comprobación,
no se impone espesor resistente y no se inicia CIG-02E por este resultado.

### Cotas numéricas e incertidumbre

Sin medición validada y sin presupuesto no se informa U. Registrar tolerancias
del kernel/importación, método de mínimo, discretización y cobertura completa,
comparación con geometría analítica cuando proceda y refinamientos. La
diferencia entre dos refinamientos es diagnóstico de convergencia, no una
cota demostrada ni una U. Los decimales devueltos no acreditan precisión.

Si se justifican cotas de Hausdorff `eD` y `eE` entre los conjuntos completos
medidos y sus referencias, la desigualdad triangular permite acotar su
distancia en `[max(0,d−eD−eE); d+eD+eE]`. Esto sigue de desplazar cada extremo
del segmento como máximo su cota y repetir el razonamiento en ambos sentidos.
[acotar_distancia_geometrica.py](../scripts/acotar_distancia_geometrica.py)
reproduce esa propagación y deja el intervalo sin valor si falta una cota.
Es un intervalo determinista condicionado, **no incertidumbre expandida**.
No introducir valores de prueba como si fueran cotas del STEP. Uso con valores
justificados: `scripts/uv.ps1 run --locked python scripts/acotar_distancia_geometrica.py --distancia-mm d --cota-dominio-mm eD --cota-exterior-mm eE`,
sustituyendo los tres símbolos por números respaldados por evidencia.

El informe de geometría debe separar: mínimo global y contactos previstos;
mínimos locales y dominios; salidas adicionales; cotas numéricas justificadas;
U y presupuesto si existen, o estado pendiente. Para pieza física se requiere
además un método metrológico y su presupuesto propio. No convertir una
distancia positiva local o una cota numérica en espesor resistente, capacidad
de proceso o aceptación del desbarbado.
