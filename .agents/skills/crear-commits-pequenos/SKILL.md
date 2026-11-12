---
name: crear-commits-pequenos
description: Úsala cuando el usuario pida preparar, dividir, organizar, hacer o revisar commits en este repositorio.
---

Parte por decisiones: una intención por commit. Esa intención reúne el cálculo, el resultado y la documentación que hacen falta para entenderla. El corte siguiente empieza en otra decisión. No fuerces un corte que deje el repositorio roto o el commit incomprensible.

Antes de cerrar una decisión, comprueba sus efectos en los datos, resultados y documentos relacionados e incorpora las actualizaciones necesarias en la misma unidad. Si alguna consecuencia no puede resolverse todavía, deja señalado su estado pendiente y evita presentar como vigente un resultado contradictorio. Una decisión posterior puede sustituir otra anterior: conserva esa evolución en el historial.

PDF, imágenes y datasets van con la unidad funcional a la que pertenecen. Sepáralos si son un resultado que se revisa aparte de la herramienta.

Asuntos siempre en inglés, formato Conventional Commits, como el historial previo: `type(scope): imperative description`, minúsculas, sin punto final. Tipos vistos: `feat`, `docs`, `test`, `build`, `style`, `chore`, `data`, `fix`, `refactor`, `perf`. Si no cabe, otro tipo de Conventional Commits en el mismo molde. No escribas asuntos en español aunque el encargo o los archivos estén en español.

Cuerpo obligatorio y breve en inglés (nunca commits de una sola línea sin descripción). Dice qué entra en el commit y el límite: qué no cambia, qué no selecciona o qué no certifica.

```text
chore(emplazamiento): record auxiliary-equipment screening

Record the preliminary screening of auxiliary equipment against the final component bodies. The screening does not select process equipment.
```

Al informar, di el commit y la decisión que guarda. No repitas avisos de `commit-graph` o `packed-refs` si el commit está creado. No enumeres en cada fase los archivos ajenos que siguen fuera. Menciónalos solo si el encargo trata de ellos o si un archivo nuevo quedó fuera por error.

No fuerces commits de trabajo incompleto ni hagas `push` salvo que se solicite.
