# Gestionar fuentes PDF

Los originales se guardan fuera de Git; el catálogo (`data/fuentes/catalogo.json`,
identificador del [almacén SQLite](almacen-datos.md))
conserva metadatos, huellas, revisiones e identificadores de NotebookLM.
Los PDF históricos y las fuentes previas de los cuadernos no se registran
retrospectivamente. La detección de duplicados cubre lo registrado en el catálogo.

En Windows, el gestor busca la carpeta `00_TFG_Fuentes` junto al repositorio.
En Linux, busca en `$HOME/Documents/00_TFG_Fuentes`.
La configuración de `.local/fuentes.json` tiene prioridad. Usa `iniciar` para
configurar otra ubicación o actualiza el campo `almacen` si mueves un
almacén ya configurado. `pdfs/` contiene
originales archivados por el gestor; `entrada/` contiene las carpetas temáticas.
No editar ni renombrar `pdfs/` ni los originales históricos de `entrada/`.
Las citas a antiguas rutas PDF se resuelven mediante el almacén: los cálculos
que verifican sus huellas necesitan tenerlo disponible.

## Incorporar y recibir

Desde la raíz, en PowerShell:

```powershell
.\scripts\fuentes.ps1 anadir 'C:\Descargas\manual.pdf' --cuaderno C7 --titulo 'Manual de mecanizado' --origen 'URL o procedencia verificable' --revision 'B' --sincronizar
```

Elige el cuaderno por tema; título, cuaderno y procedencia son obligatorios,
revisión es opcional. El comando copia el original y conserva la entrada.
Sin `--sincronizar`, el envío queda pendiente. Comprobar extensión/cabecera no
acredita integridad completa, OCR o interpretación de tablas.

Para recibir varios, poner cada PDF nuevo en su carpeta temática de `entrada/`
y acompañarlo con un JSON del mismo nombre:

```json
{"titulo": "Manual de mecanizado", "origen": "URL o procedencia verificable", "revision": "B"}
```

```powershell
.\scripts\fuentes.ps1 recibir --sincronizar
```

Un PDF sin JSON se trata como histórico y no se sube. **No añadir JSON a un
PDF histórico:** ya está en el cuaderno y se registraría/subiría otra vez.
Los metadatos inválidos se notifican como error. Los archivos registrados no
se duplican; retirar entradas nuevas solo después de comprobar su incorporación.
No hay observador permanente ni subidas al hacer commits.

## Sustituir y consultar

Una huella idéntica es duplicado aunque cambie el nombre. Para sustituir una
revisión, obtener el ID completo con `estado`:

```powershell
.\scripts\fuentes.ps1 estado
.\scripts\fuentes.ps1 anadir 'C:\Descargas\manual.pdf' --cuaderno C7 --titulo 'Manual de mecanizado' --origen 'URL o procedencia verificable' --revision 'C' --sustituye ID_COMPLETO_ANTERIOR --sincronizar
.\scripts\fuentes.ps1 consultar C7 '¿Qué condiciones establece el manual para esta operación?'
```

El original y la fuente remota anteriores se conservan. `consultar` excluye las
revisiones sustituidas del catálogo, incluye fuentes previas y bloquea mientras
falten fuentes vigentes listas. **La web de NotebookLM puede incluir revisiones
antiguas**; esa exclusión solo la realiza el comando. Una respuesta no constituye
por sí sola un hecho comprobado.

## Resolver envíos y configurar otra copia

```powershell
.\scripts\fuentes.ps1 sincronizar --id ID_COMPLETO
```

Con `--simular`, el comando enumera las fuentes candidatas a partir del
catálogo local. La simulación no contacta con NotebookLM ni reconcilia envíos.

Ante una interrupción o envío ambiguo, ejecutar `sincronizar` para reconciliar;
no repetir la subida. Una fuente en procesamiento o con error requiere revisión.
Solo después de comprobar en el cuaderno que la fuente no existe:

```powershell
.\scripts\fuentes.ps1 reintentar ID_COMPLETO --confirmar-ausencia
.\scripts\fuentes.ps1 sincronizar --id ID_COMPLETO
```

`reintentar` comprueba la ausencia; si la encuentra, exige reconciliar.
Comprobar credenciales antes de operar. Si caducan, el usuario completa
`nlm login` y cualquier verificación; `--perfil NOMBRE` selecciona otro perfil.
El servicio y el CLI pueden no estar disponibles.

```powershell
.\scripts\fuentes.ps1 iniciar --almacen 'RUTA'
.\scripts\fuentes.ps1 instalar-hook
```

Con el almacén conocido ya disponible basta `instalar-hook`. El hook comprueba
el catálogo del índice de Git sin necesitar almacén ni NotebookLM e impide
nuevos PDF en `data/`; no restringe figuras de memoria o resultados. Se instala
en cada copia, rechaza sustituir otra configuración y no es política de servidor.
En Unix, sustituir `.\scripts\fuentes.ps1` por `bash scripts/fuentes.sh`.
La [implementación del gestor](../scripts/infra/fuentes_externas.py) conserva los detalles.
