# Datos y fuentes de fabricación

Los registros `.json` citados son identificadores del
[almacén SQLite](../../docs/almacen-datos.md); no son archivos de esta carpeta.
Consultar con Python según la [guía](../../docs/busqueda-contexto.md).

Los criterios de la fase están en el [contexto de fabricación](../../docs/diseno-fabricacion-estudio.md#método-de-definición-y-comprobación)
y las operaciones en las [rutas](../../docs/rutas-fabricacion.md).
Los diseños nativos y STEP se eligen desde [CAD](../cad/README.md).

| Registro dueño | Contenido |
| --- | --- |
| `estudio-fabricacion.json`, `suministro-preformas.json` y `radios-culata.json` | Hipótesis y requisitos nominales de diseño, recepción y radios. |
| `mediciones-cad-operaciones-fusion.json` | Mediciones de operaciones. `prenucleos` reúne las cuatro lecturas y el criterio de consulta de la guía de escape; `tapa` reúne importación, lectura STEP y alineación. Cada lectura conserva su fecha, cuerpo, método y límites. |
| `acceso-cajas.json` | Envolventes nominales de las cajas. `consulta_inicial` y `dictamen_catalogo` conservan los antecedentes necesarios para interpretar la comparación; no acreditan una operación liberada. |
| `comprobacion-conductos.json` | Caracterización de conductos y `dictamen_discreto`. Los registros de lazos y salidas contienen las mediciones que sustentan ese dictamen. |
| `rigidez-amarres.json`, `deformacion-util-cul-02.json` y `casos-comprobacion-amarres.json` | Entradas y alcance de las comprobaciones mecánicas. |
| `perfilador-cajas.json`, `seleccion-herramientas-cajas.json` y registros de equilibrado y procesos posteriores | Definiciones y resultados de estudio de esas soluciones; sus estados no equivalen a cualificación física. |
| `fuentes/` | Bibliografía, catálogos, normas y pasajes usados en fabricación, agrupados por tema. La guía FIA de forja tiene una sola copia en `preformas-fabricabilidad/`. |

Para leer una parte sin volcar el registro completo, desde la raíz:

```powershell
.\scripts\uv.ps1 run --locked python scripts/buscar_contexto.py --leer Data/fabricacion/mediciones-cad-operaciones-fusion.json --pointer /prenucleos/guia_escape
```

Las referencias `archivo.json#/ruta` identifican un subárbol mediante JSON
Pointer. El lector `consultar_json.py` mantiene su catálogo de emplazamiento;
para estos registros se usa la consulta Python por puntero, como arriba.
Las huellas y las revisiones de una medición son históricas: una reorganización
de sus registros no es otra medición ni acredita la vigencia geométrica de una
revisión posterior. Los resultados mecánicos y sus límites se consultan en
[rigidez de amarres](../../docs/diseno-fabricacion-estudio.md#estado-de-las-comprobaciones-de-rigidez), junto con las entradas,
los resultados y los comandos de reproducción de cada modelo.
