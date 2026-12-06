#!/usr/bin/env bash
set -eu
script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
exec bash "$script_dir/uv.sh" run --locked python "$script_dir/infra/gestionar_fuentes.py" "$@"
