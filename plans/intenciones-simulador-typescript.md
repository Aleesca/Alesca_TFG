# Intenciones para el simulador en TypeScript

Quiero que todo el código propio del [simulador](../visor/README.md) que hoy está en JavaScript quede
en TypeScript estricto, incluidas las utilidades y las pruebas. El único JavaScript que quede en el
simulador será el generado a partir de TypeScript y el de las bibliotecas externas.

Quiero que `U45.exe` y Omniverse compartan una sola implementación de las reglas que determinan el
estado de la planta y el movimiento de máquinas, piezas, personas y vehículos. Los tipos deben expresar
qué datos corresponden a cada clase de evento, en qué unidades se miden los tiempos y las posiciones
y qué recibe y devuelve cada orden entre la extensión de Omniverse y Node.js.

Quiero poder abrir los turnos y las jornadas ya guardados y seguir viendo los mismos movimientos,
estados y balances. Al volver a un instante, cada pieza, operario, vehículo y bastidor debe estar
en el mismo sitio que al reproducir desde el principio. Ambas aplicaciones deben conservar sus
funciones y su fluidez. El motor de simulación y sus resultados se mantienen sin cambios.
