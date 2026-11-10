# Intenciones para el cierre de fabricación de la culata

## Objetivo

Cerrar la definición de fabricación de la culata con el rigor necesario para
un TFG de implantación industrial: una solución coherente, justificada y
dimensionable. Evitar tanto las aproximaciones burdas como las comprobaciones
exhaustivas que no ayudan a decidir. **Flake less:** resolver problemas concretos,
conservar lo útil y terminar.

## Enfoque y orden de trabajo

Antes de ensayar una trayectoria, entender qué debe conseguir y cómo se
relacionan pieza, preforma, herramienta, máquina y amarre. La investigación y
las evidencias existentes deben orientar las alternativas, para evitar una
sucesión de pruebas locales que obligue a rehacer decisiones posteriores.

1. **Investigar y revisar lo existente.** Buscar información técnica sobre
   planificación del mecanizado y acceso a superficies de culatas, y contrastar
   sus límites con el caso. Distinguir problemas reales, supuestos razonables y
   trabajo de implantación posterior. Aprovechar los resultados existentes sin
   repetir comprobaciones que no ayuden a decidir.
2. **Delimitar la función y la geometría.** Usar el CAD y Fusion MCP para
   identificar las superficies de junta completas, sus requisitos y referencias,
   las zonas que se conservan, la reserva de preforma y los obstáculos. En el
   extremo lateral, comprobar qué parte de F004/F251 debe terminarse y desde qué
   direcciones puede alcanzarse. No confundir la banda envolvente con la superficie
   funcional ni excluirla para evitar una colisión.
3. **Comparar estrategias completas.** Antes de elegir una, estudiar orientaciones,
   herramientas y secuencias que cubran las superficies requeridas y conserven el
   material final. Considerar conjuntamente herramienta, cuello, portaherramientas,
   husillo, máquina y espacio para el amarre, así como entradas, salidas y enlaces.
   Una colisión descarta la configuración y el recorrido ensayados, no todas las
   alternativas. Ajustar la preforma cuando esté justificado, conservando reserva
   suficiente y explicitando sus hipótesis de suministro.
4. **Integrar secuencia y amarre.** Comprobar que las referencias de apoyo y
   localización existen cuando se necesitan y que los accesos son compatibles con
   el montaje y los movimientos de la máquina. Evaluar fuerzas y deformaciones
   con el modelo más sencillo que permita decidir; usar ANSYS MCP si una cuestión
   concreta lo necesita, sin añadir simulaciones por rutina.
5. **Verificar y dimensionar.** Comprobar la retirada de material y el recorrido
   completo de la solución elegida, con sus límites y controles. Definir
   operaciones, herramientas, amarres y tiempos al nivel necesario para el TFG;
   actualizar los cálculos afectados de recursos y superficie. Los decimales de
   cálculo no representan precisión del proceso real.

La definición de la extensión de sellado y la resolución de los accesos necesarios
para mecanizarla forman parte de este encargo: son necesarias para obtener una
ruta y tiempos fundamentados para dimensionar máquinas y superficie. Si una
trayectoria ensayada es incompatible, desarrollar y comprobar una alternativa
dentro del alcance del estudio; no detener el cierre por considerar esa decisión
un trabajo adicional ajeno al plan.

Examinar cada pendiente antes de conservarlo: qué decisión impide cerrar, qué
evidencia permite resolverlo y si pertenece realmente al TFG. Buscar fuentes para
dudas concretas, sin generar una cadena de nuevas acreditaciones, ensayos o tareas.
No presentar un escenario de tiempo como capacidad cerrada mientras dependa de
un recorrido incompatible o no comprobado.

## Alcance del cierre

El entregable es la definición técnica del estudio y sus cálculos, con supuestos
explícitos y comprobaciones proporcionadas. Contactar proveedores, contratar el
suministro, fabricar piezas, realizar ensayos físicos u homologar una línea no
son tareas pendientes del TFG.

Se necesita una solución nominal coherente: superficies a mecanizar, acceso,
preforma, herramientas, amarre y secuencia definidos; comprobación de retirada
y de los obstáculos y movimientos decisivos; y tiempos estimados con márgenes
y límites explícitos. Las comprobaciones deben cubrir también entradas, salidas
y enlaces que puedan condicionar la viabilidad, sin exigir un programa CAM
industrial completo ni la puesta a punto física de la línea.

La ruta y los tiempos fundamentados alimentan el cálculo de recursos y superficie
para la distribución de planta y, junto con las demás necesidades, el estudio
del emplazamiento. La simulación de eventos discretos puede contrastar después
ese dimensionamiento con turnos, variabilidad, averías, colas y producción;
no demuestra el acceso de la herramienta ni corrige por sí sola un tiempo basado
en un recorrido incompatible.

Una limitación real no se oculta ni se elimina cambiando su nombre. Si requiere
una decisión de diseño, se resuelve y justifica dentro del alcance del estudio.
No se excluye una superficie funcional ni se cambia la pieza solo para evitar
una colisión sin justificar las consecuencias.

## Forma de trabajo

- El agente principal integra las decisiones. Grok 4.7 en esfuerzo extra alto
  contrasta el trabajo, cuestiona la sobreingeniería y aporta alternativas;
  también se revisan críticamente sus propuestas.
- Para computer use, usar GPT 6.1 Terra en high, incluido el navegador integrado
  de T3 Code si hace falta. Para búsqueda web, GPT 6 Luna en medium con Exa;
  consultar también BASE y OpenAlex en el navegador integrado si se necesitan
  más fuentes. Contrastar las fuentes y no atribuirles validación del CAD propio.
- Dar a los subagentes nombres descriptivos del trabajo que realizan.
- Mantener los documentos y datos dueños coherentes, sin redactar la memoria
  como consecuencia automática de estas decisiones.

## Cuándo se considerará cerrado

Cuando exista una solución nominal de fabricación compatible con la geometría,
con preforma, operaciones, herramientas, amarres, controles y tiempos definidos
y justificados para el TFG, y sus consecuencias estén incorporadas al
dimensionamiento. Los supuestos aceptados y las actividades industriales fuera
de alcance deben quedar identificados, sin presentarlos como tareas abiertas
que impidan terminar el trabajo.
