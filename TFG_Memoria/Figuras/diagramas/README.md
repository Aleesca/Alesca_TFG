# Diagramas existentes y flujo para nuevas figuras

Las nuevas figuras siguen el
[flujo ligero propietario](../../docs/criterios_redaccion_y_decisiones.md#flujo-ligero-para-nuevas-figuras).
Ese criterio regula integración, identificación, procedencia, reproducción y
cierre por lote. Esta carpeta conserva las fichas y fuentes separadas de los
recursos existentes; se consultan cuando sean pertinentes. `PLANTILLA.md`
queda como referencia del formato anterior.

## Figuras existentes del estado del arte

FIG-001–FIG-008 están integradas mediante `\input` desde el capítulo; sus
fuentes TikZ se compilan dentro de `main.tex`. No necesitan PDF intermedios.
Los archivos de imagen usados en la compilación se versionan directamente en
`../`: FIG-002 usa `FIG-002-enginetech-original.jpg` y FIG-003 usa
`FIG-003-sandvik.png` y `FIG-003-marposs-contacto.png`. No se requieren los
originales de descarga ni conversiones para compilar. Dos ventanas del JPEG
separan las caras superior e inferior, colocadas en paralelo. El WebP de
Sandvik conservado corresponde a FIG-003; la selección anterior de Sandvik
para FIG-002 queda documentada en su ficha, sin requerir sus archivos derivados.
Los estilos comunes se definen en `../../preamble.sty`: azul índigo para
recursos y procesos, malva para datos y almacenamiento, y coral suave para
decisiones y esperas. Los rellenos son claros, el texto negro y todas las
flechas negras, incluidas las anotaciones de fotografías, las comprobaciones
y los retornos. El verde petróleo se retira por indicación del autor.
Se emplean rectángulos, cajas redondeadas,
elipses, rombos y paralelogramos según su función; las fichas concretan el
significado local. No se exige usar los tres tonos en cada figura: las
anotaciones de las fotografías usan círculos en azul índigo y flechas negras.
Los rótulos, formas y tipos de línea permiten entender los recursos también
en escala de grises.

Para compilar la memoria desde `TFG_Memoria/`:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Los PNG necesarios para FIG-003 se incluyen en el repositorio, por lo que no
hace falta Pillow, Poppler ni un paso de preparación de imágenes. Las
anotaciones y composiciones se editan en las fuentes `.tex`. Las fichas
conservan URLs, metadatos de procedencia y condiciones de reutilización; no
presuponen que los archivos originales descargados estén versionados.

## Fotografía histórica FIG-009

La especificación editorial R1–R7 se mantiene en `FIG-009.md`. El archivo
integrado es `../FIG-009-motores-highland-park-1913.jpg`; su ficha registra
sus dimensiones y huella, la diferencia respecto de la imagen publicada por
The Henry Ford (THF32079) y que no consta cómo se transformó. Se incluye a
12 cm mediante `\includegraphics` en `../../sections/02_estado_arte.tex`.
La compilación canónica anterior reproduce su inclusión, cita, pie, índice y etiqueta
`fig:fabricacion-motores-highland-park`. La ficha registra licencia
CC BY-NC-SA 2.0, procedencia, dimensiones y SHA-256. Los candidatos anteriores
se conservan como antecedentes excluidos; no representan la selección vigente.
