#!/usr/bin/env bash
set -euo pipefail

script_dir="$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
repo_root="$(CDPATH= cd -- "$script_dir/.." && pwd -P)"
web_dir="$repo_root/web"

if ! command -v pnpm >/dev/null 2>&1; then
  echo "Error: se requiere pnpm instalado en el sistema." >&2
  exit 1
fi

if [ ! -d "$web_dir/node_modules" ]; then
  pnpm --dir "$web_dir" install --frozen-lockfile
fi

modo="${1:-dev}"
shift || true

case "$modo" in
  dev)
    exec pnpm --dir "$web_dir" exec astro dev --open "$@"
    ;;
  completo)
    exec pnpm --dir "$web_dir" exec astro dev --open /completo "$@"
    ;;
  preview)
    pnpm --dir "$web_dir" run build
    exec pnpm --dir "$web_dir" exec astro preview --open "$@"
    ;;
  verify)
    exec pnpm --dir "$web_dir" run verify
    ;;
  build)
    exec pnpm --dir "$web_dir" run build
    ;;
  *)
    echo "Uso: $0 [dev|completo|preview|build|verify]" >&2
    exit 2
    ;;
esac
