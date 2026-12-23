#!/usr/bin/env bash
# Starts the local picture maker (ComfyUI, this PC only) without its window and with the least memory (2026-12-23: with
# its own settings it held 28.7 GB of 32). Stop it by ending this command.
cd "$LOCALAPPDATA/Comfy-Desktop/ComfyUI-Installs/ComfyUI" || exit 1
yaml=$(cygpath -m "$(ls "$APPDATA/Comfy Desktop/instance-model-paths/"*.yaml | head -1)")
shared=$(cygpath -m "$LOCALAPPDATA/Comfy-Desktop/ComfyUI-Shared")
exec ./ComfyUI/.venv/Scripts/python.exe -s ComfyUI/main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch \
  --disable-pinned-memory --fast-disk --cache-ram 8 14 --extra-model-paths-config "$yaml" \
  --input-directory "$shared/input" --output-directory "$shared/output"
