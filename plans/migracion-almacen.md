# Sustituir los JSON de data y results

Encargo autorizado: migrar por subtareas y revisar con Grok 4.7 xhigh y Gemini
4 Argon medium. Base activa fuera de Google Drive, bajo C:\Users\alber.

1. Crear persistencia SQLite con valores tipados y rutas lógicas estables,
   transacciones, copia cerrada portable y restauración. Conservar los bytes
   originales importados como evidencia de huellas, no como fuente de lectura.
2. Migrar explícitamente lectores, escritores, hashes y operaciones de existencia
   y enumeración. No interceptar pathlib ni parchear globalmente Python.
3. Importar todos los documentos, comprobar equivalencia, retirar los JSON
   sustituidos y cambiar las consultas a la base canónica.
4. Probar cálculos, restauración y ausencia de nuevos JSON. Revisar implementación
   con ambos modelos; corregir problemas críticos y guardar fases verificadas.

Las referencias antiguas con extensión .json pasan a ser identificadores lógicos.
No editar la memoria. No eliminar datos por considerarlos inútiles sin establecer
su procedencia y consumidores. No instalar Docker ni tocar credenciales.

Retirar este plan cuando esté completado. La documentación operativa final será
docs/almacen-datos.md; las pruebas serán el criterio de aceptación.
