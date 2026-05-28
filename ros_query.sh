#!/usr/bin/env bash
set -eo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROS_SETUP="${SIMPLECAR_SENSOR_ROS_PATH:-/opt/ros/melodic/setup.bash}"
ROS_WS_SRC="${SIMPLECAR_SENSOR_WORKSPACE:-${ROOT_DIR}/../code/src}"
ROS_WS_ROOT="$(cd "${ROS_WS_SRC}/.." && pwd)"

if [[ -z "${ROS_DISTRO+x}" ]]; then
  ROS_DISTRO=""
fi
if [[ -z "${ROS_MASTER_URI+x}" ]]; then
  ROS_MASTER_URI=""
fi
if [[ -z "${ROS_VERSION+x}" ]]; then
  ROS_VERSION=""
fi

source "${ROS_SETUP}"
source "${ROS_WS_ROOT}/devel/setup.bash"

echo "[ros-query] nodes"
rosnode list | grep -E 'gimbal_lift_bridge|kitti_recorder|rosout|sensor|livox|camera|zed|gps' || true

echo
echo "[ros-query] simplecar topics"
rostopic list | grep '^/simplecar/' || true

echo
echo "[ros-query] gimbal sample"
rostopic echo -n 1 /simplecar/gimbal_attitude 2>/dev/null || true

echo
echo "[ros-query] lift sample"
rostopic echo -n 1 /simplecar/lift_height 2>/dev/null || true
