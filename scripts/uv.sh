#!/usr/bin/env bash

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(CDPATH= cd -- "$script_dir/.." && pwd -P)"

export PYTHONPATH="$repo_root/scripts:$repo_root/scripts/infra:$repo_root/scripts/emplazamiento:$repo_root/scripts/definicion_piezas:$repo_root/scripts/fabricacion:$repo_root/scripts/fabricacion/amarres:$repo_root/scripts/distribucion_planta:$repo_root/scripts/plantilla:$repo_root/scripts/simulacion:$repo_root/src${PYTHONPATH:+:$PYTHONPATH}"
cd -- "$repo_root" || exit $?
exec uv "$@"
