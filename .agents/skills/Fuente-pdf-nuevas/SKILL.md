---
name: Fuentes-pdf-nuevas
description: Al introducir nuevas fuentes en formato .pdf 
---


Para fuentes PDF nuevas, usa `scripts/fuentes.ps1 anadir` (o
`bash scripts/fuentes.sh anadir`) con título, procedencia y cuaderno. El
[gestor de fuentes externas](../../../docs/gestion-fuentes.md) archiva el original fuera
del repositorio y mantiene `data/fuentes/catalogo.json`. Usa `--sincronizar`
para enviarlo a NotebookLM. No añadas PDF nuevos en `data/` ni migres los ya
versionados como parte de una incorporación. Las revisiones se declaran con
`--sustituye`; consulta mediante el gestor para excluir las sustituidas.
