"""Planeado ideal Ø27 con tramos Z60 seguido de la misma retirada EDM geométrica.

Requiere el SAT temporal observado tras la medición, con la huella registrada.
Una nueva exportación puede cambiar la huella aunque conserve geometría y
requiere un cotejo independiente. No guarda los documentos abiertos.
"""
import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path
import adsk.core
import adsk.fusion

ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    metadata=json.loads((ROOT/'data/fabricacion/planeado-27-edm-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    for entry in metadata['entradas_sha256']:
        assert hashlib.sha256((ROOT/entry['archivo']).read_bytes()).hexdigest()==entry['sha256'], entry['archivo']
    reference_sat=Path(tempfile.gettempdir())/'culata_edm_original.sat'
    assert reference_sat.is_file(), 'Falta el SAT temporal observado; una nueva exportacion requiere cotejo independiente'
    assert hashlib.sha256(reference_sat.read_bytes()).hexdigest()==metadata['referencia_sat_temporal']['sha256_observado_posteriormente'], 'El SAT temporal no coincide con el observado tras la medicion'
    app=adsk.core.Application.get(); current=app.activeDocument
    tm=adsk.fusion.TemporaryBRepManager.get()
    union=adsk.fusion.BooleanTypes.UnionBooleanType
    difference=adsk.fusion.BooleanTypes.DifferenceBooleanType
    intersection=adsk.fusion.BooleanTypes.IntersectionBooleanType
    source=json.loads((ROOT/'data/fabricacion/reserva-laterales-fusion.json').read_text(encoding='utf-8-sig'))
    bodies=[]
    for item in source['fuentes']:
        p=ROOT/item['archivo'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
        doc=app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(p)))
        design=adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))
        found=[b for c in design.allComponents for b in c.bRepBodies]
        assert len(found)==1 and found[0].faces.count==item['caras']
        assert abs(found[0].volume*1000-item['volumen_mm3'])<.1
        bodies.append(tm.copy(found[0]));current.activate()
    spec=importlib.util.spec_from_file_location('compare_edm',ROOT/'scripts/fusion_comparar_alternativa_lateral.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    stock,final=bodies
    basal=m.box([-1000,-500,-100],[100,500,0])
    assert tm.booleanOperation(stock,basal,difference)
    initial=tm.copy(stock)
    initial_volume=stock.volume*1000

    def swept_strip(side,z,x0,x1):
        y0,y1=sorted((side*90.001,side*92))
        result=m.box([x0,y0,z-13.5],[x1,y1,z+13.5])
        for x in (x0,x1):
            a=adsk.core.Point3D.create(x/10,y0/10,z/10)
            b=adsk.core.Point3D.create(x/10,y1/10,z/10)
            cylinder=tm.createCylinderOrCone(a,1.35,b,1.35)
            assert tm.booleanOperation(result,cylinder,union)
        return result

    steps=[]
    for side in (-1,1):
        for z,x0,x1 in [(20,-540,-80),(40,-540,-80),(60,-540,-347),(60,-293,-84)]:
            cutter=swept_strip(side,z,x0,x1)
            protected=tm.copy(cutter)
            assert tm.booleanOperation(protected,final,intersection)
            collision=protected.volume*1000 if protected.faces.count else 0
            assert collision<.001
            before=stock.volume*1000
            assert tm.booleanOperation(stock,cutter,difference)
            steps.append({'lado':side,'z_centro_mm':z,'centros_x_mm':[x0,x1],'volumen_retirado_mm3':before-stock.volume*1000,
                          'interseccion_nominal_mm3':collision})
    volume_cnc=stock.volume*1000
    m.etiqueta='planeado_27_z60'
    m.inspect(stock,final,initial,{})
    temp=Path(tempfile.gettempdir())
    edm=json.loads((temp/'culata_edm_planeado_27_z60.json').read_text(encoding='utf-8'))
    comparison=json.loads((ROOT/'data/fabricacion/alternativa-sin-acabado-lateral-fusion.json').read_text(encoding='utf-8-sig'))
    ref=tm.createFromFile(str(reference_sat))
    new=tm.createFromFile(str(temp/'culata_edm_planeado_27_z60.sat'))
    assert ref and new and ref.count==1 and new.count==1
    ref=ref.item(0);new=new.item(0)
    assert abs(ref.volume*1000-comparison['original']['volumen_final_edm_ideal_mm3'])<.001
    ref_only=tm.copy(ref); new_only=tm.copy(new)
    assert tm.booleanOperation(ref_only,new,difference)
    assert tm.booleanOperation(new_only,ref,difference)
    result={'version_fusion':app.version,'fuentes':source['fuentes'],
       'volumen_inicial_base_planeada_mm3':initial_volume,'pasos_planeado_ideal':steps,
       'volumen_tras_planeado_mm3':volume_cnc,'volumen_retirada_planeado_mm3':initial_volume-volume_cnc,
       'estados_edm_ideales':edm['estados_edm_ideales'],
       'volumen_final_edm_mm3':edm['volumen_despues_EDM_ideal_mm3'],
       'volumen_retirada_edm_mm3':volume_cnc-edm['volumen_despues_EDM_ideal_mm3'],
       'contactos_finales':edm['contactos_conservados_tras_edm'],
       'comparacion_final_mm3':{'referencia_menos_alternativa':ref_only.volume*1000 if ref_only.faces.count else 0,
                                'alternativa_menos_referencia':new_only.volume*1000 if new_only.faces.count else 0},
       'limites':'El cilindro representa volumen maximo ideal, no filos ni herramienta real. EDM usa prismas objetivos, R6 y conductores ideales de la ficha previa; la diferencia booleana compara contra el SAT temporal de referencia. No comprueba barrido de conductores en este nuevo estado, proceso, estabilidad, rugosidad, ni conformidad fisica.'}
    (temp/'culata_planeado_27_z60_y_edm.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result))
