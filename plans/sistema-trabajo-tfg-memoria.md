# Plan: sistema de trabajo para `TFG_Memoria`

> Fuente: solicitud del usuario y README de referencia del proyecto
> `modelado-control-dron-v2-main`.

## Resumen

Implantar un flujo editorial modular y trazable para la memoria del TFG,
adaptado a un estudio experimental de simulación de eventos discretos. El
cambio completa el traslado de la plantilla a `TFG_Memoria/`, modulariza LaTeX
sin inventar contenido académico y crea instrucciones, registros editoriales y
plantillas reproducibles.

Este trabajo establece infraestructura documental y no crea `SPEC-001`.

## Decisiones arquitectónicas

- `main.tex` conserva metadatos y orden de ensamblado; el contenido vive en
  `sections/` y, cuando proceda, en `appendices/`.
- El PDF se organiza en introducción, estado del arte, metodología, resultados y
  discusión, y conclusiones.
- La metodología separa sistema productivo, modelo de simulación y diseño
  experimental.
- La unidad normal de redacción y revisión es la subsección.
- Las referencias, requisitos y resultados solo se incorporan después de
  verificarlos; los huecos quedan registrados como pendientes.
- Los anejos, la bibliografía y la lista de símbolos no se activan mientras
  estén vacíos.
- La compilación canónica usa `latexmk`.

## Fase 1: base y gobierno editorial

**Historia:** una persona o agente puede localizar reglas, estado y flujo antes
de editar.

- Completar el traslado de `TFG_Template/` a `TFG_Memoria/`.
- Crear el README y el `AGENTS.md` local, y enlazarlos desde la raíz.
- Actualizar los puntos de entrada afectados sin crear una spec funcional.

### Criterios de aceptación

- [x] La jerarquía de instrucciones es inequívoca.
- [x] Se prohíbe inventar evidencia, fuentes y requisitos.
- [x] Se define qué registros deben sincronizarse.

## Fase 2: memoria LaTeX modular

**Historia:** el autor puede trabajar sobre unidades acotadas sin manipular un
documento monolítico.

- Centralizar metadatos y extraer preliminares.
- Crear los módulos de los cinco bloques y los esqueletos de anejos.
- Retirar la referencia heredada y ampliar la exclusión de auxiliares.
- Alinear VS Code con la compilación canónica.

### Criterios de aceptación

- [x] `main.tex` muestra el orden completo del documento.
- [x] El contenido existente se conserva en el módulo correspondiente.
- [x] La estructura compila e inspecciona sin errores relevantes.

## Fase 3: trazabilidad editorial

**Historia:** una subsección puede planificarse, contrastarse, redactarse y
cerrarse con trazabilidad.

- Crear índice detallado, metodología de redacción y criterios comunes.
- Separar requisitos, fuentes, citas, figuras y referencias cruzadas.
- Implantar fichas `FIG-xxx` y exigir fuentes editables y procedencia.

### Criterios de aceptación

- [x] Cada registro tiene una responsabilidad y formato claros.
- [x] Los registros iniciales no contienen resultados inventados.
- [x] La plantilla visual cubre intención, fuentes y reproducción.

## Fase 4: integración y verificación

**Historia:** el sistema completo puede emplearse como punto de partida fiable.

- Compilar con `latexmk` y revisar avisos, referencias y PDF.
- Comprobar enlaces Markdown, rutas LaTeX y módulos activos.
- Revisar el diff y la detección de renombres.
- Dejar coherentes los documentos propietarios y sus enlaces.

### Criterios de aceptación

- [x] La compilación termina con código cero.
- [x] El PDF conserva el contenido válido y no incluye esqueletos vacíos.
- [x] Git no muestra auxiliares LaTeX ni pérdidas accidentales.

## Supuestos

- La documentación se redacta en español.
- El TFG se trata como estudio técnico experimental.
- La hipótesis, los objetivos y el protocolo requieren confirmación posterior.
- No se realizan commits sin petición expresa.
