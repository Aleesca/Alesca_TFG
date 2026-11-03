"""Reconstrucción nominal del residuo: desbaste, semiacabado y acabado recto.

No acredita Ra ni fuerza/estabilidad. Importaciones temporales sin guardar.
"""
import importlib.util
from pathlib import Path

ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    spec=importlib.util.spec_from_file_location('barrido_alb225',ROOT/'scripts/fusion_recorrido_alb225_laterales.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.execute(1.8,'data/fabricacion/acabado-alb225-fusion.json',
        (91.5,91.,90.7,90.4,90.2,90.1,90.001),True,phases=[
            {'nombre':'desbaste','paso_mm':1.8,'puntas_mm':[91.5,91.,90.7]},
            {'nombre':'semiacabado','paso_mm':.6,'puntas_mm':[90.4,90.2,90.1]},
            {'nombre':'acabado','paso_mm':.18,'puntas_mm':[90.001]}])
