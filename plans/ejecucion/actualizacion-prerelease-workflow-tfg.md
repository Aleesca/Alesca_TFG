# Ejecución: actualización de la prerelease del workflow del TFG

## Autorización y alcance

- **Orden autorizada:** mensaje del usuario en este chat del 2026-10-03:
  «[@GitHub], actualizar versión de la pre-realase del workflow del trabajo del
  tfg con los nuevos cambios introducidos respecto a la anterior versión».
- **Acuerdo en chat:** revisar la versión anterior y los cambios posteriores;
  preparar una nueva prerelease con notas exclusivamente del workflow;
  publicarla y verificar su etiqueta, revisión y condición de prerelease.
  Se conserva la versión anterior como antecedente.
- **Precisión autorizada:** segundo mensaje del usuario del 2026-10-03:
  «no los commits de la memoria no solo a nivel de workflow no los 14 commits».
  Las notas se limitan al sistema de trabajo; no enumeran los 14 commits ni
  describen avances de capítulos, bibliografía, figuras concretas o datos CAD.
- **Ámbito:** publicación de los cambios existentes del sistema de trabajo del
  TFG. La petición no modifica su metodología, planes cerrados ni requisitos.
- **Plan:** acuerdo en chat identificado por la orden anterior; no existe un
  archivo de plan que requiera comprobación SHA-256.
- **Estado:** completada; prerelease publicada y verificada el 2026-10-03.
- **Versión publicada:** `v0.2.0`.

## Referencias y comprobaciones iniciales

Git estaba limpio en `main`, con `HEAD` y `origin/main` en
`62d3e4662d65df0d01258814db9e7bf07310653a`. La etiqueta local anterior `v0.1.0`
apunta a `2e5ebaddaa5ad81aa580d9ad4c3cf04dcb0ea72e`. El remoto configurado es
[Aleesca/Alesca_TFG](https://github.com/Aleesca/Alesca_TFG).

No existe `.github/workflows/` en esta revisión. El workflow que se actualiza es
el sistema de trabajo del proyecto descrito en el [README](../../README.md),
el [gobierno raíz](../../AGENTS.md) y el
[flujo editorial de la memoria](../../TFG_Memoria/README.md).

Se han revisado el historial, los archivos afectados y sus diferencias desde
`v0.1.0`, junto con los documentos propietarios citados en las notas. La selección
editorial incluye reglas e instrumentos reutilizables del workflow; excluye
los cambios de contenido de la memoria y del caso técnico.

## Incidencias

- La primera preparación describía también los avances académicos y CAD y
  citaba el total de commits. El usuario precisó el alcance antes de publicar;
  se revisan las notas para recoger exclusivamente el workflow.
- El conector GitHub devuelve `404 Not Found` al consultar el repositorio y sus
  releases. La lista de repositorios accesibles para `Aleesca` está vacía.
- El terminal carece de `gh` y de autenticación Git utilizable; la consulta del
  remoto no puede leer el usuario. El navegador integrado muestra la página
  404 de GitHub sin sesión iniciada. Se solicita al usuario iniciar sesión o
  habilitar el repositorio en el conector. La incidencia se resuelve al iniciar
  sesión el usuario en el navegador integrado; la publicación se realiza allí.
- La comprobación del diff histórico señala espacios finales en los bloques
  Markdown de directrices incorporadas literalmente. Son cambios ya versionados;
  se conservan dentro del alcance de esta publicación.

## Publicación y notas

Se publica [Actualización del workflow del TFG — v0.2.0](https://github.com/Aleesca/Alesca_TFG/releases/tag/v0.2.0),
con la etiqueta `v0.2.0` vinculada al commit
`62d3e4662d65df0d01258814db9e7bf07310653a` y la condición **Pre-release**.
La prerelease anterior, «Preparación inicial del workflow del TFG», queda
conservada en `v0.1.0`.

Las notas publicadas son propietarias de la descripción de esta versión y se
consultan en el enlace anterior. Recogen cuatro cambios del workflow:

- separación de planificación e implementación y seguimiento externo;
- consulta del contexto por ámbito y retirada de `ESTADO.md`;
- pautas de continuidad, claridad y distribución de las directrices de redacción;
- convenciones reutilizables para atribuciones y fichas de figuras y tablas.

No se utiliza la generación automática de notas ni se enumera el historial
completo de commits. No se describen avances de capítulos, bibliografía o datos
CAD. La etiqueta identifica una revisión del repositorio completo; la selección
de las notas se limita al workflow autorizado.

## Verificación y cierre

- La prerelease anterior se consulta en GitHub: `v0.1.0`, condición Pre-release
  y commit `2e5ebaddaa5ad81aa580d9ad4c3cf04dcb0ea72e`.
- El selector remoto de commits confirma `62d3e46`, «docs(governance): separate
  planning from implementation». La etiqueta nueva estaba disponible y se
  selecciona esa revisión concreta para publicarla.
- La página publicada muestra el título, la etiqueta `v0.2.0`, el indicador
  **Pre-release**, el enlace al SHA completo y las cuatro notas acordadas.
- Se inspecciona la captura de la página publicada y se conserva como
  [evidencia visual](/home/alesca/.codex/visualizations/2026/10/02/01a0feaa-3c0a-7202-87ed-520c10a5e147/prerelease-workflow-v0.2.0.jpg).
- El único archivo local añadido por esta tarea es este registro de ejecución;
  permanece sin commit. No hay cambios en planes cerrados, specs, capítulos,
  datos o skills y `HEAD` conserva la revisión inicial.
- Se revisa íntegro este registro y se comprueban sus enlaces locales y espacios
  finales. La comprobación del diff local no produce errores.

La publicación queda completada, sin pendientes de ejecución.
