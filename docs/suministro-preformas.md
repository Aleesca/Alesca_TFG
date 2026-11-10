# Suministro nominal y recepción de las preformas

SUM-PF-01, revisión 1 de estudio. Se especifica qué se pediría y cómo se
comprobaría; **no hay suministro cualificado**, certificados de lote ni
ensayos del proyecto. Los requisitos numéricos nuevos son hipótesis del
caso. Esos requisitos constituyen la especificación del estudio; contrastarlos
con un pedido real pertenece a la implantación industrial posterior.

Los [datos de suministro](../data/fabricacion/suministro-preformas.json)
contienen la especificación completa y las zonas/muestras de ensayo. La
[derivación de recepción](../results/definicion-piezas/suministro-preformas.json)
relaciona sus nueve zonas con los presupuestos de reserva.

## Definición lateral adoptada para la culata

Para dimensionar CUL-01.3 se adopta fundición por gravedad en coquilla con
machos, con los conductos y rebajes R6 conformados de fundición. En los laterales,
los 2 mm de reserva nominal se aplican a los planos de junta F004/F251; los
rebajes y paredes conservadas siguen la banda de perfil de estudio ±0,50 mm.
Se mantienen la variación lateral de ±0,40 mm y las reservas de las demás zonas
indicadas abajo. Son requisitos propuestos del suministro, no mediciones.

Esta definición documental es la entrada adoptada para la ruta y cierra la
elección de preforma lateral en el TFG. La
[preforma lateral STEP](../data/cad/estudio/preforma-culata-laterales.step) se ha
generado en Fusion a partir de PF-CUL-02 y CUL-E-02: conserva las otras reservas,
contiene la pieza final y supera la comparación tras reimportar STEP. La
[comprobación](../data/fabricacion/comprobacion-desahogo-lateral-culata.json)
separa esa contención de la accesibilidad del mecanizado.
La justificación del proceso general de fundición está en la
[ruta de culata](rutas-fabricacion.md#culata). El diseño de coquilla y machos,
la contratación y los ensayos de lotes corresponden a la implantación industrial
posterior; no se exige realizarlos para completar el estudio de implantación.

## Reserva local de la transición del quinto apoyo

Como desarrollo autorizado del estudio se genera un
[derivado separado](../data/cad/estudio/estados-ciguenal-propuesta-A/preforma-reserva-local-cono.step)
con reserva local para terminar por torneado el cono X=[−78;−76], R32→R30.
Los originales PF-CIG-02 y el objetivo final permanecen intactos. El
[JSON geométrico](../data/fabricacion/geometria-montaje-excentrico-fusion.json),
`transicion_quinto_apoyo/reserva_local_autorizada`, contiene la comprobación.
La unión prolonga R34,5 hasta X=−78,5 y coloca un cono de 45° hasta
X=−75, R31. Ese milímetro axial de labio cubre la normal en el extremo
del cono final; también se retira al tornear la cara contigua.

Los 2 mm radiales equivalen a 1,414 mm normales en el cono. Se presupuestan
conservadoramente 0,60 radial de suministro, 0,40 de descentrado y 0,60
axial, tomados de las cuotas vigentes: quedan 0,283 mm normales mínimos
a recepción. Con U≤0,05, exigir medida normal ≥0,333 mm, incluidos extremos.
Ese margen permite saneado; no es reserva de rectificado ni capacidad
demostrada del forjador. Comprobar además continuidad, piel y defectos tras
retirar material. Los cinco estados preparados de propuesta A incorporan
esta reserva en [reserva-local](../data/cad/estudio/estados-ciguenal-propuesta-A/reserva-local/).
Cada uno conserva el objetivo y supera las 21 normales antes y después de
reimportar STEP. Esto no cualifica suministro o acabado.

## Material, obtención y estado

| Preforma | Requisito del caso | Condición que aún debe demostrar el suministro |
| --- | --- | --- |
| PF-CUL-02 | AlSi7MgCu0.5 T5, fundición por gravedad. Se concreta como hipótesis coquilla metálica con machos. | Composición certificable y correspondencia EN; ciclo T5 y propiedades sobre zonas representativas de la pieza. No se adopta T6 ni se trasladan sus propiedades. |
| PF-CIG-02 | 42CrMo4 / 1.7225, forja en matriz cerrada, recortada y limpia, recibida +QT del proveedor. La inducción localizada sigue en planta. | Sección efectiva, reducción/fibra, tratamiento y propiedades de núcleo del forjado. La norma de forja libre no se aplica automáticamente a esta modalidad. |

La [definición de materiales](definicion-tecnica-piezas.md#correspondencia-de-la-aleación-de-culata-y-condición-t5)
conserva las equivalencias candidatas y la alternativa T6 sin aprobar. La
fuente nueva de aluminio solo lista lingote para refundición: no garantiza
una culata T5. Ovako publica propiedades dependientes de sección para
barra +QT; tampoco garantiza este forjado. Véanse las copias y límites en
el [registro de fuentes](../data/fabricacion/fuentes/cierre-diseno/fuentes.json).

Se eligen los siguientes **objetivos de compra del estudio**, sujetos a
viabilidad. No son propiedades medidas ni mínimos atribuidos a una norma:

| Característica | Culata T5 | Cigüeñal +QT |
| --- | --- | --- |
| Rp0,2 | ≥160 MPa | ≥650 MPa |
| Rm | ≥200 MPa | 900–1.100 MPa |
| Alargamiento | ≥1 % | ≥12 % |
| Estricción Z | Sin requisito propio de estudio | ≥50 % |
| Charpy V2 longitudinal a 20 °C | Sin requisito propio de estudio | Cada una de tres probetas ≥35 J |
| Dureza de entrada | 65–100 HBW | 270–320 HBW |

En culata, 160 MPa es dos veces el límite de presión media de estudio de
80 MPa. En cigüeñal, 650 MPa supera la criba `2 × 0,62 × 500 = 620 MPa`
del contacto lineal elástico ideal. Estas relaciones no comprueban
plasticidad local, fatiga ni servicio. Rm, ductilidad y dureza son objetivos
adicionales elegidos: no se deducen de esas cribas. La ventana del acero
coincide con la referencia de barra de 40–<100 mm de Ovako; se solicita su
demostración independiente sobre la forja, cuya sección efectiva no se
sustituye por el diámetro nominal de un apoyo. No se infiere Rp0,2 de HBW.

## Geometría y variaciones

Los sólidos nominales siguen siendo
[PF-CUL-02](../data/cad/estudio/preforma-culata-estudio.step) y
[PF-CIG-02](../data/cad/estudio/preforma-ciguenal-estudio.step).
La culata con radios [CUL-E-02](../data/cad/estudio/culata-radios-estudio.step)
está contenida en su preforma por diferencia booleana vacía. La contención
del cigüeñal corresponde a P-CIG-5-C en el
[estudio geométrico](../results/definicion-piezas/estudio-fabricacion-fusion.json).
Los nominales no sustituyen planos de coquilla/matriz, salidas o fibra.

| Zona | Reserva nominal, mm | Variación de entrada admisible, mm | Reserva mínima a recepción, mm |
| --- | --- | --- | --- |
| Culata, inferior y cierres | 3 normal | Suministro ±0,60 | 2,40 |
| Culata, planos de junta laterales F004/F251 | 2 normal; R6 y paredes conservadas sin reserva de mecanizado | Suministro ±0,40 en planos; perfil ±0,50 en superficies conservadas | 1,60 en planos |
| Culata, guías | 1,50 radial | Prenúcleo ±0,35 y descentrado ≤0,30 | 0,85 |
| Culata, cajas | 0,50 radial | Prenúcleo ±0,10 y descentrado ≤0,10 | 0,30 |
| Culata, distribución parcial | 1 radial | Prenúcleo ±0,20 y descentrado ≤0,20 | 0,60 |
| Cigüeñal, apoyos/muñequillas | 2,50 radial | Suministro ±0,60 y descentrado ≤0,40 | 1,50 |
| Cigüeñal, brida/nariz | 2 radial | Suministro ±0,50 y descentrado ≤0,30 | 1,20 |
| Cigüeñal, extremos | 3 axial | Suministro ±0,60 | 2,40 |

Son límites propios de entrada derivados del presupuesto ya elegido. Cada
partida se verifica por separado; su suma no permite compensar un prenúcleo
fuera de límite. Las cuotas de localización y transferencia quedan en el
proceso, además del saneado y acabado. El margen mínimo tras todas esas
partidas es 0,10 mm en cajas; no es una tolerancia adicional de suministro.

Para superficies conservadas se fija inicialmente una banda de perfil
±0,50 mm respecto al nominal, sin reducir la reserva de zonas mecanizadas
ni dar por validada la función de las cavidades. Los datos especifican
escaneado/CMM, alineamiento rígido con datums de proceso, control volumétrico
de prenúcleos inaccesibles y temperatura de referencia de 20 °C. El objetivo
de incertidumbre dimensional es U≤0,05 mm: una reserva mínima de 0,30 mm
exige una medida ≥0,35 mm con esa U. También se verifican las huellas y
generatrices de los apoyos, sin tomar una cara colada como datum preciso.

## Lote, muestras y aceptación

Un lote reúne una sola colada, revisión, modalidad y carga de tratamiento.
El pedido de estudio exige documento de inspección 3.1 de EN 10204, por
decisión propia, junto con informes dimensionales, tratamiento y END
trazables. El certificado solo no cualifica el suministro.

Documentación, identidad, visual, geometría y dureza se comprueban en todas
las piezas. En culata se elige una pieza sacrificable por lote T5, con
tracción en puente entre cámaras y zona maciza extrema; no se sustituyen
esas zonas por probetas coladas separadamente sin correlación. En cigüeñal
se exige prolongación representativa por colada/carga +QT, tracción y tres
Charpy longitudinales; la homologación inicial compara además núcleo de
contrapeso, apoyo y muñequilla de un forjado sacrificado. La extracción
requiere coordenadas y orientación registradas y método de probeta acordado.

Los datos fijan tres zonas de dureza por pieza, pads fuera del volumen
final, preparación sin piel/cascarilla y perfiles hacia núcleo en la
homologación. El método, su escala/carga, la geometría de probeta, la
incertidumbre y la representatividad se deben demostrar antes de aceptar.

La integridad se comprueba mediante visual y penetrantes en culata,
partículas magnéticas en forja y examen interno por técnica cualificada.
Se prohíben indicaciones lineales interpretables como grietas/pliegues.
Como límites iniciales propios, la culata no admite poros resueltos >0,50 mm
en la zona de influencia de 2 mm de guías/cajas ni discontinuidades que
intercepten sus superficies finales; la resolución objetivo es ≤0,10 mm.
La forja se examina con referencias UT equivalentes a fondo plano Ø2 mm y
pérdida local de eco de fondo ≤50 %, con correcciones y zonas ciegas
declaradas. Un reflector equivalente no es el tamaño real de un defecto.
Estas cifras no se atribuyen a normas ni se presentan como técnicas ya
cualificadas. Una cobertura insuficiente obliga a técnica complementaria
o retención. La ficha oficial ASTM A275 fundamenta el método MT, pero
expresamente no establece la aceptación del componente.

Se aplica banda de guarda con la U real de cada característica: máximo
`y + U ≤ T`, mínimo `y − U ≥ L` e intervalo `L + U ≤ y ≤ H − U`.
Sin método y U demostrados no se emite conformidad. Un fallo retiene el lote;
no se compensa con promedios ni con una sustitución silenciosa de muestra.
Después del primer saneado se inspeccionan referencias, defectos abiertos y
reserva antes del siguiente amarre.

Continúan faltando el acuerdo de propiedades T5, las garantías de núcleo
del forjado, los certificados, las piezas/probetas y la demostración de los
END. Impiden cualificar un suministro real; no dejan sin definir los
objetivos nominales y el procedimiento del caso. La retención funcional de
insertos y la validación térmica/fatiga del motor requieren sus propias
interfaces y no se obtienen de esta recepción de preformas.

Reproducción: `scripts/uv.ps1 run --locked python scripts/verificar_suministro_preformas.py`.
