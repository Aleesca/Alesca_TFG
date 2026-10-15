# Gobierno del repositorio

## Propósito y ámbito

Este documento establece los criterios operativos para trabajar en el repositorio. Su objetivo es mantener un entorno de trabajo ligero y ordenado, facilitar la colaboración continua y asegurar que la implementación, las pruebas y la memoria del proyecto se desarrollen de manera coherente y verificable.

## Jerarquía documental

La prioridad de las directrices sigue este orden:

1. Instrucciones externas de mayor autoridad aplicables a la tarea.
2. El `AGENTS.md` más cercano al archivo o directorio afectado.
3. Este `AGENTS.md` raíz.
4. La especificación técnica vigente en `specs/` correspondiente a la capacidad afectada.
5. La documentación general del repositorio.

Ante discrepancias entre documentos del mismo nivel, se solicita aclaración al usuario antes de proceder.

## Principios operativos fundamentales

### 1. Alcance estricto y mínima intervención
Cada intervención se circunscribe estrictamente a los archivos, módulos y objetivos solicitados de manera explícita por el usuario. El resto del espacio de trabajo permanece inalterado. Se prescinde de refactorizaciones preventivas, tareas accesorias y creación de documentación no solicitada.

### 2. Planificación y ejecución directa
Los planes de trabajo residen en la carpeta `plans/`. Durante la implementación de cualquier plan, se prescinde por completo de carpetas de ejecución (`plans/ejecucion/`), bitácoras intermedias de seguimiento o comprobaciones de hash (SHA-256). El modelo se ciñe directamente a implementar lo solicitado sobre los entregables definitivos (código, pruebas o memoria), sin añadir subcarpetas burocráticas de estado ni tareas accesorias de control.

### 3. Nomenclatura funcional y control temporal mediante Git
Los archivos, carpetas y artefactos emplean nombres funcionales y semánticos estables. La dimensión cronológica e histórica del proyecto corresponde íntegramente al historial de commits de Git. Se omiten prefijos numéricos de fecha (como `AAAA-MM-DD`), marcas temporales en nombres de directorios y encabezados de fecha en documentos operativos.

### 4. Especificaciones técnicas compactas y vivas
El directorio `specs/` contiene la definición concisa del comportamiento y requisitos vigentes de las capacidades del sistema. Las especificaciones se mantienen actualizadas con el estado funcional real, omitiendo bitácoras de cambios, tablas de control de versiones o metadatos administrativos.

### 5. Continuidad incremental
Las modificaciones parten del estado existente en el repositorio y se aplican de forma incremental, preservando el trabajo previo y la coherencia funcional.

## Enrutamiento por dominio

La redacción de entregables se organiza según su propósito funcional:

- **Operativo:** directrices de gobierno, especificaciones técnicas, instrucciones y documentación operativa del repositorio. Corresponde a la skill `redactar-documentacion-proyecto`.
- **Académico:** texto destinado a la memoria del TFG (`TFG_Memoria/`), figuras, tablas, ecuaciones, bibliografía y registros de apoyo editorial y de fuentes. Corresponde a la skill `redactar-latex-academico`.

Cada tarea emplea la skill asignada a su dominio. Las solicitudes mixtas se desglosan en actuaciones diferenciadas según corresponda.

## Fases de trabajo: planificación e implementación

Las intervenciones diferencian la fase deliberativa de la fase ejecutiva:

1. **Planificación:** se analiza la solicitud, se exploran antecedentes en el repositorio y se acuerda con el usuario el alcance, los entregables y los criterios de aceptación a través del chat o en un plan dentro de `plans/` cuando la tarea lo justifique.
2. **Implementación:** la orden del usuario de implementar autoriza la ejecución de lo acordado. Durante la ejecución se realizan los cambios necesarios para cumplir el objetivo directamente en los archivos correspondientes, sin generar registros intermedios de seguimiento. Si surge un impedimento o un cambio relevante en el alcance convenido, se comunica el hallazgo al usuario y se acuerda el ajuste antes de continuar.

## Comunicación y respuestas en el chat

Las respuestas en el chat presentan de forma directa y concisa la información solicitada, las decisiones adoptadas o el resultado obtenido, estructurando los argumentos según el propósito técnico del mensaje.

## Entorno Python y dependencias

La gestión de dependencias y la ejecución del entorno se realiza con `uv` mediante `scripts/uv.ps1` en PowerShell o `bash scripts/uv.sh` en entornos Unix/Linux. Los comandos se ejecutan con `--locked` y la sincronización se realiza mediante `sync --locked`, manteniendo `uv.lock` como referencia compartida.

## Documentación del código Python

En los módulos y scripts de `src/` y `scripts/`, las funciones, clases y métodos incluyen docstrings en inglés bajo el estilo Google:
- Resumen en imperativo en una sola línea.
- Descripción del propósito funcional, contexto de uso y limitaciones.
- Secciones `Args`, `Returns` y `Raises` cuando correspondan según la firma y el contrato funcional.

Los módulos de pruebas en `tests/` y los artefactos de `results/` quedan exentos de esta obligación.
