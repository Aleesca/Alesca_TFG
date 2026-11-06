# Cierre del lateral, de los apoyos y del montaje excéntrico

## Encargo

Medir tres geometrías de proceso con los sólidos y los útiles ya escritos.
Cada intención termina cuando esa medición está en el JSON y la ruta cita
el volumen, el área o la intersección obtenidos. El resultado es el que
salga de la medición. No se mueve una zapata, no se encoge una carcasa y
no se cambia de útil para conseguir una intersección nula.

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

Registrar el volumen de reserva que el barrido no alcanza, la intersección
de la herramienta con el sólido final y con los conductos, y el tiempo de
corte calculado con el área barrida, el paso y el avance. Ese tiempo
sustituye a 281.353,7 s solo cuando el barrido es el de la esfera Ø5
documentada. El rectángulo de 567 × 81 mm sale de la ruta en ese momento.
Recalcular con `scripts/calcular_ruta_completa.py`.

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

Medir el área de cada disco que cae sobre su cara y la intersección de cada
zapata de 20 mm con el sólido. Sustituir en la ruta la frase que dice que
la cota no reconstruye el sólido por el volumen, las caras y esas seis
intersecciones. Las zapatas permanecen en los puntos escritos.

## 3. Carcasas, torreta y sombra del hombro

El cierre C1–C4 y C6 del conjunto SDJCR 1212K 07-S ya está medido. C5 deja
fuera las carcasas de luneta y la torreta. La sombra bajo el techo
r = 32,60 mm mide 222,011449 mm³ por hombro.

Modelar las carcasas con las cifras ya fijadas: anillo Ø180 mm, carcasa
Ø240 mm, ancho 20 mm, en las cinco posiciones y en las parejas activas
1–2, 4–5, 2–3 y 3–4. Modelar la torreta como el sólido que envuelve la
unidad M-R1 ya medida: radio 182,63 mm en corte y 248,53 mm en el relevo
Rc = 100 mm, más el conjunto plaquita, mango y bloque 3-2-1.

Barrer ese conjunto en M1, M4, M2 y M3. Registrar la intersección con la
pieza, con los anillos activos y con las carcasas, y la holgura mínima.
Las carcasas y la estación se quedan en las cifras ya escritas.

Construir el sólido de la sombra de 222,011449 mm³ e intersectarlo con
P-CIG-5-C. Escribir ese volumen de intersección en la ruta, en el lugar de
la condición de abrir la ventana de preforma.

## Cierre del archivo

Al quedar las tres mediciones en el JSON y las frases sustituidas en la
ruta, borrar este archivo. No deja una segunda lista de trabajo.
