# Estilo de commits

## Prioridad de estilo

Aplicar las fuentes en este orden:

1. Convención indicada expresamente por el usuario.
2. Convención establecida por las instrucciones aplicables del repositorio.
3. Patrón predominante en los commits recientes y representativos.
4. Estilo alternativo de esta guía cuando no exista una convención reconocible.

La coherencia comprende el idioma, los prefijos, los ámbitos, las mayúsculas, el
tiempo verbal y el nivel de detalle. No se debe tratar un commit aislado como
convención si el resto del historial sigue otro patrón.

El historial reciente de este repositorio utiliza asuntos con prefijos y ámbitos,
por ejemplo:

- `docs(planning): implement motor plant work organization plan`
- `feat(thesis): establish modular and traceable writing workflow`
- `build(uv): configure Python environment`

Mientras ese patrón siga vigente, los nuevos commits deben conservarlo salvo que
el usuario indique otra convención.

## Estilo alternativo

Cuando no exista una convención clara, usar una frase breve en español, con
intención reconocible, verbo en presente, mayúscula inicial, sin prefijo ni punto
final.

Evitar:

- `chore: miscellaneous changes`
- `Cambios varios`
- asuntos que enumeren muchos cambios independientes.

## Tamano y agrupacion

Un commit pequeno es una unidad funcional, no necesariamente un numero minimo de lineas o archivos.

Mantener juntos:

- comportamiento y pruebas que lo validan;
- cambio de interfaz y adaptaciones indispensables;
- comportamiento y documentacion viva que debe actualizarse por las reglas del repositorio.

Separar:

- correcciones o funciones independientes;
- limpieza no necesaria para el cambio principal;
- resultados experimentales distintos de la herramienta que los genera, cuando ambos puedan revisarse por separado;
- cambios de memoria no relacionados con el cambio funcional.

Antes de confirmar, poder resumir el commit con una sola frase sin usar `y` para unir dos intenciones independientes.
