# Trabajo en el repositorio

El usuario es el alumno del TFG y decide qué se hace; el entregable es la memoria en `TFG_Memoria/`.

- Las comprobaciones son solo digitales (documentación, cálculos y herramientas); la validación física en laboratorio o planta queda fuera de alcance.
- Haz el cambio mínimo necesario con sus comprobaciones. Si una limitación exige mucho trabajo adicional, no la abordes en ese turno: completa lo posible y explica la limitación y sus consecuencias.
- No crees ni edites `.tex` en `TFG_Memoria/` salvo petición expresa en este turno o en el `.md` en ejecución; nuevos datos, cálculos o decisiones no autorizan a redactar el capítulo.
- No inventes datos, fuentes ni resultados; el texto guardado fuera de la memoria debe seguir siendo cierto.
- En `docs/` no pongas resultados de cálculo ni de simulación, tampoco como provisionales: están en el almacén SQLite y cambian al repetir el cálculo. Deja la decisión y su motivo, los supuestos, las entradas con fuente y el enlace a su script y clave.
- Cuando un escenario quede superado y su registro sea consultable, retíralo de la documentación activa afectada en el mismo cambio (con una referencia breve si ayuda) e integra en el documento dueño lo que siga siendo necesario.
- Los planes van en `plans/` y se retiran al incorporar el trabajo a su archivo. No dejes bitácoras de ejecución.
- Lanza Python con `scripts/uv.ps1` (PowerShell) o `scripts/uv.sh` (Unix), siempre con `--locked`.
- Prefiere el código más sencillo para los usos actuales, con una sola implementación por regla, y justifica cualquier caso límite raro que añada complejidad. En scripts de cálculo no pongas bibliografía (va en el documento dueño), reutiliza entradas, define cada supuesto una vez y muestra solo cifras de entrada o resultado.
- Las pruebas deben verificar comportamiento relevante o regresiones concretas; al revisar código, retira las duplicadas o de detalle interno, y en cálculo evita tests espejo.
- Resuelve por tu cuenta y pregunta solo si es imprescindible; excepción: en decisiones operativas, pregunta al usuario si quiere buscar fuentes de respaldo.
- No delegues lo que puedas resolver tú ni pasos solo auxiliares. Cada encargo lleva solo los archivos y hechos necesarios, un resultado concreto y una respuesta breve con referencias. Con subagentes, las búsquedas web con Exa que indiquen los subagentes principales las hace Codex `gpt-6-luna` (`medium`).
- Sigue siempre `crear-commits-pequenos` (también al informar). Crea commit sin pedir confirmación por cada decisión o fase coherente y verificada tras acabar comprobaciones, incluyendo solo esa unidad, respetando cambios ajenos y sin commitear trabajo incompleto. Haz `push` solo con autorización del usuario.
