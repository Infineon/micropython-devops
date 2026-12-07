#!/usr/bin/env bash
# Build release assets: a zip of compiled .mpy files and/or a source archive.
# Usage (inside the repo): build_release_assets.sh <source-dir> <tag> <output-dir> [assets]
# assets: comma-separated list of "mpy" and "source" (default: mpy)
# Set MPY_MARCH (e.g. armv7emsp) to compile @micropython.native/viper code.
set -euo pipefail

source_dir="$1"
tag="$2"
dist="$3"
assets="${4:-mpy}"
march_args=()
[ -n "${MPY_MARCH:-}" ] && march_args=("-march=$MPY_MARCH")

name="$(basename "${GITHUB_REPOSITORY:-$PWD}")"
mkdir -p "$dist"
dist="$(cd "$dist" && pwd)"

build_source() {
  git archive --format=zip --prefix="$name-$tag/" -o "$dist/$name-$tag-source.zip" HEAD
}

build_mpy() {
  local build count=0 file rel
  build="$(mktemp -d)"

  while IFS= read -r -d '' file; do
    count=$((count + 1))
    rel="${file#"$source_dir"/}"
    mkdir -p "$build/$(dirname "$rel")"
    mpy-cross "${march_args[@]}" -o "$build/${rel%.py}.mpy" "$file"
  done < <(find "$source_dir" -name '*.py' -not -path '*/.*' -not -path '*/venv/*' \
    -not -path '*/examples/*' -not -path '*/tests/*' -print0)

  if [ "$count" -eq 0 ]; then
    echo "::error::No .py files found in $source_dir"
    rm -rf "$build"
    exit 1
  fi

  (cd "$build" && zip -qr "$dist/$name-$tag-mpy.zip" .)
  rm -rf "$build"
}

for asset in ${assets//,/ }; do
  case "$asset" in
    mpy) build_mpy ;;
    source) build_source ;;
    *) echo "::error::Unknown asset type: $asset"; exit 1 ;;
  esac
done

ls -l "$dist"
