# Trabajo en el repositorio

Haz solo lo pedido.

No inventes datos, fuentes ni resultados. Lo que se presenta es la memoria en `TFG_Memoria/`. El texto guardado que no sea la memoria tiene que seguir siendo cierto.

Los nombres de archivos son funcionales. El historial lo lleva Git. Un plan, si hace falta, va en `plans/` y se retira cuando el trabajo ya está en el archivo. No dejes bitácoras de ejecución.

Python se lanza con `scripts/uv.ps1` en PowerShell o `scripts/uv.sh` en Unix, y con `--locked`.

En el momento de realizar decisiones operativas, consulte al user si buscar fuentes que ratifiquen dichas decisiones.

Si eres GPT 6.1 Sol y recibes directamente del usuario la solicitud de buscar en la web, delega la búsqueda en un subagente con GPT 6 Luna (effort medio) para que te reporte la información de la manera más adecuada.

En función de esa búsqueda, las preguntas que surjan para plantearle al usuario se delegarán en un subagente GPT 6.1 Sol.

Para cualquier otra tarea que no esté contemplada en este flujo o que no haya sido pedida de forma explícita por el usuario, resuélvela utilizando los subagentes mencionados en este documento, sin necesidad de delegar en otros nuevos.

En el caso de que haya que analizar la geometría de la culata y el cigüeñal, activa el MCP de Fusion para realizar esa tarea.

Activar la skill `redactar-latex-academico` al redactar o editar archivos `.tex` dentro de `TFG_Memoria/`. 
