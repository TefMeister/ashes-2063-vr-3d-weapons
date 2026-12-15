#!/bin/sh
# The three cube thugs already in the game, rebuilt with the darker signal colours (Tefa 2026-12-15) and with and
# without their front picture (the game's own sprite, x8), side by side, for checking. All six builds at once.
#   sh build_thugs_darker.sh <out root> <folder with the Meshy .glb files> <refs folder>
# <out root>/<with picture|texture only>/<Vulture Thug|Vulture Thug - revolver|Vulture Outlaw>/ + build.log
OUT=$1; MESHY=$2; REFS=$3
HERE=$(cd "$(dirname "$0")/.." && pwd)
BLENDER=${BLENDER:-"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"}
for job in "thug|Vulture Thug|Vulture Thug - rigged with moves.glb|green" \
           "goon|Vulture Thug - revolver|Vulture Thug - rigged with moves.glb|green" \
           "red|Vulture Outlaw|Vulture Outlaw - rigged with moves.glb|red"; do
  IFS='|' read -r var name glb col <<EOF
$job
EOF
  for mode in "with picture" "texture only"; do
    d="$OUT/$mode/$name"; mkdir -p "$d"
    if [ "$mode" = "with picture" ]; then
      set -- --picture "$REFS/$name - front (game sprite x8).png"
    else
      set --
    fi
    "$BLENDER" -b --factory-startup --python "$HERE/vulture_thug/cube_thug.py" -- "$MESHY/$glb" "$d" "$var" \
      --anim "$MESHY/$glb" --dim "$col" "$@" > "$d/build.log" 2>&1 &
  done
done
wait
echo "all six done"
