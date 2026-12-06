# Aplicación web del proyecto

Base estática construida con **Astro**, **TypeScript**, **Tailwind CSS v4**, **Zod**, **ECharts** y **Anime.js** (gestionada con `pnpm`), lista para futuras elaboraciones.

## Comandos desde la raíz del repositorio

En Linux / macOS:

```bash
# Iniciar servidor de desarrollo y abrir en el navegador
./scripts/web.sh

# Compilar y previsualizar la versión de producción
./scripts/web.sh preview

# Comprobar formato, lint, tipos y compilar
./scripts/web.sh verify

# Ejecutar solo lint o formateo en el repositorio
./scripts/web.sh lint
./scripts/web.sh format
```

En Windows (PowerShell):

```powershell
.\scripts\web.ps1
.\scripts\web.ps1 preview
.\scripts\web.ps1 verify
.\scripts\web.ps1 lint
.\scripts\web.ps1 format
```

En Windows, el lanzador actualiza una copia de `web/` en `%LOCALAPPDATA%\TFG-web-cache` antes de cada ejecución e instala allí las dependencias. Reinicia el lanzador para incorporar cambios en `web/`; los archivos de la copia son temporales y no deben editarse.

Si la política de PowerShell impide ejecutar el script, inicia un proceso con una excepción limitada a esa ejecución:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\web.ps1
```

## Estructura

- `src/pages/`: páginas de la aplicación (actualmente solo `index.astro` como base vacía).
- `src/layouts/`: plantilla HTML base (`BaseLayout.astro`).
- `src/styles/`: hoja de estilos base con Tailwind CSS v4 (`global.css`).
- `src/lib/`: utilidades reutilizables (incluye `graficos.ts` para renderizado SVG de ECharts en compilación).
- `src/components/` y `src/data/`: carpetas reservadas para futuros componentes y datos.
