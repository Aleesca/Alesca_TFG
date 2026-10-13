# Evaluación reproducible de emplazamientos mediante AHP e indicadores

## Identificación

- **ID:** SPEC-001.
- **Nombre:** evaluación reproducible de emplazamientos mediante AHP e indicadores.
- **Estado:** Vigente para el comportamiento de la herramienta; sus datos,
  alternativas, indicadores y preferencias son entradas con su propio estado.
- **Última actualización:** 2026-10-13.
- **Origen:** [plan autorizado](../plans/emplazamiento-planta-motorizacion.md#plan-de-implementación-de-la-selección-mediante-ahp),
  orden del usuario «implemente emplazamiento-planta-motorizacion.md» y
  [seguimiento](../plans/ejecucion/emplazamiento-planta-motorizacion.md).

La capacidad es nueva y el catálogo no tiene una propietaria anterior. Esta
spec formaliza el comportamiento definido en el plan autorizado, que prevé
delimitarla antes de programarla. No convierte los parámetros candidatos en
requisitos industriales ni resuelve las decisiones de entrada del usuario.

## Propósito

Reproducir la evaluación de espacios industriales físicos españoles a partir
de un libro editable de entradas, juicios del usuario y evidencia identificada.
El AHP determina pesos de criterios; escalas fijas de indicadores califican
los espacios. El resultado conserva su procedencia y explica cuándo no puede
declararse una selección.

## Alcance y exclusiones

La capacidad comprende lectura de entradas, construcción de matrices
recíprocas, pesos por autovector principal, consistencia, composición
jerárquica, escalas, admisibilidad, contribuciones, clasificación y sensibilidad.
Conserva identificadores de alternativas, criterios y escenarios y produce
resultados enlazados al libro, fuentes, configuración y versión de código.

No compara espacios por juicios pareados, descubre datos por sí misma, asigna
preferencias automáticas ni certifica viabilidad real. No incluye simulación
de producción, geotecnia, proyecto de incendios ni captaciones de agua.

## Comportamiento esperado

1. El libro distingue instrucciones, criterios/escalas, alternativas, datos y
   procedencia, escenarios y juicios con justificación. Un dato observado no
   se identifica como artificial ni un supuesto como dato de parque.
2. Una comparación indica dirección e intensidad entre 1 y 9. La herramienta
   genera diagonal 1 y comparación inversa recíproca, conservando el juicio
   original. Detecta entradas incompletas, duplicadas o incompatibles.
3. Cada matriz completa produce pesos positivos normalizados mediante su
   autovector principal, valor propio máximo, CI y CR. Se identifica la serie
   RI utilizada. Los pesos locales se multiplican por el peso de su familia.
4. CR superior a 0,10 permite un diagnóstico y conserva los valores; impide
   selección final. La herramienta no corrige juicios por el usuario.
5. Las puntuaciones numéricas interpolan entre anclas fijas y justificadas;
   las cualitativas aplican niveles descritos. Se conserva sentido favorable,
   unidad y escala. Añadir o retirar espacios no redefine las anclas.
6. Admisibilidad distingue cumplimiento, incumplimiento e inconclusión con
   evidencia. Una ventaja no compensa un incumplimiento; un requisito crítico
   desconocido no hace admisible la alternativa. ND no se transforma en cero.
7. Solo una alternativa admisible con datos suficientes recibe resultado
   completo. Se muestran contribuciones y empates sin forzar un ganador. La
   selección final requiere consistencia aceptable, revisión previa de entradas
   y suficiente cobertura territorial: objetivo de seis espacios físicos
   concretos, dos por región en Castilla y León, Aragón y Galicia; mínimo
   justificado de cuatro en dos regiones después de buscar reemplazos.
8. Costes se expresan en euros constantes de 2026, distinguiendo iniciales y
   recurrentes. El coste del horizonte es inicial más recurrente anual por
   años, sin descuento. Una partida desconocida no se omite de una suma para
   aparentar un coste completo. Cada concepto se cuenta una vez y el caso base
   no descuenta ayudas no concedidas.
9. La sensibilidad modifica cada peso de familia ±10 % y ±20 %, renormalizando
   proporcionalmente el resto. También examina escenarios de volumen y red
   logística y horizontes de cinco, diez y quince años. Informa estabilidad,
   cambios, empates o imposibilidad de cálculo por datos ausentes.
10. Datos artificiales verifican los cálculos en un ámbito separado y no
    producen un emplazamiento seleccionado como resultado territorial.

## Criterios de aceptación

- Se reproduce un caso de comprobación con pesos y puntuaciones conocidos,
  reciprocidad y composición jerárquica verificadas independientemente.
- Se diagnostican matrices incompletas/inconsistentes sin selección final;
  los juicios permanecen intactos.
- Se comprueban anclas, interpolación, sentido favorable, datos desconocidos y
  estabilidad de puntuaciones al cambiar el conjunto de alternativas.
- Se comprueban clasificación, contribuciones y empates de casos artificiales,
  manteniendo separada su condición de la evidencia observada.
- Las perturbaciones de pesos conservan suma 1 y proporciones relativas del
  resto; los costes de los tres horizontes mantienen alcance y unidad comunes.
- Una ejecución conserva huella del libro, entradas/configuración utilizadas,
  fuentes y versión del código; los resultados explicitan impedimentos de
  selección y sensibilidad cuando falta información.

## Decisiones y restricciones

La implementación utiliza Python con dependencias gestionadas mediante uv y
`uv.lock`. El libro es la interfaz editable; el programa contiene la lógica
de cálculo. Las escalas y los juicios son entradas explícitas; no se calibran
con mínimos/máximos del conjunto ni se infieren de sus datos.

La selección regional del usuario es Castilla y León, Aragón y Galicia. La
capacidad de producción de referencia es 300.000 motores equivalentes al año,
con una culata y un cigüeñal por motor. Días de trabajo, turnos, horas
disponibles y pérdidas siguen pendientes y no se derivan ritmos horarios de la
referencia anual. En el emplazamiento de esta etapa se procesan culata y
cigüeñal con sus auxiliares; se excluyen montaje y ensayo del motor completo.
Las alternativas son espacios físicos concretos: naves en compra o alquiler y
parcelas para construir. Varias modalidades de una misma nave se mantienen
como opciones de un único espacio físico. Las valoraciones existentes pueden
orientar los juicios AHP, pero no se convierten directamente en matrices.
La [matriz académica candidata](../TFG_Memoria/docs/emplazamiento-ahp-criterios.md)
conserva el inventario y los límites de medición. Los valores candidatos del
caso permanecen identificados como supuestos, sin dotación o capacidad
industrial demostrada. La ausencia de alternativa admisible y suficientemente
respaldada constituye un resultado válido.

## Dependencias

Se necesita evidencia de espacios físicos, caso/escenarios y red logística
explícitos, matriz y escalas revisadas antes de recoger preferencias y juicios del usuario.
La herramienta puede detectar estas carencias sin fabricarlas ni emitir
selección. La caracterización física y la evidencia deben distinguir datos de
parque de datos atribuibles al inmueble; el recuento de cobertura territorial
usa espacios físicos distintos, no modalidades contractuales. La integración
académica requiere fuentes verificadas y el flujo canónico de compilación de
la memoria.

## Registro de cambios

| Fecha | Resumen | Motivo |
|---|---|---|
| 2026-10-08 | Primera formalización del comportamiento AHP e indicadores definido en el plan autorizado. | Delimitar la capacidad nueva en el catálogo antes de programarla; decisiones territoriales y preferencias conservadas como entradas. |
| 2026-10-13 | Se amplía la alternativa de parque a espacio físico concreto, con naves en compra/alquiler y parcelas; se fijan regiones y referencia anual, manteniendo calendario y escalas como pendientes. | Replanificación del emplazamiento para comparar opciones físicas compatibles con el alcance de culata y cigüeñal, sin confundir modalidades contractuales ni derivar un calendario no decidido. |
