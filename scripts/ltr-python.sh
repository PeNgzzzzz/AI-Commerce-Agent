#!/usr/bin/env bash
# Use the same OpenMP runtime for torch and LightGBM in this process on macOS.
set -euo pipefail
python="${LTR_PYTHON:-.venv/bin/python}"
if [[ "$OSTYPE" == darwin* ]]; then
  torch_lib="$("$python" -c 'import sysconfig; print(sysconfig.get_path("platlib") + "/torch/lib")')"
  if [[ -f "$torch_lib/libomp.dylib" ]]; then
    export DYLD_LIBRARY_PATH="$torch_lib${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
  fi
fi
exec "$python" "$@"
