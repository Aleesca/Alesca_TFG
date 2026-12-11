---
name: ramas-worktrees-pr
description: Úsala al crear o cambiar de rama, abrir un worktree, hacer push o redactar, abrir y actualizar una PR en GitHub.
---

- Una rama y una PR por entregable revisable; añade sus retoques a esa misma rama/PR mientras siga abierta.
- Secuencial: cambia de rama aquí. Paralelo: usa worktree (`t3_worktree_handoff` en T3 Code o `git worktree add`). Parte de `origin/main` actualizado o de la rama de la que dependa.
- La autorización para publicar un entregable (incluso dada al inicio) cubre abrir y actualizar su PR mientras siga abierta; sin ella, sigue en local. El usuario decide cuándo integrar.
- PR (`pull_request_create` en T3 Code): título y cuerpo aptos para squash según `crear-commits-pequenos`, centrados en intención e impacto, decisiones no evidentes, comprobaciones ejecutadas y límites (riesgos solo si aplican), sin relleno, emojis ni secciones vacías.
- Al fusionar con squash, no copies el mensaje predeterminado de GitHub. Se hará un resumen con lo que ha cambiado, que implica y cual es el resultado esperado.
