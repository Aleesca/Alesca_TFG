---
name: crear-commits-pequenos
description: Revisar cambios Git, dividirlos en unidades funcionales pequeñas y crear commits coherentes con la convención del repositorio. Usar cuando el usuario pida preparar, dividir, organizar, realizar o revisar commits en este repositorio.
---

# Crear commits pequenos

## Regla principal

Crear commits solo cuando el usuario lo solicite explicitamente. Hacer que cada commit represente una unica unidad funcional completa y revisable. La coherencia con las indicaciones del usuario y con el historial del repositorio prevalece sobre las preferencias de estilo predeterminadas.

Leer [estilo-commits.md](references/estilo-commits.md) antes de crear los commits.

Antes de preparar el primer commit, presentar la agrupación propuesta y sus
asuntos para que el usuario pueda revisarlos. Crear los commits después de su
aprobación; una autorización para implementar de forma autónoma no elimina esta
revisión específica de la historia Git.

## Preparar la division

1. Leer las instrucciones `AGENTS.md` aplicables.
2. Inspeccionar `git status`, `git diff`, `git diff --staged` y el historial reciente para identificar su convención de mensajes.
3. Identificar cambios ajenos o no relacionados y dejarlos intactos.
4. Dividir por intencion funcional, no solo por tipo de archivo.
5. Mantener juntos una modificacion y sus pruebas o documentacion necesaria.
6. Separar cambios independientes aunque se hayan realizado al mismo tiempo.
7. No forzar una division que deje el repositorio roto o haga incomprensible un commit.

## Preparar cada commit

- Seleccionar rutas o hunks concretos; evitar `git add .` cuando existan cambios no relacionados.
- Revisar el diff staged antes de confirmar.
- Ejecutar las verificaciones focales apropiadas para esa unidad.
- Comprobar que no se incluyen secretos, caches, artefactos generados ni resultados accidentales.
- Mantener el idioma, el formato, los prefijos, los ámbitos y el tono de la
  convención vigente en el repositorio, salvo indicación expresa del usuario.
- Si el historial no muestra una convención clara, usar como alternativa un
  asunto en español, sencillo, expresivo, sin prefijo y sin punto final.

## Archivos no textuales

Agrupar PDF, DOCX, imágenes, datasets y otros archivos no textuales por su
relación funcional con el cambio. Pueden compartir commit con sus fuentes,
configuración o documentación cuando formen una unidad revisable. Separarlos
cuando sean un resultado independiente o cuando la división facilite de forma
clara la revisión.

## Finalizar

1. Crear un commit por unidad funcional.
2. Revisar el commit creado con `git show --stat --oneline HEAD`.
3. Repetir para las unidades restantes solicitadas.
4. Informar de los hashes, asuntos, verificaciones y cambios que hayan quedado sin incluir.
