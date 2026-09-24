# Criterios de redacción y decisiones pendientes

## Criterio narrativo

La memoria debe explicar qué problema se aborda, por qué es relevante, cómo se
representa, cómo se comprueba y qué evidencia permite responder a los objetivos.
Cada bloque preparará el siguiente y las decisiones metodológicas importantes se
justificarán con evidencia o bibliografía.

## Separación de contenidos

- Los conocimientos externos y alternativas de la literatura pertenecen al
  estado del arte.
- La caracterización, los supuestos y las elecciones propias pertenecen a
  metodología.
- Los resultados describen observaciones obtenidas; la discusión las interpreta.
- Las conclusiones responden a los objetivos sin introducir evidencia nueva.
- El trabajo futuro no se presentará como capacidad demostrada.

## Decisiones que deben justificarse

- frontera del sistema y nivel de detalle del modelo;
- procedencia, calidad y transformación de los datos;
- distribuciones y supuestos usados para representar variabilidad;
- reglas de colas, prioridades, lotes, transporte y disponibilidad;
- duración de ejecución, calentamiento, réplicas y semillas;
- verificación y validación del modelo;
- escenario base, factores y alternativas comparadas;
- indicadores y criterios usados para valorar capacidad y layout;
- tratamiento de incertidumbre, sensibilidad y limitaciones;
- procedencia de cada tabla, figura y resultado.

## Decisiones autorales pendientes

| ID | Decisión | Impacto | Estado |
|---|---|---|---|
| DEC-001 | Hipótesis o pregunta central verificable. | Objetivos, experimento y conclusiones. | Pendiente de decisión del usuario. |
| DEC-002 | Objetivos específicos y exclusiones. | Índice y criterios de aceptación académica. | Pendiente de decisión del usuario. |
| DEC-003 | Datos industriales disponibles y condiciones de uso. | Modelo, validación y reproducibilidad. | Disponibilidad pendiente; [criterio alternativo](../../docs/criterio-datos-caso.md) confirmado. |
| DEC-004 | Alternativas de capacidad y layout que se compararán. | Diseño experimental y resultados. | Pendiente. |
| DEC-005 | Herramienta y versión del simulador. | Metodología y reproducción. | Pendiente. |
| DEC-006 | Protocolo experimental y métricas definitivas. | Validez de resultados. | Pendiente. |

Las propuestas que pueden informar estas decisiones se consultarán por hito en
el [plan de organización](../../plans/organizacion-tfg-planta-motorizacion.md).

## Formato y terminología

- Se mantiene la clase `article` y la plantilla visual mientras cumplan los
  requisitos confirmados.
- Los términos se introducen primero en español; los acrónimos se definen en su
  primera aparición y se registran en el glosario.
- Los símbolos y unidades recurrentes se incorporan a su lista al introducirlos.
- Las referencias internas usarán etiquetas estables.
- Los fragmentos de código se limitarán a los que expliquen una decisión técnica
  relevante; el detalle reproducible se desplazará a los anejos.
