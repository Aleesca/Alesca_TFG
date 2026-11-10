#!/usr/bin/env bash

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(CDPATH= cd -- "$script_dir/.." && pwd -P)"

export UV_PROJECT_ENVIRONMENT="${XDG_DATA_HOME:-$HOME/.local/share}/uv/venvs/Alesca_TFG"
export PYTHONPATH="$repo_root/scripts:$repo_root/src${PYTHONPATH:+:$PYTHONPATH}"
cd -- "$repo_root" || exit $?
exec uv "$@"
