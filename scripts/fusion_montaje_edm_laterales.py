"""Montaje funcional EDM, cuatro poses, aproximación continua y envolvente de ram."""
import hashlib
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app=adsk.core.Application.get();initial=app.activeDocument;tm=adsk.fusion.TemporaryBRepManager.get()
    def box(lo,hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))
    def cylinder(start,end,r):
        return tm.createCylinderOrCone(adsk.core.Point3D.create(*[v/10 for v in start]),r/10,
            adsk.core.Point3D.create(*[v/10 for v in end]),r/10)
    def overlap(a,b):
        probe=tm.copy(a);assert tm.booleanOperation(probe,b,adsk.fusion.BooleanTypes.IntersectionBooleanType)
        return probe.volume*1000 if probe.faces.count else 0
    spec=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    source_bodies=[]
    for item in spec['fuentes']:
        p=ROOT/item['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in d.allComponents for b in c.bRepBodies]
        assert len(bodies)==1 and bodies[0].faces.count==item['caras']
        source_bodies.append(tm.copy(bodies[0]));doc.close(False)
    assert tm.booleanOperation(source_bodies[0],box([-1000,-500,-100],[100,500,0]),adsk.fusion.BooleanTypes.DifferenceBooleanType)
    fixture=json.loads((ROOT/'data/fabricacion/amarre-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    u=fixture['util_funcional']
    fixed=[box(*u['placa_caja_mm']),box(*u['puente_caja_mm']),*[box(*p) for p in u['columnas_cajas_mm']]]
    for c in fixture['resultados'][0]['aprietes_elegidos']:
        x,y,z=c['centro_mm']
        fixed.extend([cylinder([x,y,-20],[x,y,0],6),cylinder([x,y,z],[x,y,120],6)])
    stand_boxes=[([-780,-150,-65],[-750,150,155]),([100,-150,-65],[130,150,155]),
                 ([-750,-100,-65],[100,-70,-45]),([-750,70,-65],[100,100,-45])]
    stand=[box(*p) for p in stand_boxes]
    for b in stand:
        assert overlap(b,source_bodies[0])<.001
    electrodes=json.loads((ROOT/'data/fabricacion/electrodos-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    poses=[]
    for row in electrodes['resultados']:
      side=row['lado']
      for name in ('principal','superior_oblicuo'):
        source=row[name];p=ROOT/source['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==source['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createSTEPImportOptions(str(p)))
        d=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bs=[b for c in d.allComponents for b in c.bRepBodies];assert len(bs)==1
        electrode=tm.copy(bs[0]);cg=bs[0].getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy).centerOfMass
        assert abs(electrode.volume*1000-source['volumen_mm3'])<.1
        doc.close(False)
        angle=0 if name=='principal' else 45
        t=math.radians(angle);co=math.cos(t);si=math.sin(t);direction=[0,side*co,-si]
        end=tm.copy(electrode);tr=adsk.core.Matrix3D.create();tr.translation=adsk.core.Vector3D.create(0,side*2*co,-2*si)
        assert tm.transform(end,tr)
        initial_overlap=overlap(end,source_bodies[0]);assert initial_overlap<.001
        swept=tm.copy(electrode);assert tm.booleanOperation(swept,end,adsk.fusion.BooleanTypes.UnionBooleanType)
        if name=='superior_oblicuo':assert abs(swept.volume/electrode.volume-(1+20/(110/co)))<1e-6
        invasion=overlap(swept,source_bodies[1]);assert invasion<.001
        fixture_hits=[overlap(swept,b) for b in fixed+stand];assert max(fixture_hits)<.001
        rear_y=side*200.011;rear_z=cg.z*10-(55*math.tan(t));rear_x=cg.x*10
        plate=box([rear_x-300,min(rear_y,rear_y+side*8),rear_z-50],
                  [rear_x+300,max(rear_y,rear_y+side*8),rear_z+50])
        shank_start=[rear_x,rear_y+side*8,rear_z]
        gauge=[a+120*v for a,v in zip(shank_start,direction)]
        shank=cylinder(shank_start,gauge,25)
        head=cylinder([a-100*v for a,v in zip(gauge,direction)],
                      [a+200*v for a,v in zip(gauge,direction)],150)
        noncut=[]
        for part,b in [('placa_electrodo',plate),('mango',shank),('cabezal_requisito',head)]:
            maximum=max(overlap(b,o) for o in source_bodies+fixed+stand)
            assert maximum<.001,(side,name,part,maximum)
            noncut.append({'parte':part,'max_interseccion_mm3':maximum})
        corners=[[x,y,z] for x in (-780,130) for y in (-150,150) for z in (-65,155)]
        world_y=[-si*y-side*co*z for x,y,z in corners]
        world_z=[side*co*y-si*z for x,y,z in corners]
        shift_z=20-min(world_z)
        height=max(world_z)+shift_z
        gauge_height=side*co*gauge[1]-si*gauge[2]+shift_z
        # 600mm es aqui requisito de admision de la interfaz propia.
        # La cota comercial150/600 incluye C-Axis Eco+System3RMacro;
        # no demuestra esta cadena axial ni autoriza un mandril automatico25kg.
        assert height<410 and gauge_height<600 and gauge_height-100>height
        assert source['volumen_mm3']*8.96e-6+600*100*8*7.85e-6+math.pi*25**2*120*7.85e-6+.5<50
        # Continuidad de las partes posteriores: placa/mango se alejan en Y;
        # el ram queda entero por encima del montaje en Zmáquina y asciende20.
        poses.append({'lado':side,'dominio':name,'inclinacion_grados':angle,
            'matriz_rotacion_filas':[[1,0,0],[0,-si,-side*co],[0,side*co,-si]],
            'traslacion_maquina_mm':[325,-(min(world_y)+max(world_y))/2,shift_z],
            'envolvente_montaje_mm':[910,max(400,max(world_y)-min(world_y)),height],
            'altura_interfaz_ram_mm':gauge_height,'holgura_axial_cabezal_montaje_mm':gauge_height-100-height,
            'invasion_final_barrido_electrodo_mm3':invasion,'max_interseccion_util_barrido_mm3':max(fixture_hits),
            'interseccion_preforma_estacion20_mm3':initial_overlap,
            'partes_no_cortantes':noncut,'masa_cobre_hipotesis_kg':source['volumen_mm3']*8.96e-6,
            'portaelectrodo_hipotesis_kg':600*100*8*7.85e-6+math.pi*25**2*120*7.85e-6+.5})
    assert app.activeDocument==initial
    out={'script':'scripts/fusion_montaje_edm_laterales.py','fuentes_cad':spec['fuentes'],
        'electrodos':'data/fabricacion/electrodos-laterales-fusion.json','poses':poses,
        'bastidor_funcional':{'columnas_y_travesanos_cajas_locales_mm':stand_boxes,
            'base_maquina_mm':[910,400,20],'mesa_nominal_mm':[750,600],
            'voladizo_base_sobre_mesa_X_mm':80,
            'montaje':'Bastidor propio con cassette del CUL-LAT-DESB; dos apoyos extremos y travesanos sobre cara trasera del plato original. La pieza conserva sus tres pares de contactos y aprietes. Reubicar cassette completo fuera del tanque y fijar en cunas de las cuatro orientaciones; palpar A/plano basal y extremo, sin relocalizar contra crestas laterales. Anclajes y resistencia no certificados.'},
        'envolvente_cabezal_funcional':{'diametro_mm':300,'proyeccion_frontal_desde_interfaz_mm':100,'longitud_trasera_mm':200,
            'procedencia':'Requisito de admision del equipo/portaelectrodo, no CAD ni cota comercial GF. Debe comprobarse contra geometria del suministrador antes de adoptar el equipo.'},
        'continuidad':'Electrodo oblicuo prisma; principal con frente R6 conformado: cada seccion XZ es un intervalo Y continuo hasta el dorso. Union de posiciones0/20 da exactamente barrido0..20 por solape axial mayor20mm. Placa y mango posteriores separados porY y se alejan; cabezal separado de todo el montaje porZmaquina y asciende. No se gira el montaje con electrodo insertado: transferencia fuera del tanque.',
        'maquina_propuesta':{'modelo':'GF FORM P600','fuente':'https://www.peakedm.com/uploaded/files/AgieCharmilles/agiecharmilles-form-p-350-600-900_en.pdf?direct=1',
            'fuente_catalogo_id':'2ec4e4273a6f5dc41db539898dfc304d78a0f84f4cf07646d6c02a5a2da64918',
            'paginas_impresas':[20,21],
            'pieza_max_mm':[1040,730,410],'electrodo_max_kg':50,'pieza_max_kg':1600,'distancia_mesa_cabezal_mm':[150,600],
            'condicion_distancia':'Pagina20: With C-Axis Eco + System3RMacro. No transferible sin comprobar cadena axial de interfaz propia.',
            'mandril_automatico_eje_C':{'Standard_max_electrodo_kg':25,'Accura_max_electrodo_kg':25,
                'Standard_inercia_max_kg_cm2':2000,'Accura_inercia_max_kg_cm2':5000,
                'seleccionado':False,'motivo':'Conjunto principal conformado supera25kg (masa vigente en poses). Se conserva interfaz propia no rotativa con cambio manual; no se acredita conexion comercial.'},
            'generador':{'tipo':'ISPG','corriente_max_A':80,'corriente_opcional_A':140,
                'alcance':'Capacidades de catalogo, no corriente seleccionada ni tecnologia para T5/cobre.'},
            'lavado_catalogo':{'capacidad_dielectrico_l':700,'inyecciones':'2 laterales,1 a traves de pieza,1 a traves de electrodo,1 aspiracion',
                'seis_salidas_multicavidad':'Opcional; no dimensiona lavado del electrodo propuesto.'},
            'alcance':'Comparacion de capacidad general50kg con interfaz propia funcional no rotativa, no configuracion comercial homologada ni tecnologia EDM para T5. Mandriles automaticos25kg excluidos; limite axial600mm sigue siendo requisito de admision, no compatibilidad demostrada.'},
        'limites':'Cobre8.96g/cm3 y acero7.85g/cm3 como hipotesis de masa. Interfaz/mango propio funcional; sin certificacion de retencion o rigidez. Gap, desgaste y tasa de descarga no se obtienen de esta geometria.'}
    (ROOT/'data/fabricacion/montaje-edm-laterales-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(poses))


