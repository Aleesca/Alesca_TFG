# Plan: unificación de la atribución de figuras y tablas

## Resumen

Unificar las fórmulas de procedencia de las figuras y tablas de la memoria y
centralizar su composición en comandos LaTeX. El alcance inmediato comprende
las nueve figuras y la tabla de procesos del estado del arte; el criterio se
aplicará también a los recursos futuros.

Este plan recoge las decisiones editoriales acordadas el 2026-10-02. Está
**pendiente de ejecución**: no modifica todavía la configuración, los pies ni
sus fichas.

## Convención acordada

La atribución seguirá al título en el mismo pie. El comentario explicativo es
opcional; cuando se incluya, irá después de punto y coma. La frase terminará en
punto:

| Procedencia | Fórmula |
|---|---|
| Recurso elaborado íntegramente para la memoria, sin fuente externa. | `Fuente: Elaboración propia.` |
| Gráfico o síntesis elaborados para la memoria a partir de información externa. | `Fuente: Elaboración propia a partir de [1], [2].` |
| Imagen o diagrama de otra fuente, incluido cuando se modifica o se le añaden anotaciones. | `Fuente: Adaptado de [1], [2].` |

Un comentario opcional puede precisar la transformación, el crédito o un límite:
`Fuente: Adaptado de [1]; anotaciones de elaboración propia.` Las referencias se
producirán con `\cite`, conservando las citas IEEE entre corchetes separados,
sin comprimirlas en intervalos ni escribir sus números a mano.

## Cambios previstos

- Definir en `TFG_Memoria/preamble.sty` comandos robustos para las tres
  fórmulas: `\fuentepropia[comentario]`,
  `\fuenteapartir[comentario]{claves}` y
  `\fuenteadaptada[comentario]{claves}`. El comentario será opcional y cada
  comando producirá «Fuente:», el texto correspondiente, el comentario tras
  punto y coma cuando exista y el punto final.
- Aplicar los comandos en `TFG_Memoria/sections/02_estado_arte.tex` según la
  procedencia que ya consta en las fichas: adaptación para FIG-001, FIG-002,
  FIG-003, FIG-007 y FIG-009; elaboración propia a partir de fuentes para
  FIG-004–FIG-006, FIG-008 y la tabla de procesos.
- En el pie de la tabla, enumerar las siete fuentes mediante una sola llamada
  de cita, manteniendo además las citas en las filas para que cada afirmación
  conserve su respaldo identificable.
- Conservar los créditos por panel, la atribución y el enlace de licencia de
  FIG-009, y los comentarios breves que aclaren transformaciones o límites.
  Los títulos breves de los índices seguirán excluyendo la atribución.
- Registrar la convención en
  `TFG_Memoria/docs/criterios_redaccion_y_decisiones.md` y enlazarla desde
  `TFG_Memoria/docs/plan_figuras_diagramas.md` y
  `TFG_Memoria/Figuras/diagramas/PLANTILLA.md`. Sincronizar en las fichas los
  pies vigentes sin eliminar sus registros históricos.

## Aceptación y verificación

- Las tres fórmulas aparecen de manera uniforme, con y sin comentario opcional.
- Cada figura y la tabla identifican correctamente si se trata de adaptación o
  elaboración propia a partir de fuentes.
- Las citas múltiples muestran cada referencia en su propio corchete; el pie
  de la tabla enumera sus siete fuentes y las citas por fila permanecen.
- Los índices conservan títulos breves, sin incluir las atribuciones.
- La compilación canónica termina sin errores ni referencias ausentes. Se
  revisan los pies y la continuación de la tabla en el PDF.
- El diff confirma que solo se han actualizado la configuración de atribución,
  el capítulo, los registros editoriales relacionados y el estado operativo.

## Seguimiento

**Estado:** plan acordado, pendiente de ejecución.

| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-10-02 | Se acuerda una fórmula centralizada para elaboración propia, elaboración propia a partir de fuentes y adaptación de fuentes externas; se delimita su aplicación a las figuras y tabla actuales y futuras. | Unificar las atribuciones de la memoria y conservar la identificación explícita de sus referencias. |
