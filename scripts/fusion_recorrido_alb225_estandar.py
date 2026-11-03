"""Desbaste y acabado estándar en dominios rectos comprobados de ambos lados."""
import importlib.util
from pathlib import Path
ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    spec=importlib.util.spec_from_file_location('barrido',ROOT/'scripts/fusion_recorrido_alb225_laterales.py')
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    m.execute(1.8,'data/fabricacion/recorrido-alb225-estandar-fusion.json',
        (91.5,91.,90.7,90.4,90.2,90.1,90.001),True,phases=[
            {'nombre':'desbaste','paso_mm':1.8,'puntas_mm':[91.5,91.,90.7]},
            {'nombre':'semiacabado_estandar','paso_mm':.6,'puntas_mm':[90.4,90.2,90.1],
             'lados':[-1],'limites_z_mm':[8.1,62.5]},
            {'nombre':'acabado_estandar','paso_mm':.18,'puntas_mm':[90.001],
             'lados':[-1],'limites_z_mm':[8.1,62.5]},
            {'nombre':'semiacabado_estandar','paso_mm':.6,'puntas_mm':[90.4,90.2,90.1],
             'lados':[1],'limites_z_mm':[8.1,62.5],'limites_x_mm':[-513.9,-50]},
            {'nombre':'acabado_estandar','paso_mm':.18,'puntas_mm':[90.001],
             'lados':[1],'limites_z_mm':[8.1,62.5],'limites_x_mm':[-513.9,-50]}])
