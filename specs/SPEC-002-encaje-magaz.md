# Encaje geométrico preliminar en Magaz

Los límites, fuentes y método están en
[`docs/encaje-magaz.md`](../docs/encaje-magaz.md), documento dueño del análisis.
El programa comparado se rige por
[SPEC-001](SPEC-001-evaluacion-emplazamientos-ahp.md).

## Configuraciones actuales

La elección está reabierta, sin emplazamiento definitivo. Se contrasta Magaz
M2-08 a M2-12 como configuración de memoria, y M2-09 a M2-12 como contraste auxiliar,
frente a tres parcelas individuales. `data/emplazamiento/configuraciones-magaz.json`
distingue componentes, cabidas catastrales y comerciales y ofertas directas.
La continuidad del contorno no valida agrupación legal ni compra conjunta.

`scripts/calcular_encajes_finalistas.py` calcula los esquemas exploratorios
comunes y el detalle `encaje-magaz-ampliacion.pdf`, con una configuración por
página y una imagen PNG por configuración. Debe comprobar por
separado cada configuración, conservando identidad, fuentes, contorno y límites
urbanísticos supuestos. No se trasladan la huella, la cota rectangular ni los
exteriores de la base auxiliar de tres parcelas a las nuevas configuraciones.
En Magaz se dibuja una nave inicial de 110 × 85 m (9.350 m²), con una banda
conservadora de 10 m a todo el perímetro para edificios. Esa banda no atribuye
carácter viario a cada borde. Los dos accesos propuestos se separan en el
frente local y ≈ 0 y el personal utiliza un paso lateral; no se acredita ni
se hereda un acceso por el borde norte.

El patio rectangular se sitúa junto a la fachada oriental de la nave, con
65 m de fondo perpendicular libre y acceso propuesto directo desde el frente.
La punta estrecha queda fuera del patio. Las piezas de crecimiento se ajustan
a esa prioridad: 800 m² traseros y 400 m² laterales; la quinta parcela añade
2.730 m² occidentales. Son reservas ilustradas sin optimización máxima. Los
criterios gráficos y la referencia técnica del patio se rigen por SPEC-001.

La implantación inicial cubre el extremo holgado de 9.101,06 m², con huellas
de 9.200 o 9.350 m² según geometría. El rango 7.451,06–9.101,06 m² y el almacén
de 4.811,06 m² siguen siendo hipótesis. Los 1.650 m² de incertidumbre inicial
no son crecimiento. Después se comprueban piezas adicionales para ensayos
comunes de 1.000, 2.000 y 4.000 m², sin mínimo obligatorio ni porcentaje
normativo. Cada pieza debe mantener nave inicial, patios, personal y auxiliares,
respetar envolvente, ocupación y techo y mostrar su conexión. Si requiere
reorganización, se declara. Una pieza factible no es el máximo geométrico ni
capacidad de producción acreditada. Las áreas se publican tras comprobar sus
polígonos, no por la diferencia entre superficie total y ocupada.

Se publican también los cocientes del crecimiento ilustrado respecto de la
superficie documental de la parcela y de la nave inicial, con denominadores
explícitos. Los ejemplos empresariales de reserva de suelo son contexto;
no fijan un mínimo universal ni se equiparan a nueva huella edificada.
Los ensayos comparan la superficie conjunta de esas piezas con los umbrales;
no prueban una extensión funcional específica de cada tamaño.

## Auxiliar conservado de tres parcelas

`scripts/calcular_encaje_magaz.py` consume
`data/emplazamiento/encaje-magaz.json` y genera JSON, SVG, PDF y PNG en
`results/emplazamiento/encaje-magaz.*`. Es una base auxiliar de M2-10 a M2-12,
claramente distinta del estudio actual. Comprueba identificación, proyección
y continuidad de sus tres GML; distingue áreas declaradas y cartográficas;
aplica como hipótesis 10 m a frentes viarios, incluido el testero, y 5 m al
lindero occidental; registra límites de fuente y condiciones no ratificadas.
La clasificación de frentes y el acceso norte son hipótesis de esa base,
sin conexión pública acreditada ni transferencia a las configuraciones actuales.

La salida conserva una cota superior rectangular en giro libre, contención
y separación de nave y reservas, distancias a linderos, balance sin duplicados
y huellas de los insumos. Su cota inferior al escenario compacto descarta solo
un rectángulo único en ese contorno y con esas hipótesis; no descarta Magaz ni
se aplica al ámbito de cuatro o cinco parcelas.

Ningún resultado valida agrupación legal, derechos de edificación, barridos,
itinerarios, distribución útil, aparcamiento normativo o cumplimiento integral.
Las notas de redes y entorno no acreditan acometidas de las parcelas añadidas.
La elección no se cierra por reproducir el cálculo ni por cubrir un área.
