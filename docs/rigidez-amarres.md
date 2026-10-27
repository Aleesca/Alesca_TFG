# Rigidez de los amarres de estudio

El cálculo sustituye la adopción anterior de UTIL-CUL-01 y UTIL-CIG-01R. Aquella
conclusión salía del modelo de vigas anterior a la construcción v2. No se
presenta como el útil vigente. Lo que sigue es el resultado regenerado el
2026-10-27 por
[calcular_rigidez_amarres.py](../scripts/calcular_rigidez_amarres.py), con
entrada en
[rigidez-amarres.json](../data/fabricacion/rigidez-amarres.json) y salida en
[rigidez-amarres.json](../results/definicion-piezas/rigidez-amarres.json).
No es un ensayo ni un útil validado.

## Materiales y cuota

Los módulos salen de `materiales_hipotesis` de
[estudio-fabricacion.json](../data/fabricacion/estudio-fabricacion.json):
70 000 MPa y ν = 0,33 para la culata; 210 000 MPa y ν = 0,30 para el acero de
la pieza y del útil. No son un módulo T5 medido, ni mínimos de T6, ni una
barra Ovako.

La cuota sigue siendo el 20 % de (T − U), o del semiancho bilateral que queda
tras U. El equilibrio y las reacciones positivas no demuestran rigidez.

| Característica | Cuota |
| --- | --- |
| Planitud global del inferior | 0,009 mm |
| Planitud de cierres | 0,0052 mm |
| Planitud de laterales | 0,009 mm |
| Redondez de muñón | 0,0005 mm |
| Aportación del eje a la cilindricidad | 0,0008 mm |
| Variación de la excentricidad de 44 mm | 0,0032 mm |
| Error de fase | 0,008° |

## Caso documentado

`construccion.revision_culata` fija una precarga por brida. Cada brida
primaria queda en 2 500 N. El contrapunto primario de esta revisión queda en
500 N, distinto de los 2 500 N del estudio. Cada una de las cuatro bridas
coaxiales nuevas queda en 2 500 N. Laterales, 3 000 N; axial, 2 000 N.

El mensaje de coordinación que citaba 1 000 N por brida coaxial no es ese
caso. Queda como hipótesis `brida-coaxial-1000N` en
`apoyos_adicionales.hipotesis_distinta`, calculada aparte y no sumada a los
2 500 N.

En el cigüeñal, la mordaza cóncava sobre la muñequilla es UTIL-CIG-02 y
`fase.adoptada` es falso. La fase que se calcula como propuesta es
UTIL-CIG-03: dos zapatas sobre el mismo alma, el mismo signo de z y normales
±Y. El brazo es r×n. En el alma usada vale ±43,897 mm; R15 es la curvatura
de la cara y R16 es la zapata propuesta, con R* = 240 mm. El contacto de
14 mm cabe en el intervalo axial de 15,5 mm, con 0,75 mm por lado. F163 se
palpa antes de cerrar las zapatas y se retira antes del acabado. La
muñequilla queda libre.

La pinza 30–60 mm deja el voladizo medido de 13,0 mm en la preforma, con el
extremo en x = 73 mm, y de 10,0 mm en la entrega. El apoyo radial de esa
pinza no es la ruta del par. La ruta de par por la brida, desde el plano
x = −640 mm hasta x = −110 mm, se integra con J de las secciones y se juzga
aparte.

## Modelo

La pieza es una viga de Euler a lo largo de X, con el centro de masa y los
productos de área de cada clip. La inercia geométrica sale del tensor másico,
I_mm4 = I_kg_cm2 / (ρ t) · 1e5, y a los momentos transversales se les resta
A t²/12. El momento polar no se usa como constante de torsión: J es el de
Saint-Venant del ráster. Un clip vacío no se interpola. La aguja y
`cilindro_D12_primera_pared` no son espesor de pared.

Los apoyos son muelles normales. En la culata revisada entran los cuatro
discos D12 adicionales, en x = −450 y −215 mm e y = ±80 mm, con la brida
coaxial de 2 500 N. La precarga se resuelve antes del bloqueo; el corte es
un incremento sobre ese estado. La forma de la cara quita solo el movimiento
rígido del campo de precarga. El incremento de corte permanece en el marco
de la máquina. La fuerza de corte se equilibra con el cortante de la viga.
La fricción μ = 0,15 se acota como disco tangencial |t| ≤ μN, sin un único
μNR sobre el giro de flexión.

En el cigüeñal revisado, las lunetas usan la precarga escrita de 300 N por
contacto y se retira la del apoyo que se corta. La diferencia de las dos
fuerzas de zapata entra como fuerza lateral, con los dos signos del par. El
disco de centro fijo no se usa para escalar una fuerza de corte admisible:
2 214 N y 633 N quedan retirados.

La viga no transfiere carga entre islas ni deforma la pared de las cajas.
Esa parte corresponde a la elasticidad del sólido.

## Culata

Con UTIL-CUL-02, J de estudio y las bridas de 2 500 N, la forma de viga
frente a su cuota es:

| Montaje | Forma | Solo precarga | Cuota | Contacto cerrado |
| --- | ---: | ---: | ---: | --- |
| Inferior | 0,0233 mm | 0,00174 mm | 0,009 mm | sí |
| Cierres | 0,0287 mm | 0,00131 mm | 0,0052 mm | no |
| Lateral +Y | 0,0132 mm | 0,00047 mm | 0,009 mm | no |
| Lateral −Y | 0,0110 mm | 0,00102 mm | 0,009 mm | no |
| Distribución | 0,00684 mm | 0 | 0,0052 mm | sí |
| Guías y cajas | 0,0270 mm | 0,00216 mm | 0,0052 mm | no |

La precarga sola queda por debajo de 0,0022 mm. El incremento de corte es el
que saca la forma de la cuota. En cierres, laterales y guías la envolvente
abre un contrapunto bloqueado; en el lateral +Y también un apoyo, con
reacción mínima −159 N. Los cuatro discos D12 no bastan.

La hipótesis de 1 000 N deja reacciones mínimas negativas en los seis
montajes, entre −296 N y −1 411 N, y no baja la forma. No se adopta.

## Cigüeñal

UTIL-CIG-03, en la entrega y con J de estudio, da una excentricidad máxima
de 0,00533 mm y una fase máxima de 0,0113°. Las cuotas son 0,0032 mm y
0,008°. En la preforma, 0,00408 mm y 0,0106°. El giro de Saint-Venant entre
el alma y el corte, 30,25 mm en el primer muñón, es 0,00101° en la entrega
y no es lo que agota la fase: la agota el desplazamiento lateral del eje.
La fuerza lateral de las zapatas llega a 2 005 N en la envolvente. La
reserva de las lunetas de 300 N es −759 N, así que ese apriete no mantiene
el contacto. Las zapatas del alma conservan 1 298 N. F163 figura retirado
durante el corte. La redondez de generación del contorno, ya sin la
traslación del círculo, queda entre 0,00085 mm y 0,00115 mm, por encima de
0,0005 mm.

La ruta de la brida acumula 0,0113° en la preforma y 0,0153° en la entrega.
Las dos superan 0,008°. No se adopta. El anillo 66–72 mm en x = −640 mm, con
fracción de material 1 y 20 mm libres, sigue siendo apoyo axial, no esa ruta
de par.

La mordaza cóncava, 2 300 N y 10 mm, da 0,00299 mm de pico a valle en
tensión plana. Supera 0,0005 mm y no se adopta, aunque el giro de una barra
de fase cupiera en la cuota. La tracción de la V a 4 800 N sobre la
generatriz da 0,002284 mm de redondez local y 0,000584 mm de cambio de
diámetro. Es la ovalización bajo esa precarga, no la redondez libre de una
superficie que no se está cortando.

## Elasticidad 3D

El contraste del elemento y la culata de entrega están en
[elasticidad-solida.json](../results/definicion-piezas/elasticidad-solida.json),
estado `culata_calculada`. La comparación de las dos mallas está en
[elasticidad-solida-resumen.json](../results/definicion-piezas/elasticidad-solida-resumen.json),
estado `comparacion_de_estudio_sin_adoptar_util`.

El bloque de 10 mm reproduce el acortamiento analítico con error de uz del
orden de 10⁻¹¹. La viga empotrada, con cortante, queda a 0,99 % en la malla
de 5 mm y a 0,87 % en la de 2,5 mm. Esas cifras no se trasladan a la culata.

La entrega usa tetraedros de orden 2 con aristas rectas
(`Mesh.SecondOrderLinear`). Las dos mallas tienen jacobiano positivo, seis
islas en guía y en caja, y residuos del orden de 10⁻¹¹. La gruesa tiene
145 239 nodos y un error relativo de volumen de 1,91 %; la fina, 300 163
nodos y 1,22 %. El caso documentado es UTIL-CUL-02. La hipótesis de 1 000 N
solo cambia las cuatro bridas coaxiales nuevas y queda resuelta aparte.

En la estación elegida, la guía y la caja Ø31, el ajuste de la pared
cilíndrica separa diámetro, centro y ovalización. La precarga sola deja la
envolvente diametral de la guía en 0,00015 mm. Con el corte, el cambio medio
de diámetro es 0,00072 mm en la gruesa y 0,00116 mm en la fina, frente a la
cuota de 0,00060 mm. La envolvente, que suma ese ajuste, la ovalización y el
residuo radial, queda en 0,105 mm y 0,104 mm. Las dos mallas difieren
0,00026 mm en esa envolvente. La caja Ø31 da 0,0166 mm y 0,0115 mm, y las
mallas difieren 0,0051 mm, por encima de su cuota de 0,0014 mm. La
componente de coaxialidad, al prolongar el eje de la guía hasta la caja, da
0,144 mm y 0,062 mm; la diferencia de 0,082 mm supera la cuota de 0,0052 mm.
Esas dos magnitudes no quedan resueltas a la escala de la cuota.

La forma de la cara primaria tras la precarga, fuera de los discos, es
0,00528 mm y 0,00450 mm. La diferencia, 0,00078 mm, cabe en la cuota de
0,0052 mm; la malla gruesa la supera por 0,00008 mm. Con 1 000 N las dos
quedan en 0,00536 mm y 0,00524 mm.

## Qué queda

No se adopta UTIL-CUL-02. La comparación 3D no cierra la cuota de la guía
en la estación calculada, y la caja y la coaxialidad no convergen entre
mallas. No se adopta tampoco UTIL-CIG-03, ni la mordaza cóncava, ni la ruta
de par por la brida. La propuesta dimensionada de lunetas y zapatas de alma
está en
[revision-amarre-ciguenal.json](../results/definicion-piezas/revision-amarre-ciguenal.json),
estado `propuesta_no_adoptada`: en preforma y en entrega siguen fuera de
cuota la excentricidad, la fase, el diámetro y la redondez. La cilindricidad
sí entra. No es un ensamblaje comprobado en CAD.

La comparación con la cuota de diámetro de la guía usa la envolvente de la
pared, no solo el cambio medio. El cambio medio ya queda en 0,00072 mm y
0,00116 mm, por encima de 0,00060 mm, y la envolvente, estable entre mallas,
queda en 0,105 mm.

En el cigüeñal, subir la precarga de luneta a 2 300 N en la preforma y
2 200 N en la entrega cierra el contacto y sigue fuera de excentricidad,
fase, diámetro y redondez. El contraste con rigidez de contacto de 10⁸ N/mm
baja la excentricidad y la fase por debajo de su cuota, y deja el diámetro
en 0,00259 mm en la preforma y 0,00339 mm en la entrega, frente a 0,00060 mm.
La redondez de ese límite es 0,000439 mm en la preforma y 0,000520 mm en la
entrega. La precarga de las V, sola, ya ocupa 0,00273 mm y 0,00282 mm de los
0,0032 mm de excentricidad. Engrosar la bancada dentro de este modelo de
viga no cierra el diámetro. El disco local del apoyo de entrega, con cuatro
zapatas a 2 200 N, da 0,00170 mm de redondez.

Cerrar esas cuotas depende de la elasticidad de la propia pieza bajo las
cargas de estudio y de un sólido 3D del cigüeñal con el útil comprobado en
CAD. Este cálculo no los tiene. No se baja la fuerza de corte para hacer
entrar la cifra.

La mesa, las uniones reales, el contacto rugoso y el módulo del suministro
siguen sin medirse. No hay repetibilidad. La estación de culata calculada
no se extiende al resto de guías ni a las cajas Ø35.