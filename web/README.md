# Presentación web de ingeniería de operaciones

Aplicación estática construida con **Astro**, **TypeScript**, **Tailwind CSS v4**, **Zod** y **ECharts** (gestionada exclusivamente con `pnpm`) para presentar y comentar el bloque de operaciones del TFG ante terceros, sin identificadores internos de código en el texto visible y con enlaces verificados a los archivos del repositorio en GitHub.

## Cómo abrir la presentación con un solo comando

Desde la raíz del repositorio:

```bash
# Linux / macOS: abre la web completa en el navegador
./scripts/web.sh

# Abrir directamente la vista continua de todos los paquetes a la vez (/completo)
./scripts/web.sh completo

# Compilar y abrir la versión de producción
./scripts/web.sh preview

# Comprobar tipos, compilar y ejecutar auditoría automática
./scripts/web.sh verify
```

En Windows (PowerShell):

```powershell
.\scripts\web.ps1
.\scripts\web.ps1 completo
.\scripts\web.ps1 preview
.\scripts\web.ps1 verify
```

En Windows, el lanzador actualiza una copia de `web/` en `%LOCALAPPDATA%\TFG-web-cache` antes de cada ejecución e instala allí las dependencias. La aplicación consulta los archivos del repositorio original, incluidos los cambios sin commit. Reinicia el lanzador para incorporar cambios en `web/`; los archivos de la copia son temporales y no deben editarse. El resultado de `build` queda en la carpeta `dist` de esa copia.

Si la política de PowerShell impide ejecutar el script, inicia un proceso con una excepción limitada a esa ejecución:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\web.ps1
```

## Estructura

- `src/pages/`: índice (`/`), vista unificada continua (`/completo`) y los siete paquetes temáticos (`01` a `07`).
- `src/data/`: datos estructurados de cada fase validados en compilación mediante esquemas Zod (`src/lib/schemas.ts`).
- `src/lib/fuentes.ts`: extrae en compilación los renders 3D WebP y los planos vectoriales a escala saneados del repositorio, y valida en disco los archivos referenciados.
- `src/lib/graficos.ts` y `src/lib/graficos-catalogo.ts`: gráficos vectoriales ECharts renderizados a SVG en compilación.
- `scripts/auditar-paquetes.ts`: valida las 9 rutas compiladas en `dist/`, XML de todos los SVG (`xmllint`), ausencia de IDs duplicados, cobertura de scripts Python y CAD clave, y ausencia de identificadores internos.

## Variables opcionales

- `REPO_BLOB_BASE`: URL base para los enlaces «Ver en GitHub ↗» (por defecto `https://github.com/Aleesca/Alesca_TFG/blob/main/`).
