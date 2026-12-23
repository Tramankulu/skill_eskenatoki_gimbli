#!/usr/bin/env bash
set -euo pipefail
root="$(realpath "${1:?Usage: run_pipeline.sh PROJECT_DIR}")"
test -f "$root/source/scene.json"
python3 "$root/source/check_scene.py"
mkdir -p "$root/preview"
blender -b -t 8 --python-exit-code 1 -P "$root/source/build_street.py" -- "$root"
python3 "$root/source/prepare_glb.py"
python3 "$root/source/validate.py"
blender -b -t 8 --python-exit-code 1 -P "$root/source/render_export.py" -- "$root"
