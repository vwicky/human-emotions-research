#!/bin/bash
# Start PX4 SITL with Gazebo. Usage: px4-sim.sh [target] [world]   (defaults gz_x500, PX4 default world)
# Course worlds (course_*) contain their own drone x500_fpv_0; PX4 attaches to it
# and uses the X500 mono-camera airframe.
# HEADLESS=1 skips the Gazebo window (the pilot console shows the views).
# stdin is kept open but silent, so the PX4 shell waits instead of spinning.
cd ~/tools/PX4-Autopilot || exit 1
source .venv/bin/activate
ulimit -S -n 2048
target="${1:-gz_x500}"
if [ -n "$2" ]; then
	export PX4_GZ_WORLD="$2"
	case "$2" in course_*) export PX4_GZ_MODEL_NAME=x500_fpv_0; target=gz_x500_mono_cam ;; esac
fi
[ -n "$HEADLESS" ] && export HEADLESS
tail -f /dev/null | make px4_sitl "$target"
