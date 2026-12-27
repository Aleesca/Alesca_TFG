# Materiales del TFG

Los materiales se agrupan por ámbito:

- [Emplazamiento](emplazamiento/README.md): alternativas, geometría, fuentes y resultados de ubicación.
- [Fabricación](fabricacion/README.md): procesos, piezas, útiles y sus fuentes.
- `definicion-piezas/resultados/`: archivos generados para las piezas.
- `distribucion-planta/`: fuentes y esquemas de la organización espacial.
- [CAD](cad/README.md): modelos compartidos de las piezas y útiles.
- [Maquinaria 3D](maquinaria-3d/README.md) agrupa los modelos de las máquinas y sus planos por fabricante y referencia.
- `almacen/`: copia portable de los datos consultables mediante SQLite.

Cuando un ámbito tiene archivos generados, estos se encuentran en su subcarpeta
`resultados/`. Los registros estructurados están en SQLite: las antiguas rutas
con extensión `.json` son identificadores, no archivos. La
[guía de consulta](../docs/busqueda-contexto.md) explica cómo buscar un dato y
ampliar su contexto sin abrir documentos completos.
