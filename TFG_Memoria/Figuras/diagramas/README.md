# Diagramas existentes y flujo para nuevas figuras

Las nuevas figuras siguen el
[flujo ligero propietario](../../docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras).
Ese criterio regula integración, identificación y revisión en el PDF. Esta
carpeta contiene las fuentes TikZ de los diagramas existentes.

## Figuras existentes del estado del arte

FIG-001–FIG-008 están integradas mediante `\input` desde el capítulo; sus
fuentes TikZ se compilan dentro de `main.tex`. No necesitan PDF intermedios.
Los archivos de imagen usados en la compilación se versionan directamente en
`../`: FIG-002 usa `FIG-002-enginetech-original.jpg` y FIG-003 usa
`FIG-003-sandvik.png` y `FIG-003-marposs-contacto.png`. No se requieren los
originales de descarga ni conversiones para compilar. Dos ventanas del JPEG
separan las caras superior e inferior, colocadas en paralelo.
Los estilos comunes se definen en `../../preamble.sty`: azul índigo para
recursos y procesos, malva para datos y almacenamiento, y coral suave para
decisiones y esperas. Los rellenos son claros, el texto negro y todas las
flechas negras, incluidas las anotaciones de fotografías, las comprobaciones
y los retornos. El verde petróleo se retira por indicación del autor.
Se emplean rectángulos, cajas redondeadas,
elipses, rombos y paralelogramos según su función. No se exige usar los tres
tonos en cada figura: las
anotaciones de las fotografías usan círculos en azul índigo y flechas negras.
Los rótulos, formas y tipos de línea permiten entender los recursos también
en escala de grises.

Para compilar la memoria desde `TFG_Memoria/`:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Los PNG necesarios para FIG-003 se incluyen en el repositorio, por lo que no
hace falta Pillow, Poppler ni un paso de preparación de imágenes. Las
anotaciones y composiciones se editan en las fuentes `.tex`.

## Fotografía histórica FIG-009

El archivo integrado es `../FIG-009-motores-highland-park-1913.jpg`. Se incluye
a 12 cm mediante `\includegraphics` en `../../sections/02_estado_arte.tex`, con
la etiqueta `fig:fabricacion-motores-highland-park`. La fotografía se atribuye a
The Henry Ford (THF32079), con licencia CC BY-NC-SA 2.0. No consta cómo se
transformó la imagen publicada para obtener el archivo utilizado.
