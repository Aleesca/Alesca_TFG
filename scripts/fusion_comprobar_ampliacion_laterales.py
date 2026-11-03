"""Acceso ampliado de ALB225 estándar: dominios rectos y extremo+Y inclinado."""
import hashlib
import json
import math
from pathlib import Path
import adsk.core
import adsk.fusion
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    app=adsk.core.Application.get();initial=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    def box(lo,hi):
        return tm.createBox(adsk.core.OrientedBoundingBox3D.create(
            adsk.core.Point3D.create(*[(a+b)/20 for a,b in zip(lo,hi)]),
            adsk.core.Vector3D.create(1,0,0),adsk.core.Vector3D.create(0,1,0),
            *[(b-a)/10 for a,b in zip(lo,hi)]))
    source=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    domains=[{'id':'recto_menosY_ampliado','lado':-1,'x_mm':[-560,-50],
              'z_mm':[8.1,62.5],'angulo_hacia_masX_grados':0,'salida_mm':40},
             {'id':'recto_masY_ampliado','lado':1,'x_mm':[-513.9,-50],
              'z_mm':[8.1,62.5],'angulo_hacia_masX_grados':0,'salida_mm':40},
             {'id':'extremo_masY_inclinado','lado':1,'x_mm':[-563.3,-513.9],
              'z_mm':[40,62.5],'angulo_hacia_masX_grados':60,'salida_mm':54}]
    results=[]
    for item in source['fuentes']:
        p=ROOT/item['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        bodies=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(bodies)==1 and bodies[0].faces.count==item['caras']
        assert abs(bodies[0].volume*1000-item['volumen_mm3'])<.1
        body=tm.copy(bodies[0]);doc.close(False)
        for domain in domains:
            side=domain['lado'];reach=domain['salida_mm']
            t=math.radians(domain['angulo_hacia_masX_grados']);sx=math.sin(t);cy=math.cos(t)
            x0,x1=domain['x_mm'];z0,z1=domain['z_mm'];parts=[]
            pad=.08 if not sx else 0
            pad_y=.0005 if not sx else 0
            for name,r,a,b in [('mango_transicion',3,7.5,reach-2.5),('HDC_hasta_gauge',31.5,reach-2.5,reach+87.5)]:
                hits=[]
                # Tramos1mm para inclinación; caja única exacta contenedora para normal.
                spans=[(a+j,min(a+j+1,b)) for j in range(math.ceil(b-a))] if sx else [(a,b+109.999)]
                for u,v in spans:
                    xx=[x0+u*sx,x0+v*sx,x1+u*sx,x1+v*sx]
                    yy=[92.501+u*cy,92.501+v*cy]
                    y0=min(yy)-r*sx-pad_y;y1=max(yy)+r*sx+pad_y
                    lo=[min(xx)-r*cy-pad,y0 if side==1 else -y1,z0-r-pad]
                    hi=[max(xx)+r*cy+pad,y1 if side==1 else -y0,z1+r+pad]
                    probe=box(lo,hi)
                    assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                    volume=probe.volume*1000 if probe.faces.count else 0
                    if volume>.001:
                        bb=probe.boundingBox
                        hits.append({'tramo_desde_centro_esfera_mm':[u,v],'volumen_envolvente_mm3':volume,
                            'caja_obstaculo_mm':[[v*10 for v in bb.minPoint.asArray()],[v*10 for v in bb.maxPoint.asArray()]]})
                        break
                parts.append({'parte':name,'libre':not hits,'intersecciones':hits})
            # Esfera/retirada normal: solo comprobar sólido final, preforma es corte.
            active=None
            if item==source['fuentes'][1]:
                lo=[x0-2.5-pad,90.001-pad_y if side==1 else -205-pad_y,z0-2.5-pad]
                hi=[x1+2.5+pad,205+pad_y if side==1 else -90.001+pad_y,z1+2.5+pad]
                probe=box(lo,hi)
                assert tm.booleanOperation(probe,body,adsk.fusion.BooleanTypes.IntersectionBooleanType)
                active=probe.volume*1000 if probe.faces.count else 0
            results.append({'estado':item['cuerpo'],'dominio':domain['id'],'partes':parts,
                            'activa_retirada_normal_invasion_final_mm3':active})
    assert app.activeDocument==initial
    out={'script':'scripts/fusion_comprobar_ampliacion_laterales.py','fuentes':source['fuentes'],
         'dominios':domains,'resultados':results,
         'sensibilidad_acceso_recto':{'pad_xz_mm':.08,'pad_y_mm':.0005,
            'alcance':'Expansion conservadora para sensibilidad del modelo direccional de viga; no tolerancia certificada ni error real acotado.'},
         'delimitacion':'Ampliar hasta z72.8 o extremos x-563.3/-47.1 invadia cajas del final (activa hasta195.982mm3). Se conserva z62.5 y limitesX comprobados. Extremo inclinado elevado a z40 para separar HDC de suelo; no representa acceso al extremo inferior.',
         'metodo':'Cajas superiores de cilindros por tramos axiales1mm para eje inclinado hacia+X; contenedoras del barrido XZ y retirada hasta punta200 para eje normal. Activa esfera y retirada normal probadas por caja en final. No incluye recorrido de orientacion, amarre ni cabezal. Cajas intersectadas no prueban colision exacta.',
         'limites':'Prueba de corte nominal a punta90.001; inclinación haciaX no acreditada con el modelo de fuerza meridiano de eje normal. Aproximacion/retirada del conjunto inclinado no cubierta por prueba estática de partes no cortantes.'}
    (ROOT/'data/fabricacion/ampliacion-acceso-laterales-fusion.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(results))
