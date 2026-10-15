---
name: crear-commits-pequenos
description: Úsala cuando el usuario pida preparar, dividir, organizar, hacer o revisar commits en este repositorio.
---

Parte en unidades pequeñas: una intención por commit. El cambio va con las pruebas o la documentación que necesita para entenderse.

Asuntos en inglés, Conventional Commits, como el historial: `type(scope): imperative description`, minúsculas, sin punto final. Tipos vistos: `feat`, `docs`, `test`, `build`, `style`, `chore`, `data`. Si no cabe, otro tipo de Conventional Commits en el mismo molde.

Cuerpo breve en inglés. Dice qué entra en el commit y el límite: qué no cambia, qué no selecciona o qué no certifica.

```text
chore(emplazamiento): record auxiliary-equipment screening

Record the preliminary screening of auxiliary equipment against the final component bodies. The screening does not select process equipment.
```
