# Intenciones para cerrar la fabricación de la culata

## Objetivo y alcance

Completar una definición académica trazable del mecanizado y control de la
culata que permita estimar tiempos, recursos y espacio para el emplazamiento.
La base es el cuerpo recibido fundido y tratado por el proveedor; no se
incluye instalar asientos, guías, válvulas, levas, tapa ni colector. La tapa
tiene una ruta propia y queda fuera de este encargo. Mantener las decisiones y
límites de [rutas de fabricación](../docs/rutas-fabricacion.md) y del
[diseño de estudio](../docs/diseno-fabricacion-estudio.md).

El cierre será preliminar: una definición nominal o un cálculo no acreditan
la conformidad de piezas físicas ni la capacidad de una instalación real.
No modificar la memoria salvo encargo expreso.

## Trabajo pendiente

1. **Revisar la ruta completa.** Relacionar recepción, referencias, superficies,
   alojamientos, taladros, desbarbado, lavado, control y salida con sus
   posicionados, precedencias y criterios de aceptación. Identificar qué está
   resuelto, qué es hipótesis y qué falta, sin duplicar funciones integradas.
2. **Resolver los puntos que condicionan el proceso.** Revisar la alternativa
   desarrollada para los laterales, incluidos CNC y EDM, sus accesos, amarres,
   parámetros y tiempos pendientes. Completar las comprobaciones necesarias
   de cargas, rigidez, deformación y transferencia de referencias para los
   montajes de estudio. Determinar qué puede cerrarse por cálculo y qué queda
   condicionado a ensayos o datos de proveedor, sin presentar como ejecutada
   una validación pendiente.
3. **Definir tiempos por operación.** Completar el corte y distinguir recorridos,
   cambios de herramienta, posicionados, manipulación, control y preparación.
   Separar residencia de pieza, ocupación de recurso y preparación por lote;
   justificar solapes y no sumar alternativas entre sí. Conservar intervalos
   o parámetros cuando falten entradas, sin inventar ciclos ni convertir los
   subtotales existentes en tiempos completos.
4. **Definir recursos y capacidad preliminar.** Asignar cada función a un tipo
   de máquina o recurso compatible con pieza, amarre, herramientas y proceso;
   contrastar las referencias disponibles antes de seleccionar una
   configuración. Con el escenario y calendario vigentes, calcular la carga
   y la dotación por operación con hipótesis explícitas de disponibilidad y
   salida buena. Distinguir máquinas secuenciales de recursos paralelos y
   señalar cualquier decisión o dato que impida el balance.
5. **Preparar el encaje en planta.** Representar el flujo y estimar las huellas
   instaladas, automatización, acceso y mantenimiento, esperas, control y
   servicios. Separar superficies de máquina y zonas compartidas; no contar
   dos veces pasillos, buffers o funciones integradas. Trasladar al programa
   de emplazamiento las necesidades justificadas y sus incertidumbres.

Consultar al usuario si buscar fuentes que ratifiquen las decisiones
operativas en el momento de adoptarlas. Registrar fuentes y condiciones en los
archivos dueños, no en una bitácora de ejecución.

## Criterio de cierre

La tarea queda lista para alimentar el emplazamiento cuando exista una ruta
coherente de principio a fin, con tiempos y dotación preliminares por recurso,
flujo y necesidades espaciales trazables. Cada resultado debe indicar sus
hipótesis, límites y pendientes que puedan cambiar la capacidad o la superficie.
Si un dato no puede obtenerse, conservar el hueco y su consecuencia; no cerrar
por una cifra supuesta sin identificarla. Actualizar los documentos y resultados
propietarios a medida que se resuelva el trabajo y retirar este plan cuando ya
no tenga pendientes.
