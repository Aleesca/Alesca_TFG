# Consultar datos mediante SQLite

Busca un dato de `data/` por nombre o código y lee el fragmento que contiene
sus unidades, condiciones y fuente. Las rutas `.json` son identificadores del
[almacén SQLite](almacen-datos.md).

Desde la raíz, en PowerShell:

```powershell
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py "CUL-01.1" --limite 5
.\scripts\uv.ps1 run --locked python scripts/infra/buscar_contexto.py --leer data/fabricacion/resultados/recuento-puestos.json --pointer /puestos/0
```

En Unix, usa `bash scripts/uv.sh run --locked python` con los mismos argumentos.

Cada coincidencia debe contener todas las palabras entre el valor y su
ubicación. Si la búsqueda queda vacía, prueba otro término o lee el registro
por su puntero. Si el extracto está recortado, usa `--leer` y el puntero
del registro que reúne el valor y sus condiciones.

La respuesta admite hasta 24.576 bytes en UTF-8. Si se supera el límite, concreta
`--pointer` o reduce `--limite` (de 1 a 30, con 10 por defecto).

Para comparar criterios o consultar evidencias por candidatura, usa las
[vistas de emplazamiento](../specs/SPEC-003-consulta-selectiva-json.md).
Para comprobar la integridad del almacén o la vigencia de `huellas_sha256` y
`fuentes_sha256`, usa `gestionar_datos.py` según [el almacén de datos](almacen-datos.md).
