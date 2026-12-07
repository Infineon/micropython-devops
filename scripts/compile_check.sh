#!/usr/bin/env bash
# Compile every .py file under a directory with mpy-cross; exit 1 on any failure.
# Usage: compile_check.sh [source-dir]   (default: .)
# Set MPY_MARCH (e.g. armv7emsp) to compile @micropython.native/viper code.
set -u

source_dir="${1:-.}"
march_args=()
[ -n "${MPY_MARCH:-}" ] && march_args=("-march=$MPY_MARCH")
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT

status=0
count=0
while IFS= read -r -d '' file; do
  count=$((count + 1))
  echo "::group::$file"
  mpy-cross "${march_args[@]}" -o "$out/out.mpy" "$file" || { echo "::error file=$file::mpy-cross failed"; status=1; }
  echo "::endgroup::"
done < <(find "$source_dir" -name '*.py' -not -path '*/.*' -not -path '*/venv/*' -print0)

if [ "$count" -eq 0 ]; then
  echo "::error::No .py files found in $source_dir"
  exit 1
fi
exit "$status"
