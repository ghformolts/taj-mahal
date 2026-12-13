#!/bin/zsh
cd "$(dirname "$0")"
if command -v blender >/dev/null 2>&1; then
  blender blender/Taj_Mahal.blend
else
  open -a Blender blender/Taj_Mahal.blend
fi
