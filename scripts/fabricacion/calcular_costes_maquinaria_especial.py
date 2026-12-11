"""Bloque 4.2b: maquinaria especial, auxiliares y censo eléctrico parcial."""
from fractions import Fraction
from pathlib import Path

import almacen_datos as datos
from calcular_costes_maquinaria_cnc import (
    PRECIO_HAAS_ST30L_EUR, LIS_COEF_MAX, LIS_COEF_MIN, COEF_MULTITURNO,
    CAMPOS_ENERGIA_PENDIENTES, _leer_entradas as entradas_cnc, _amort,
)

ROOT = Path(__file__).resolve().parents[2]
RECUENTO = ROOT / 'data/fabricacion/resultados/recuento-puestos.json'
DESTINO = ROOT / 'data/costes/resultados/costes-maquinaria-especial-v300000.json'
DESTINO_CENSO = ROOT / 'data/costes/resultados/censo-electrico-maquinaria-especial-v300000.json'
FECHA = '2026-12-11'
PARQUE = {'CUL-03': 4, 'TAP-03': 1, 'OP-30-50': 4, 'OP-60/110': 3, 'OP-70': 2, 'OP-80': 3, 'OP-90': 4, 'OP-100': 2, 'OP-120': 3, 'OP-130': 2}


def fuente(id, emisor, valor, url):
    return {'id': id, 'emisor': emisor, 'fecha': FECHA, 'valor': valor, 'url': url}

FUENTES = [
 fuente('ST30-PRECIO', 'Landré', 'ST-30L desde 104995 EUR; hipótesis neta B2B del 4.2a', 'https://www.landre.nl/verspaning/draaibanken/haas-st-serie/haas-st-30l/'),
 fuente('ST30-FICHA', 'Haas', 'Z 1587 mm, husillo 22,4 kW máx. y contrapunto programable de serie; la página no publica caudal de aire', 'https://haascnc.com/reference-container/Technical-Details/Machines/Lathes/st-30l.html'),
 fuente('SJ310', 'Mitutoyo', 'SJ-310 3999 EUR netos', 'https://www.schut.com/NL/en/res/mitutoyo_eoy_promotion_brochure.pdf'),
 fuente('PRESETTER', 'Otelo', 'MCONTI LEADER plus ref. 48374040: 10748 EUR HT; la ficha alemana muestra el mismo neto', 'https://www.otelo.fr/banc-prereglage-connecte-tres-haute-precision-leader-plus/mconti-leader-plus-48374040/SF-ID-00114101/ref-1467895979375.html'),
 fuente('PRESETTER-DE', 'Otelo', 'MCONTI LEADER plus ref. 48374040: 10748 EUR netto', 'https://www.otelo-werkzeug.de/produkte/hochprazises-werkzeugvoreinstellgerat-leader-plus-mit-pcanbindung/mconti-1467895979323-skg.html'),
 fuente('CORTE', 'Organametrisis / INSIZE', 'MLP-CM86 4357 EUR sin IVA, 3 kW, 380 V 50 Hz', 'https://organametrisis.gr/en/products/mlp-cm86-mhxanhma-kophs-metallografias'),
 fuente('MICROSCOPIO', 'KERN', 'OLM 170 3000 EUR más envío e IVA; luz LED 5 W', 'https://www.kern-sohn.com/shop/es/productos/instrumentos-opticos/microscopios-metalurgico/tolm-170-a/'),
 fuente('LIS', 'BOE', 'Ley 27/2014 art. 12.1.a: maquinaria 12 % y 18 años', 'https://boe.es/buscar/pdf/2014/BOE-A-2014-12328-consolidado.pdf'),
 fuente('RIS', 'BOE', 'RD 634/2015 art. 4.2: amortización por más de un turno', 'https://www.boe.es/buscar/pdf/2015/BOE-A-2015-7771-consolidado.pdf'),
 fuente('MWX', 'MecWash', 'Tabla MWX600, p. 4: bombas 5,5–11 kW, calentadores 36 kW, soplante 2,2 kW, calentador de secado 24 kW y vacío 7,5 kW opcional', 'https://www.mecwash.com/downloads/Mecwash-2025-MWX300-400-4pp-brochure-WEB.pdf?v=131125#page=4'),
 fuente('NOYEN', 'NOYEN', 'Ultrasonidos 8 kW, 25 kHz', 'https://www.noyen.com/machines/compact-800/'),
 fuente('MOLLART', 'Mollart', 'DrillSprint: motor de husillo 7,5 kW', 'https://www.graffmachinetools.com/upload_area/78-baitygundrill/misc/mollart.pdf'),
 fuente('HORNO', 'Nabertherm', 'W 2200: 96 kW calefacción; carga conectada puede ser superior', 'https://nabertherm.com/en/products/industrie/thermprozesstechnik/prozesse-unter-luft/forced-convection-furnaces/forced-2'),
 fuente('INDUCCION', 'ALFING', 'FLEX 1.5: cigüeñales hasta 1500 mm y 250 kg; salida MF de 1x120 kW a 5x300 kW, sin precio', 'https://www.alfing-corp.com/uploads/content_block/translation/download/249/AC_FLEX1-5_Datasheet_2025.pdf'),
 fuente('FILTRO', 'KNOLL', 'CA 100 variantes de 11 y 15 kW', 'https://www.knoll-mb.de/fileadmin/Home/Einzelanlagen/Filteranlagen/Fluessigkeitszentrifuge_CA_100/KNOLL-Data-sheet-Filter-system-Fluid-centrifuge-CA100-EN.pdf'),
 fuente('EXTRACCION', 'Pall', 'PCCXL 2,6 kW, 110/230 V monofásica', 'https://www.pall.com/content/dam/pall/industrial-manufacturing/literature-library/non-gated/PCCXL%20Component%20Cleanliness%20Cabinet.pdf'),
]

CONTRASTES = [
 ('IMT THERMAT',4580.90,'EUR','nueva','Desde sin cesta 600 mm identificada; lavadora de pulverización de clase distinta a MecWash.', 'https://www.bhm-maschinen.de/en/imt-thermat-industrial-washing-machine-for-parts-cleaning.html'),
 ('SEMA SE 100',22800,'EUR','usada','Más IVA, negociable; unidad de fresado para torno no incluido, 15 kW.', 'https://www.gebrauchtmaschinen.de/sema-se+100/gm-326-5780'),
 ('TBT E 320-1-1800',87500,'EUR','usada','Taladro profundo sin acreditar galerías de cigüeñal; husillo 18 kW.', 'https://www.exapro.com/tbt-e-320-1-1800-p90308058/'),
 ('LAC KNC/H 1000/85',34840,'EUR','nueva','Sin IVA; cámara 1000×1000×1000 mm, 800 kg, 42 kW; distinta del W 2200 (1000×2250×1000 mm, 1500 kg, 96 kW); no se escala.', 'https://eshop.lac.cz/forced-convection-chamber-furnace--front-loading--knc-h-up-to-850--c/'),
 ('Naxos Union KM630-3250',72500,'EUR','usada','Equipo de ocasión; husillo 22 kW.', 'https://www.exapro.com/naxos-union-km630-3250-p90308022/'),
 ('BO SFN-3',1595,'EUR','no indicado','Pulidora manual de banda, no superacabado automático OP-95.', 'https://pommee.nl/products/bo-belt-polisher-type-sfn-3'),
 ('CONTURA',15000,'EUR','usada','Más IVA; no es tarifa nueva.', 'https://www.werktuigen.com/Local-positioning-technology/wcp-cat-402'),
 ('TOSAG OPP-GZ01',39329.95,'CHF','nueva','IVA suizo 8,1 % incluido; no se convierte; 1,5 kW, VDA 19.1 / ISO 16232.', 'https://www.tosag.ch/?a=90634&lang=eng'),
 ('Kemmler RockLock MTA-5004U-500',1799,'EUR','nueva','IVA no aclarado; tombstone 230×230×500 mm, no la cuna del estudio.', 'https://www.kemmler-shop.de/en/Products-Shop/5th-Axis/Tombstones/'),
 ('Marwis MRS WASH 800',6944.44,'EUR','nueva','Sin IVA; rechazada por clase.', 'https://marwis24.pl/en/automatic-parts-washer-mrs-wash-800.html'),
 ('Bernardo CK 320 x 750',20146.70,'EUR','nueva','Con IVA; rechazada por clase.', 'https://www.bernardo-maschinen.com/cnc-drehmaschine-ck-320-x-750-bernardo.html'),
]

EXCLUIDAS = {
 'CUL-03': 'Sin tarifa nueva de la clase MecWash.', 'TAP-03': 'Sin tarifa nueva de la clase del puesto.',
 'OP-30-50': 'Sin tarifa nueva de turn-mill de la clase del puesto.', 'OP-60/110': 'Sin tarifa nueva de taladrado de galerías de la clase.',
 'OP-70': 'Sin tarifa. No hay escalón de automóvil publicado entre 700 mm y FLEX 1.5 (1500 mm, 250 kg). BAZ-2 y FAST-NG se quedan en 700 mm; EloCrank en 650 mm.', 'OP-80': 'Sin tarifa nueva de horno de la clase W 2200.',
 'OP-90': 'Sin tarifa nueva de rectificadora de la clase.', 'OP-120': 'Sin tarifa nueva de lavadora de galerías de la clase.',
 'OP-130': 'Sin tarifa nueva de equilibradora automática de la clase.', 'CMM SUP-03': 'Sin tarifa nueva de la clase del puesto.',
 'EXT-AL y EXT-FE': 'Sin tarifa nueva de las dos cabinas de extracción.', 'utillaje de proceso': 'Sin tarifa nueva de las cunas y útiles de proceso.',
 'SUP-05-06': 'Reserva conceptual sin precio ni unidades base.',
 'OP-95': 'Fuera de base y sin cifra: sensibilidad condicional si PC-CIG-6 da Ra > 0,25 µm con los diámetros en cota. La pulidora manual BO SFN-3 no es equivalente.',
}


def leer_entradas():
    rec = datos.load(RECUENTO)
    for id, recurso in [('CUL-03', 'lavadora_culata'), ('TAP-03', 'lavadora_tapa')]:
        encontrados = [p for p in rec['puestos'] if p['recurso'] == recurso]
        if len(encontrados) != 1 or encontrados[0]['unidades_validadas_des'] != PARQUE[id]:
            raise ValueError(f'El recuento DES contradice el parque cerrado para {id}')
    return {'programa': entradas_cnc()['programa'], 'parque': PARQUE.copy()}


def evaluar(e, coef):
    especificaciones = [
        ('OP-100', 'Haas ST-30L', e['parque']['OP-100'], PRECIO_HAAS_ST30L_EUR, 'ST30-PRECIO'),
        ('rugosimetro', 'Mitutoyo SJ-310', 1, 3999, 'SJ310'),
        ('cortadora', 'INSIZE MLP-CM86', 1, 4357, 'CORTE'),
        ('microscopio', 'KERN OLM 170', 1, 3000, 'MICROSCOPIO'),
        ('presetter', 'MCONTI LEADER plus', 1, 10748, 'PRESETTER'),
    ]
    lineas = []
    for id, modelo, cantidad, precio, fuente_id in especificaciones:
        capex = round(cantidad * precio, 2)
        linea = {'id': id, 'modelo': modelo, 'unidades': cantidad, 'unitario_eur': precio, 'capex_eur': capex, 'amortizacion_anual_eur': _amort(capex, coef), 'fuente_id': fuente_id}
        if id == 'OP-100':
            linea.update(familia='ciguenal', alcance_parcial=True, coste_eur_pieza_buena=round(linea['amortizacion_anual_eur'] / e['programa']['buenas_por_familia'], 2))
            linea['limites'] = 'Comparable económico Nivel 3, no selección de proceso ni segunda OP-20. El contrapunto hidráulico programable es equipo de serie del ST-30L. El puesto amarra con pinzas protegidas sobre apoyos rectificados Ø64 mm y acaba 726,70 mm; la tarifa desde no incluye esas pinzas ni la luneta.'
        elif id in ('cortadora', 'microscopio'):
            linea['limites'] = 'Hipótesis de dos equipos para una estación de metalografía; sin prensa, pulidora ni reactivos. Envío del microscopio no estimado.'
        elif id == 'presetter':
            linea['limites'] = 'Un equipo compartido, no uno por turno; personal en Bloque 2.'
        lineas.append(linea)
    capex = round(sum(x['capex_eur'] for x in lineas), 2)
    return {'coeficiente_exacto': str(coef), 'clasificacion': 'Maquinaria, LIS art. 12.1.a', 'lineas': lineas, 'familias': {'ciguenal': {**{k: lineas[0][k] for k in ('capex_eur','amortizacion_anual_eur','coste_eur_pieza_buena')}, 'alcance_parcial': True}}, 'total': {'capex_eur': capex, 'amortizacion_anual_eur': round(sum(x['amortizacion_anual_eur'] for x in lineas), 2)}}


def calcular_modelo(e):
    base = evaluar(e, LIS_COEF_MAX)
    sensibilidades = {}
    for nombre, coef in [('periodo_maximo', LIS_COEF_MIN), ('multiturno', COEF_MULTITURNO)]:
        resultado = evaluar(e, coef)
        sensibilidades[nombre] = {'resultado': resultado, 'delta_capex_eur': round(resultado['total']['capex_eur'] - base['total']['capex_eur'], 2), 'delta_amortizacion_anual_eur': round(resultado['total']['amortizacion_anual_eur'] - base['total']['amortizacion_anual_eur'], 2)}
    sensibilidades['multiturno']['hipotesis'] = 'Aplica el coeficiente 56/225 del Bloque 4.2a como cota superior bajo la hipótesis de 24 h/día, condicionada al uso habitual de cada activo adoptado en más de un turno y con exclusión de los activos de uso continuado por su naturaleza técnica.'
    contrastes = [{'modelo': m, 'valor_original': v, 'moneda': c, 'estado': s, 'motivo': motivo, 'fuente_id': f'CONTRASTE-{i}'} for i, (m,v,c,s,motivo,u) in enumerate(CONTRASTES, 1)]
    fuentes = FUENTES + [fuente(f'CONTRASTE-{i}', m, f'{v} {c}, {s}. {motivo}', u) for i, (m,v,c,s,motivo,u) in enumerate(CONTRASTES, 1)]
    return {'fecha_consulta': FECHA, 'alcance': 'Base parcial; únicamente OP-100 y equipos compartidos adoptados.', 'entradas': e, 'base': base, 'sensibilidades': sensibilidades, 'partidas_excluidas': EXCLUIDAS, 'contrastes_no_adoptados': contrastes, 'fuentes': fuentes}


def calcular_censo_electrico(e):
    energia = dict.fromkeys(CAMPOS_ENERGIA_PENDIENTES)
    equipos = []
    def agregar(id, cantidad, **kw):
        equipos.append({'id': id, 'unidades_base': cantidad, 'potencia_acometida_kw': None, 'potencia_kw': None, 'incluir_en_suma': False, **energia, **kw})
    agregar('CUL-03', 4, componentes_kw={'bomba_lavado': [5.5, 11], 'calentador_lavado': 36, 'bomba_aclarado': [5.5, 11], 'calentador_aclarado': 36, 'ventilador_secado': 2.2, 'calentador_secado': 24, 'vacio_opcional': 7.5}, nota='Desglose de la tabla MWX600; el vacío es opcional y no entra en el resumen ni en la acometida.', fuente_id='MWX')
    agregar('TAP-03', 1, potencia_ultrasonidos_kw=8, frecuencia_khz=25, fuente_id='NOYEN')
    agregar('OP-30-50', 4)
    agregar('OP-60/110', 3, potencia_husillo_kw=7.5, fuente_id='MOLLART')
    agregar('OP-70', 2, salida_mf_kw_min=120, salida_mf_kw_max=1500, limite_pieza='FLEX 1.5: 1500 mm y 250 kg; cubre 732,7 mm y 30,413 kg', nota='Menor ficha que cubre longitud y masa a la vez. No hay escalón de automóvil intermedio: BAZ-2 y FAST-NG llegan a 700 mm, EloCrank a 650 mm y EloCrank L repite 1500 mm y 250 kg en gama de camión. Salida MF de 1x120 kW a 5x300 kW, no acometida, fuera del resumen.', fuente_id='INDUCCION')
    agregar('OP-80', 3, potencia_calefaccion_kw=96, nota='La carga conectada puede ser superior. La calefacción no es acometida.', fuente_id='HORNO')
    agregar('OP-90', 4)
    agregar('OP-95', 0, nota='Sin unidades en base. Existe solo si PC-CIG-6 da Ra > 0,25 µm con los diámetros en cota.')
    agregar('OP-100', 2, potencia_husillo_max_kw=22.4, aire_comprimido=None, fuente_id='ST30-FICHA')
    agregar('OP-120', 3)
    agregar('OP-130', 2)
    agregar('CMM SUP-03', None)
    agregar('rugosimetro', 1)
    agregar('cortadora', 1, potencia_kw=3, alimentacion='AC 380 V 50 Hz', fuente_id='CORTE')
    agregar('microscopio', 1, iluminacion_kw=0.005, fuente_id='MICROSCOPIO')
    agregar('presetter SUP-04', 1, alimentacion='230 V; potencia desconocida')
    agregar('SUP-05-06', 0, variantes_kw=[11,15], fuente_id='FILTRO')
    agregar('extraccion PCCXL referencia', None, potencia_kw=2.6, alimentacion='110/230 V monofásica', nota='Una referencia sin multiplicar ni atribuir a PCCL.', fuente_id='EXTRACCION')
    por_id = {x['id']: x for x in equipos}
    return {'fecha_consulta': FECHA, 'equipos': equipos, 'resumen': {'calefaccion_op80_kw': por_id['OP-80']['unidades_base'] * por_id['OP-80']['potencia_calefaccion_kw'], 'husillo_max_op100_kw': round(por_id['OP-100']['unidades_base'] * por_id['OP-100']['potencia_husillo_max_kw'], 2), 'husillo_mollart_kw': por_id['OP-60/110']['unidades_base'] * por_id['OP-60/110']['potencia_husillo_kw'], 'cortadora_kw': por_id['cortadora']['potencia_kw']}, 'fuentes': FUENTES}


def main():
    e = leer_entradas()
    datos.save(DESTINO, calcular_modelo(e), ensure_ascii=False, indent=2)
    datos.save(DESTINO_CENSO, calcular_censo_electrico(e), ensure_ascii=False, indent=2)
    print('Guardados los resultados del Bloque 4.2b')

if __name__ == '__main__':
    main()
