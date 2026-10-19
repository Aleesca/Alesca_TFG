# Entradas de emplazamiento

La comparación está cerrada y el apartado ya está en la memoria. Esta carpeta
conserva las entradas de los cálculos y las copias locales que esos cálculos
citan. El contrato está en
[SPEC-001](../../specs/SPEC-001-evaluacion-emplazamientos-ahp.md) y
[SPEC-002](../../specs/SPEC-002-encaje-magaz.md). La elección aceptada está en
el [balance del apartado](../../TFG_Memoria/sections/emplazamiento/balance_decision.tex).

## Archivos

Los JSON, el libro `entradas-ahp.xlsx`, `mis_valoraciones.md` y
`recogida-datos-emplazamiento-lagunas.csv` son las entradas de los scripts.
`geometria/` guarda los GML catastrales del encaje de Magaz y de Reigosa.
`fuentes/magaz-ficha-icecyl.pdf` es la copia de la ficha que entra en la huella
del encaje. `capturas/` identifica las parcelas consultadas; las figuras de la
memoria están en `TFG_Memoria/Figuras/emplazamiento/`. La captura
`capturas/magaz-m2-agrupada-catastro.png` forma parte de la huella de
`scripts/calcular_encaje_magaz.py`. `autorizaciones/` son las copias locales
citadas desde `residuos-seguridad.json` y `red-logistica.json`.
`clima-era5-1991-2020.json.gz` alimenta el indicador climático.

## Reproducción

Desde la raíz:

```bash
bash scripts/uv.sh run --locked python scripts/evaluar_comparacion_emplazamientos.py
bash scripts/uv.sh run --locked python scripts/calcular_encaje_magaz.py
bash scripts/uv.sh run --locked python scripts/calcular_ponderaciones_emplazamiento.py data/emplazamiento/mis_valoraciones.md --salida results/emplazamiento/ponderaciones-directas.json --libro data/emplazamiento/entradas-ahp.xlsx --inmuebles data/emplazamiento/identificacion-inmuebles.json --comparacion results/emplazamiento/comparacion-directa.json
bash scripts/uv.sh run --locked python scripts/calcular_reserva_cierre.py data/emplazamiento/entregas-cliente-2025.json --salida results/emplazamiento/reserva-cierre.json
bash scripts/uv.sh run --locked python scripts/calcular_cadencia_objetivo.py data/emplazamiento/calendario-2025.json --salida results/emplazamiento/cadencia-objetivo.json
bash scripts/uv.sh run --locked python src/emplazamiento_ahp.py data/emplazamiento/entradas-ahp.xlsx --salida results/emplazamiento/nueva-ejecucion
```

La salida de `emplazamiento_ahp.py` reproduce el modelo anterior de diez indicadores. La elección vigente es la del balance de quince criterios. `nueva-ejecucion` tiene que ser una carpeta que todavía no exista.
