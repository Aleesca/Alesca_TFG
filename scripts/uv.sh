#!/usr/bin/env bash

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(CDPATH= cd -- "$script_dir/.." && pwd -P)"

export PYTHONPATH="$repo_root/scripts:$repo_root/src${PYTHONPATH:+:$PYTHONPATH}"
cd -- "$repo_root" || exit $?
exec uv "$@"
