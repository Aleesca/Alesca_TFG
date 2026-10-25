# Encaje geométrico preliminar en Magaz

Los límites, fuentes y método están en
[`docs/encaje-magaz.md`](../docs/encaje-magaz.md), documento dueño del análisis.
El programa común y sus límites están en
[`docs/definicion-emplazamiento.md`](../docs/definicion-emplazamiento.md) y
[SPEC-001](SPEC-001-evaluacion-emplazamientos-ahp.md).

## Estado comparado

La elección de emplazamiento sigue abierta. Magaz es el único caso de
agrupación: se conserva como configuración principal M2-08 a M2-12 y como
contraste auxiliar M2-09 a M2-12. Ambas se comparan con tres parcelas
individuales: PLATEA LI-1.7, PLAZA ALI-30 y Valcorba 2.6.B12. A Reigosa P-08
se retiró por decisión autoral para priorizar el margen de ampliación; no se
declaró incompatible. `data/emplazamiento/configuraciones-magaz.json` registra
componentes, cabidas catastrales y comerciales y ofertas directas. La
continuidad de los contornos no acredita agrupación legal, adquisición conjunta
ni admisibilidad.

## Configuración principal de cinco parcelas

`scripts/calcular_encajes_finalistas.py` reproduce el encaje común y su detalle
de Magaz. La nave conceptual actual mide 149 × 80 m (11.920 m²), cubre el
programa inicial holgado revisado de 9.692,98 m², incluidos sus pasillos
particulares, y se contrasta con reservas de
exteriores. La referencia de almacén es 4.811,06 m², condicionada por las
hipótesis de bastidores, niveles y operación. El crecimiento separado
ilustrado es 1.400 m²; no es el máximo aprovechable ni acredita un aumento de
capacidad. El ajuste visual no demuestra autorización de edificación,
maniobras, distribución constructiva o compra conjunta.

La plantilla común del estudio es 110,3 × 98,2 m (10.831,46 m²), con ocho
reservas funcionales y pasillos. La huella de Magaz se amplió para representar
la variante de programa vigente y sus funciones; las áreas interiores siguen
siendo hipótesis. La diferencia entre 7.451,06 y 9.679,12 m² (2.228,06 m²) es
incertidumbre del programa inicial, no crecimiento.

La reserva de mercancías es de 3.200–4.800 m² para patio, circulación y
espera/desacople. Personal y su aparcamiento se miden aparte. Se comprueba la unión de áreas
sin duplicar superficies compartidas y se representa el patio rectangular
junto a la nave, sin recortarlo para acomodarlo al contorno. Las siluetas,
reservas de giro y fondos de patio son geometría de estudio; no validan
barridos, maniobras simultáneas ni operación de tráiler convencional, EMS o
dúo-tráiler.

## Variante auxiliar de cuatro parcelas

M2-09 a M2-12 se conserva como variante para comparación, no como configuración
principal. Usa una nave en L de 10.395 m² y una pieza de crecimiento ilustrada
de 400 m². La distribución funcional de la nave completa queda pendiente; por
tanto, el encaje es un contraste geométrico y no puede sustituir el resultado
de cinco parcelas ni heredar su distribución funcional.

## Límites y reproducción

El resultado geométrico comprueba contención y separación de las zonas
dibujadas, unión de superficies exteriores, relación con la nave y parámetros
de ocupación/techo cuando están disponibles. Una superficie libre o un
rectángulo ilustrado no constituye ampliación aprovechable sin una pieza
conectada y un programa que pueda alojar.

El auxiliar conservado `scripts/calcular_encaje_magaz.py` y sus salidas
`encaje-magaz.*` corresponden a una base anterior de tres parcelas M2-10 a
M2-12. Sus hipótesis, anillo, accesos y cotas no se transfieren a las
configuraciones actuales.

Ninguno de los encajes valida agrupación legal, disponibilidad del suelo,
derechos edificatorios, cumplimiento normativo integral, acometidas o
capacidad de las redes, barridos, itinerarios de emergencia, aparcamiento
normativo, capacidad de almacén ni aumento productivo. Las condiciones
pendientes se conservan en los datos de cada candidatura; no se infiere una
elección por reproducir el cálculo ni por alcanzar una superficie.
