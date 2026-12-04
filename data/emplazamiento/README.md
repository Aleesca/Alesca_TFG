# Entradas de emplazamiento

Los registros `.json` citados son identificadores del
[almacén SQLite](../../docs/almacen-datos.md); no son archivos de esta carpeta.
Los comandos de cálculo conservan esos identificadores como argumentos y
guardan sus resultados en la base. Consultar según la [guía](../../docs/busqueda-contexto.md).

La elección está abierta en estado `en_revision` (`data/emplazamiento/seleccion.json`),
con las **cuatro alternativas elegidas** sobre `U-45-COM` (Escúzar CITAI SUBS-IT 29,
Tarancón Senda de los Pastores I-12, Badajoz P.I.R. L.I.-8 y L.I.-8A, y Albacete
Romica Avda. Finlandia 54–56) recogidas en
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com)
y pendientes de alta y evaluación en SQLite conforme a
[SPEC-001](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md).

## Archivos en disco

Para consultar registros de SQLite sin abrir archivos completos, usa el
[lector de JSON](../../specs/SPEC-003-consulta-selectiva-json.md).

- `geometria/`: contiene los seis contornos GML INSPIRE de las cuatro
  alternativas vigentes (`escuzar-citai-3242103vg3034s.gml`,
  `tarancon-i12.gml`, `badajoz-li-8.gml`, `badajoz-li-8a.gml`,
  `albacete-romica-18.gml` y `albacete-romica-19.gml`).
- `capturas/`: conserva las vistas catastrales y satelitales de las parcelas
  activas (actualmente `tarancon-i12-catastro.png` y `tarancon-i12-earth.png`;
  pendientes Escúzar, Badajoz y Albacete).
- `humedad-era5-1991-2020.json.gz`: serie ERA5 pendiente de regenerar para las
  coordenadas de las cuatro alternativas activas (se conserva el archivo por
  dependencia de los scripts de indicadores hasta su sustitución).
- `mis_valoraciones.md` y `entradas-ahp.xlsx`: antecedentes auxiliares de
  prioridades directas y del modelo previo de diez indicadores, conservados por
  dependencia de pruebas unitarias; los pesos vigentes se gobiernan desde
  `juicios-ahp.json` (33 juicios AHP ratificados el 25-10-2026).

## Reproducción

Los registros estructurados están en SQLite; sus rutas `.json` son
identificadores lógicos. Desde la raíz, ejecuta los productores necesarios tras
cargar las entradas de las cuatro alternativas:

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/calcular_encajes_finalistas.py
bash scripts/uv.sh run --locked --group geometria python scripts/diagnosticar_maniobras_implantaciones.py
bash scripts/uv.sh run --locked python scripts/calcular_ahp_criterios.py
bash scripts/uv.sh run --locked python scripts/calcular_indicadores_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/actualizar_indicadores_reunion.py
bash scripts/uv.sh run --locked python scripts/actualizar_precios_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/evaluar_comparacion_emplazamientos.py
bash scripts/uv.sh run --locked python scripts/calcular_sensibilidad_ahp.py
bash scripts/uv.sh run --locked python scripts/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida data/emplazamiento/resultados/reserva-cierre.json
bash scripts/uv.sh run --locked python scripts/calcular_cadencia_objetivo.py data/emplazamiento/calendario-2025.json --salida data/emplazamiento/resultados/cadencia-objetivo.json
bash scripts/uv.sh run --locked python scripts/calcular_escenarios_produccion.py
```
