# Cierre del lateral, de los apoyos y del montaje excéntrico

## Encargo

Cerrar tres geometrías de proceso con los sólidos de estudio que ya existen.
Cada intención termina cuando el barrido o el sólido intermedio está medido,
la intersección que corresponde es nula y la frase abierta de la ruta ha
sido sustituida por ese resultado. Si el primer útil o la primera envolvente
corta material que tiene que seguir, el mismo encargo cambia el útil, el
paso o la envolvente y repite la medición hasta dejarla nula.

Este archivo es el encargo. Se retira cuando las tres intenciones están
escritas en [rutas-fabricacion.md](../docs/rutas-fabricacion.md) y en
`data/fabricacion/cierre-geometria-proceso.json`. No se toca la memoria, el
emplazamiento, el baño, el horno ni el diseño de los conductos.

## Base

Partir de los cuatro archivos de `data/cad/estudio/` y de las cifras ya
escritas en la ruta y en el
[diseño de estudio](../docs/diseno-fabricacion-estudio.md). Antes de medir,
importar en Fusion con `importToNewDocument`, en solo lectura, y exigir el
cuerpo, las caras y el volumen guardados:

| Archivo | Cuerpo | Caras | Volumen |
| --- | --- | --- | --- |
| `preforma-culata-estudio.f3d` | Estudio PF-CUL-02 | 791 | 5882129.18477822 mm³ |
| `culata-radios-estudio.f3d` | CUL-E-02 R exterior 0.08 interior 0.02 llano 0.39999999999999997 nominal | 817 | 5335771.687254947 mm³ |
| `preforma-ciguenal-estudio.f3d` | Estudio PF-CIG-02 | 133 | 3886231.6946771373 mm³ |
| `ciguenal-estudio.f3d` | P-CIG-5-C estudio: nudos interiores y puntas 140 grados | 176 | 3552030.8532235133 mm³ |

Si alguno no coincide, la medición se detiene y no se escribe JSON. Cerrar
cada importación con `close(False)`, sin guardar ni exportar. Los índices de
cara de esa importación no se reutilizan en otra.

El resultado único va a `data/fabricacion/cierre-geometria-proceso.json`,
con el cuerpo, el volumen, la herramienta o la envolvente usada y las
intersecciones. La ruta solo conserva el párrafo que sustituye a la frase
abierta y el enlace a ese JSON.

## 1. Lateral real de la culata

El tiempo de 281.353,7 s de CUL-01.3 sale de dos rectángulos de 567 × 81 mm
a paso 1 mm y 0,10 mm. Las caras medidas en y = ±90 mm tienen 30.830,978 mm²
y 30.026,730 mm², huecos incluidos. El rectángulo no es la cara.

Construir el estado de los laterales desde PF-CUL-02, retirando solo la
reserva documentada de y = ±92 mm a y = ±90 mm y conservando las paredes de
conducto. Barrer sobre ese sólido la fresa esférica Ø5 ya usada en la ficha,
con mango hasta 35 mm y portaherramientas Ø12 hasta 70 mm del centro
esférico, en las dos orientaciones ya documentadas.

El barrido termina cuando se cumplen las tres medidas a la vez:

- el material entre y = ±92 mm y la cara y = ±90 mm que queda dentro de la
  herramienta es inferior a 0,05 mm³;
- la herramienta, el mango y el portaherramientas no intersectan el sólido
  final ni un conducto;
- el tiempo de corte sale del área barrida, del paso y del avance, y
  sustituye a 281.353,7 s en la ficha y en la suma de la ruta.

Si la esfera Ø5 deja más de 0,05 mm³ o corta un conducto, cambiar en este
mismo encargo el paso, la orientación o el útil de desbaste ya recorrido
(ALB225 con su portaherramientas) y repetir el barrido. El rectángulo de
567 × 81 mm sale de la ruta. Recalcular con
`scripts/calcular_ruta_completa.py`.

## 2. Sólido intermedio de los seis apoyos

La cota conservadora de los seis apoyos permite usarlos en el paso 5 y no
reconstruye el sólido. Construirlo desde PF-CUL-02 retirando solo las
reservas ya escritas: plano inferior de z = −3 mm a z = 0, cierres de
z = 83,559146 mm a z = 80,559146 mm y laterales de y = ±92 mm a
y = ±90 mm. No mecanizar guías, cajas ni prenúcleos.

Colocar en ese sólido las seis zapatas del diseño de estudio:

- tres discos Ø12 en (−550; −80), (−80; −80) y (−350; 80) mm, sobre
  z = 80,559146 mm, con zapata exterior de 20 mm;
- dos laterales en x = −550 y x = −320 mm, z = 30 mm;
- una longitudinal en (−591,418878; 0; 25) mm.

Cada disco queda entero sobre su cara y cada zapata de 20 mm deja
intersección nula con el sólido. Si una zapata corta, moverla sobre la
misma cara de referencia hasta una zona libre y guardar el punto nuevo.
Sustituir en la ruta la frase que dice que la cota no reconstruye el sólido
por el volumen, las caras y las seis intersecciones de este cuerpo.

## 3. Carcasas, torreta y sombra del hombro

El cierre C1–C4 y C6 del conjunto SDJCR 1212K 07-S ya está medido. C5 deja
fuera las carcasas de luneta y la torreta. La sombra bajo el techo
r = 32,60 mm mide 222,011449 mm³ por hombro.

Modelar las carcasas con las cifras ya fijadas: anillo Ø180 mm, carcasa
Ø240 mm, ancho 20 mm, en las cinco posiciones y en las parejas activas
1–2, 4–5, 2–3 y 3–4. Modelar la torreta como el sólido que envuelve la
unidad M-R1 ya medida: radio 182,63 mm en corte y 248,53 mm en el relevo
Rc = 100 mm, más el conjunto plaquita, mango y bloque 3-2-1.

Barrer ese conjunto en M1, M4, M2 y M3. La intersección con la pieza, con
los anillos activos y con las carcasas tiene que ser nula. Si no lo es,
mover la estación o reducir la carcasa en este mismo encargo, repetir el
barrido y escribir los diámetros y la holgura finales en el área E.

Construir el sólido de la sombra de 222,011449 mm³ e intersectarlo con
P-CIG-5-C. Si la intersección es nula, ese volumen queda en la preforma,
fuera de la pieza de entrega, y desaparece de la ruta la condición de abrir
la ventana de preforma. Si la intersección es positiva, prolongar en este
mismo encargo el recorrido del 1212 o la ventana de la preforma hasta dejar
esa intersección en cero, y sustituir los 222,011449 mm³ por el volumen
final medido.

## Cierre del archivo

Al quedar las tres mediciones en el JSON y las frases sustituidas en la
ruta, borrar este archivo. No deja una segunda lista de trabajo.
