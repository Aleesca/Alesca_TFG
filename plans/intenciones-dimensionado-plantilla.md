# Intenciones para dimensionar la plantilla de la simulación dinámica

Antes de cerrar las reglas definitivas de comparación y de evaluar cambios de
capacidad o distribución en planta, es necesario investigar cómo determinar los
operarios, fijar qué requisitos mínimos hacen falta para plantear ese cálculo y,
si los datos actuales lo permiten, ejecutar los cálculos necesarios y presentar
una plantilla formal de entrada para la simulación de eventos discretos. Sin
esa dotación, el modelo no puede representar concurrencia entre máquinas, colas
de atención manual, esperas de mantenimiento ni necesidad de medios de
transporte interno.

## Frontera del estudio

Este plan se centra en la **plantilla operativa que entra como recurso o
restricción en la simulación dinámica**:

- Operarios directos de producción (carga/descarga, atención en puestos,
  desbarbado, lavado, control y preparación de lotes).
- Técnicos de mantenimiento (`mantenedores` en el motor estocástico).
- Operarios y medios de manutención interna (`medios` de transporte entre
  recepción, líneas, buffers y expedición).

Queda fuera del motor dinámico el resto de la plantilla de la planta
(ingeniería, administración, dirección, recepción de visitas, limpieza o
servicios generales). Sus efectivos no generan eventos en la simulación de
mecanizado, pero su definición separada sigue siendo necesaria para dimensionar
oficinas, vestuarios y áreas sociales en la [distribución en planta](../docs/distribucion-planta.md).

## Huecos actuales identificados

En la documentación y los registros vigentes constan estas carencias respecto
al personal:

1. **Culata (`tiempos-ruta-estudio.json`):** registra tiempos de proceso,
   auxiliares y preparación, pero no separa la atención manual del ciclo
   automático ni define solapes entre máquinas. Como advierte la
   [distribución en planta](../docs/distribucion-planta.md), `auxiliares_s` no
   permite calcular carga de operario ni atención simultánea.
2. **Tapa de culata (`balance-tapa.json`):** recoge `324,0 s/pieza` manuales
   en el centro (Escenario 0; `144,0 s` en Escenario 1), tiempos manuales en
   recepción y operaciones finales, y una fracción manual utilizable de `0,85`,
   pero no fija asignación multimáquina ni plantilla por turno.
3. **Cigüeñal (`ruta-tiempos-ciguenal.json`):** suma `429,0 s/entrada` en
   `operario_s` (`OP-10..OP-140`), sin intervalos de atención simultánea ni
   reglas de reparto entre puestos.
4. **Concurrencia y puestos compartidos:** en bancos y controles, «unidades»
   designa puestos equivalentes y no número de personas; tampoco está resuelta
   la dotación compartida de laboratorio/metrología ni la compatibilidad de
   recepción entre familias.
5. **Mantenimiento y manutención:** [escenarios.py](../scripts/simulacion_estocastica/escenarios.py)
   y [motor.py](../scripts/simulacion_estocastica/motor.py) contemplan
   `mantenedores` (por defecto `1`) y `medios` (`None`), pero no modelan
   operarios de producción ni disponen aún de parámetros trazables de fallo y
   transporte para dimensionar esas dotaciones.
6. **Turnos frente a nómina:** la apertura de estudio es de `5.640 h/año` (tres
   turnos nominales de 8 h), distinta de la jornada anual individual por
   convenio; es necesario distinguir la **dotación simultánea por turno** (dato
   de entrada a la simulación) de la **plantilla total en nómina**.

## Pasos previstos

1. **Investigar la metodología y los requisitos para determinar operarios:**
   documentar con fuentes técnicas qué método corresponde al dimensionado de
   plantillas en líneas de mecanizado y control (diagrama hombre–máquina,
   separación entre tiempo manual interno/externo y ciclo automático
   desatendido, acoplamiento multimáquina, suplementos de trabajo y régimen de
   turnos), identificando qué requisitos mínimos son indispensables antes de
   calcular y cuáles faltan en los datos actuales.
2. **Delimitar roles y frontera respecto al motor dinámico:** clasificar
   explícitamente qué puestos humanos intervienen en el flujo discreto (por
   familia, compartidos, mantenimiento y manutención) y qué puestos pertenecen
   solo al dimensionado espacial y organizativo general de la planta.
3. **Evaluar suficiencia de datos y completar el desglose hombre–máquina:**
   comprobar por familia (culata, tapa y cigüeñal) qué parte puede calcularse
   con los registros ya disponibles en el repositorio y dónde faltan entradas
   (atención manual en culata, solapes, mantenimiento o transporte),
   identificando fuente, derivación o supuesto explícito si se adopta alguno.
4. **Ejecutar los cálculos y presentar una plantilla formal (si es viable):**
   calcular la dotación simultánea por turno (operarios directos,
   `mantenedores` y `medios`) y su equivalencia en plantilla total de nómina
   para la apertura de `5.640 h/año`, presentando una propuesta formal de
   plantilla o dejando explícito qué bloques quedan bloqueados por falta de
   datos verificables.
5. **Definir la integración en el simulador:** especificar qué extensión
   requiere [motor.py](../scripts/simulacion_estocastica/motor.py) para
   incorporar la atención directa de operarios y comprobar en ventana
   controlada cuándo la plantilla pasa a ser cuello de botella frente al
   parque de máquinas.

## Resultado esperado

Un informe trazable con la investigación de requisitos para determinar
operarios, los cálculos reproducibles ejecutables con los datos disponibles y
una **plantilla formal** (dotación simultánea por turno y equivalencia total)
para la simulación dinámica, señalando sin inventar cifras cualquier hueco que
impida cerrar algún puesto antes de reabrir la comparación de capacidad y
distribución.

## Referencias

- [Criterio inicial de modelado y evaluación](../docs/criterio-inicial-modelado-evaluacion.md)
- [Distribución en planta](../docs/distribucion-planta.md)
- [Rutas de fabricación](../docs/rutas-fabricacion.md)
- [Escenarios estocásticos](../scripts/simulacion_estocastica/escenarios.py) y
  [motor estocástico](../scripts/simulacion_estocastica/motor.py)
