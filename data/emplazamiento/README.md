# Entradas de emplazamiento

Los registros `.json` citados son identificadores del
[almacén SQLite](../../docs/almacen-datos.md); no son archivos de esta carpeta.
Los comandos de cálculo conservan esos identificadores como argumentos y
guardan sus resultados en la base. Consultar según la [guía](../../docs/busqueda-contexto.md).

Las cuatro alternativas U-45-COM y sus evidencias se consultan en
`data/emplazamiento/identificacion-inmuebles.json`. La comparación de quince
criterios está en `data/emplazamiento/comparacion-criterios.json` y el estado de
la elección en `data/emplazamiento/seleccion.json`. La
[definición del emplazamiento](../../docs/definicion-emplazamiento.md#cuatro-alternativas-de-implantación-u-45-com)
identifica las fincas y resume la evidencia de cada una.

## Archivos en disco

Para consultar registros de SQLite sin abrir archivos completos, usa el
[lector de JSON](../../specs/SPEC-003-consulta-selectiva-json.md).

- `geometria/`: contiene los seis contornos GML INSPIRE de las cuatro
  alternativas vigentes (`escuzar-citai-3242103vg3034s.gml`,
  `tarancon-i12.gml`, `badajoz-li-8.gml`, `badajoz-li-8a.gml`,
  `albacete-romica-18.gml` y `albacete-romica-19.gml`).
- `capturas/` contiene vistas de Catastro y Google Earth de las cuatro
  candidaturas. Las consultas y las fechas de imagen disponibles se registran
  en `identificacion-inmuebles.json`. Las dos agrupaciones aparecen completas
  en Catastro, con uno de sus lotes resaltado.
- `humedad-era5-1991-2020.json.gz` conserva las cuatro series diarias ERA5 de
  humedad relativa media, la consulta y las coordenadas propias de cada finca.
- `calendario-candidaturas-2025.json` documenta los festivos de los municipios
  activos. El resultado `resultados/calendario-candidaturas-2025.json` contrasta
  el cierre base, la reapertura y la apertura nominal usando el mismo programa.
  `resultados/cadencia-candidaturas-2025.json` da las cadencias nominales por
  finca y alimenta los contrastes preliminares de producción y almacenamiento.
- `mis_valoraciones.md` conserva las prioridades directas del autor. Los pesos
  normalizados para las rúbricas actuales están en `criterios-usuario.json`.
  `entradas-ahp.xlsx` y `juicios-ahp.json` conservan antecedentes de ponderación.
- [Plano AutoTURN de I-12](resultados/tarancon-autoturn-piloto.dwg) reúne el
  contorno catastral en metros, los cuatro muelles, las cuatro esperas, el patio
  de 49 m y los seis barridos de salida. La lámina `A3_BARRIDOS_3_ESCENARIOS`
  identifica los vehículos y sus trayectorias. El [GML de I-12](geometria/tarancon-i12.gml)
  conserva el contorno catastral original. Las cotas y el alcance de los ensayos
  están en [distribución en planta](../../docs/distribucion-planta.md#jornada-punta-del-frente-oeste-u-45-com).

## Reproducción

Los registros estructurados están en SQLite y sus rutas `.json` son
identificadores lógicos. Desde la raíz, ejecuta los productores necesarios:

```bash
bash scripts/uv.sh run --locked --group geometria python scripts/emplazamiento/calcular_encajes_finalistas.py
bash scripts/uv.sh run --locked --group geometria python scripts/emplazamiento/diagnosticar_maniobras_implantaciones.py
bash scripts/uv.sh run --locked python scripts/emplazamiento/calcular_indicadores_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/emplazamiento/actualizar_indicadores_reunion.py
bash scripts/uv.sh run --locked python scripts/emplazamiento/actualizar_precios_emplazamiento.py
bash scripts/uv.sh run --locked python scripts/emplazamiento/evaluar_comparacion_emplazamientos.py
bash scripts/uv.sh run --locked python scripts/emplazamiento/calcular_sensibilidad_ahp.py
bash scripts/uv.sh run --locked python scripts/fabricacion/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida data/emplazamiento/resultados/reserva-cierre.json
bash scripts/uv.sh run --locked python scripts/fabricacion/calcular_cadencia_objetivo.py data/emplazamiento/calendario-candidaturas-2025.json --salida data/emplazamiento/resultados/cadencia-candidaturas-2025.json
bash scripts/uv.sh run --locked python scripts/fabricacion/calcular_escenarios_produccion.py
```

Para reproducir el DXF del cribado de salidas previo al contraste AutoTURN,
indica un nombre de salida que aún no exista:

```powershell
.\scripts\uv.ps1 run --locked --group geometria python scripts/emplazamiento/exportar_base_cad_tarancon.py tarancon-autoturn-copia.dxf
```
