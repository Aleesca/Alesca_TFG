"""Entrada Fusion para el desbaste con paso1.8 y reserva nominal0.7mm."""
import importlib.util
from pathlib import Path

ROOT=Path('G:/Mi unidad/00_Mecanica/00_TFG')


def run(_context: str):
    spec=importlib.util.spec_from_file_location('barrido_alb225',ROOT/'scripts/fusion_recorrido_alb225_laterales.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.execute(1.8,'data/fabricacion/recorrido-alb225-paso-18-fusion.json',(91.5,91.0,90.7),True)
