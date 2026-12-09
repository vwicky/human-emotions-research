#!/bin/bash
# Link the course worlds and assets into a PX4-Autopilot checkout, so `make px4_sitl gz_<model>`
# can start them with PX4_GZ_WORLD=course_<variant>_<level>. The worlds already contain the
# drone (model x500_fpv, named x500_fpv_0); PX4 attaches to it with PX4_GZ_MODEL_NAME=x500_fpv_0.
# Usage: experiment/sim/install.sh [path to PX4-Autopilot]   (default ~/tools/PX4-Autopilot)
set -e
PX4="${1:-$HOME/tools/PX4-Autopilot}"
HERE="$(cd "$(dirname "$0")" && pwd)"
GZ="$PX4/Tools/simulation/gz"
[ -d "$GZ/worlds" ] || { echo "not a PX4 checkout: $PX4"; exit 1; }

for world in "$HERE"/worlds/course_*.sdf; do
	ln -sfn "$world" "$GZ/worlds/$(basename "$world")"
done
ln -sfn "$HERE/models/course_assets" "$GZ/models/course_assets"
ln -sfn "$HERE/models/x500_fpv" "$GZ/models/x500_fpv"
echo "linked $(ls "$HERE"/worlds/course_*.sdf | wc -l | tr -d ' ') worlds and course_assets into $GZ"
