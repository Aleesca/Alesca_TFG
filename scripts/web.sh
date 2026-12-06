#!/usr/bin/env bash
set -euo pipefail

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(CDPATH= cd -- "$script_dir/.." && pwd -P)"
web_dir="$repo_root/web"

modo="${1:-dev}"
shift || true

port=""
while [ "$#" -gt 0 ]; do
  case "$1" in
    --port)
      shift
      if [ "$#" -eq 0 ] || ! [[ "$1" =~ ^[0-9]+$ ]] || [ "$1" -lt 1024 ] || [ "$1" -gt 65535 ]; then
        echo "Error: --port requiere un número entre 1024 y 65535." >&2
        exit 2
      fi
      port="$1"
      shift
      ;;
    *)
      echo "Uso: $0 [dev|preview|build|verify|lint|format] [--port <1024-65535>]" >&2
      exit 2
      ;;
  esac
done

case "$modo" in
  dev|preview|build|verify|lint|format) ;;
  *)
    echo "Uso: $0 [dev|preview|build|verify|lint|format] [--port <1024-65535>]" >&2
    exit 2
    ;;
esac

if ! command -v pnpm >/dev/null 2>&1; then
  echo "Error: se requiere pnpm instalado en el sistema." >&2
  exit 1
fi

if [ ! -d "$web_dir/node_modules" ]; then
  pnpm --dir "$web_dir" install --frozen-lockfile
fi

port_args=()
if [ -n "$port" ]; then
  port_args=(--port "$port")
fi

case "$modo" in
  dev)
    exec pnpm --dir "$web_dir" exec astro dev --host 127.0.0.1 --open "${port_args[@]}"
    ;;
  preview)
    pnpm --dir "$web_dir" run build
    exec pnpm --dir "$web_dir" exec astro preview --host 127.0.0.1 --open "${port_args[@]}"
    ;;
  lint)
    exec pnpm --dir "$web_dir" run lint
    ;;
  format)
    (cd "$repo_root" && exec "$web_dir/node_modules/.bin/oxfmt" --write .)
    ;;
  verify)
    pnpm --dir "$web_dir" run lint
    (cd "$repo_root" && "$web_dir/node_modules/.bin/oxfmt" --check .)
    exec pnpm --dir "$web_dir" run verify
    ;;
  build)
    exec pnpm --dir "$web_dir" run build
    ;;
esac
