# Intenciones para la redacción del apartado de emplazamiento

## Objeto y alcance

Este documento conserva la intención editorial que guio la redacción del
apartado de emplazamiento de la nave industrial dentro del capítulo de
Metodología de la memoria. Registra la organización, profundidad explicativa y
presentación visual planteadas para ese trabajo. El apartado ya está redactado
en la memoria; las formulaciones en futuro de las secciones siguientes recogen
la intención de partida y no describen trabajo pendiente.

El apartado deberá desarrollar un argumento continuo: explicar la importancia de
la localización, presentar el método y los criterios, mostrar la comparación,
analizar las alternativas finalistas y justificar la decisión final. Se busca una
estructura rigurosa, visual y jerarquizada, con títulos propios para cada criterio
y cada localización, evitando que su desarrollo quede reducido a menciones en
negrita.

El alcance técnico y los resultados se tomarán de la
[definición del emplazamiento](definicion-emplazamiento.md), la
[especificación de evaluación](../specs/SPEC-001-evaluacion-emplazamientos-ahp.md)
y sus datos y cálculos asociados. Estas intenciones no modifican criterios,
ponderaciones, puntuaciones ni la selección documentada.

## 1. Introducción contextual y objetivo del estudio

La apertura deberá explicar la trascendencia estratégica de la localización en la
planificación de los procesos industriales y relacionarla con tres consecuencias
concretas: la logística de abastecimiento y expedición, los costes de explotación
y la eficiencia productiva global.

Se formulará expresamente el objetivo del estudio: determinar la ubicación óptima
entre las alternativas evaluadas mediante un análisis multicriterio que equilibre
exigencias técnicas, económicas, ambientales y estratégicas. La introducción
situará ese objetivo en las necesidades de la planta y anticipará el recorrido
del apartado.

## 2. Fundamento metodológico y representación del proceso

Se pretende desarrollar el fundamento del método AHP (*Analytic Hierarchy
Process*), explicando su finalidad, la jerarquía del problema y la relación entre
objetivo, criterios y alternativas. La explicación deberá permitir comprender
cómo se establecen las prioridades, cómo se valoran las localizaciones y cómo se
obtiene el balance global.

La presentación se apoyará en un diagrama de jerarquía, un diagrama de flujo o
ambos, según lo que resulte necesario para representar con claridad:

- El objetivo de selección y su descomposición en criterios y alternativas.
- La secuencia de identificación, comprobación de admisibilidad, valoración,
  agregación de puntuaciones y decisión.
- La procedencia de los pesos y la comprobación de consistencia cuando se hayan
  empleado comparaciones pareadas.

La exposición deberá corresponder al procedimiento realmente aplicado. El
[texto metodológico actual](../TFG_Memoria/sections/emplazamiento/metodo.tex)
describe una ponderación directa de las prioridades del autor. Antes de presentar
la evaluación como una aplicación completa de AHP, deberá resolverse esa
coherencia metodológica. No se atribuirán al estudio matrices pareadas, pesos AHP
ni índices de consistencia que no estén documentados, ni se generarán juicios
ficticios a partir de las valoraciones disponibles.

## 3. Criterios de valoración con subsección propia

Cada uno de los quince criterios adoptados tendrá una subsección dedicada, con
título identificable dentro de la jerarquía del apartado. Se conservarán sus
denominaciones y el orden recogidos en las
[prioridades del autor](../data/emplazamiento/mis_valoraciones.md):

1. Demanda local.
2. Precio Suelo.
3. Acceso a distribuidores.
4. Restricciones medioambientales.
5. Integración Logística.
6. Carga impositiva.
7. Competencia.
8. Meteorología.
9. Coste de acceso de agua.
10. Gestión de residuos.
11. Coste de mano de obra.
12. Acceso a mano de obra cualificada.
13. Acceso a subvenciones.
14. Seguridad.
15. Acceso a instalaciones.

El desarrollo de cada criterio explicará su justificación para la planta, el
alcance de lo que valora y su relación con la viabilidad o el funcionamiento de
la actividad. También indicará la evidencia utilizada, la regla de puntuación,
el sentido favorable y el peso adoptado, diferenciando datos, hipótesis y
limitaciones cuando proceda.

Se distinguirá la importancia asignada al criterio de la nota obtenida por cada
alternativa. Las condiciones de admisibilidad permanecerán identificadas, de modo
que una ventaja en puntuación no oculte una incompatibilidad técnica o legal.

## 4. Matriz comparativa completa en página apaisada

Tras presentar los criterios, se incorporará una matriz comparativa completa en
una página independiente y en formato apaisado. La tabla deberá concentrar las
notas y puntuaciones de todas las alternativas evaluadas frente a todos los
criterios adoptados.

La matriz incluirá:

- La identificación inequívoca de cada alternativa.
- Los quince criterios y sus pesos.
- Las notas por criterio y alternativa y sus contribuciones ponderadas,
  distinguidas mediante encabezados claros.
- La puntuación global y el orden resultante de la comparación.
- Las unidades, escalas, intervalos o datos pendientes necesarios para interpretar
  las cifras sin confundir incertidumbre con una nota nula.

Su orientación y distribución deberán permitir leerla sin reducir excesivamente
el tamaño del texto. Tendrá título, referencia en el cuerpo del apartado, fuente
y las notas explicativas imprescindibles. Se evitará su fragmentación entre
páginas y se recuperará la orientación ordinaria al continuar la exposición.

## 5. Evaluación individualizada de las alternativas finalistas

Cada localización finalista dispondrá de una subsección propia, identificada por
el emplazamiento concreto y su municipio. Dentro de ella se organizará el análisis
mediante sub-subsecciones temáticas que permitan reconocer los factores
determinantes y diferenciales de su viabilidad técnica y operativa.

La organización temática atenderá, según la evidencia y las particularidades de
cada alternativa, a los siguientes aspectos:

- Identificación del inmueble, características físicas y contexto territorial.
- Conectividad, abastecimiento y expedición.
- Condiciones técnicas de implantación, infraestructuras y servicios.
- Factores económicos, laborales y estratégicos determinantes.
- Condicionantes ambientales, territoriales y operativos relevantes.

La explicación será cualitativa y razonada, vinculada a los criterios y a las
notas de la matriz. Deberá mostrar por qué una característica favorece o limita
la alternativa, sin limitarse a repetir cifras. Se mantendrá una base temática
comparable entre localizaciones, dando mayor desarrollo a los factores que
expliquen sus diferencias.

## 6. Decisión final y justificación de la elección

El apartado concluirá con una decisión final explícita. Se identificará sin
ambigüedad la ubicación seleccionada y se justificará su elección mediante el
balance global de puntuaciones y los factores que expliquen su ventaja.

La alternativa que haya alcanzado la calificación más alta deberá quedar
claramente destacada, indicando su puntuación y su posición respecto a las demás.
La conclusión conectará el resultado numérico con la aptitud técnica y operativa
del emplazamiento y conservará las condiciones o limitaciones documentadas.

Si la mayor puntuación y la selección no coincidieran por una condición de
admisibilidad, esa circunstancia deberá explicarse expresamente. Los intervalos
de puntuación se conservarán cuando existan; no se sustituirán por valores
puntuales inventados para presentar una clasificación concluyente.

## Criterio de cierre editorial

La redacción incorporada permite seguir, sin saltos, la relación entre el
objetivo, el método aplicado, cada criterio, las notas de la matriz, el análisis
de las localizaciones y la elección final. Los títulos mantendrán una jerarquía
coherente dentro de Metodología, con los niveles necesarios para dar entidad
propia a cada criterio, a cada alternativa y a sus sub-subsecciones temáticas.
