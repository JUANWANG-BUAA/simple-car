#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROS_SETUP="${SIMPLECAR_SENSOR_ROS_PATH:-/opt/ros/melodic/setup.bash}"
ROS_WS_SRC="${SIMPLECAR_SENSOR_WORKSPACE:-${ROOT_DIR}/../code/src}"
ROS_WS_ROOT="$(cd "${ROS_WS_SRC}/.." && pwd)"
CONDA_ACTIVATE="${SIMPLECAR_CONDA_ACTIVATE:-/home/juanwang/miniconda3/bin/activate}"
CONDA_ENV_NAME="${SIMPLECAR_CONDA_ENV:-car}"

if [[ ! -f "${ROS_SETUP}" ]]; then
  echo "[simplecar-start] missing ROS setup: ${ROS_SETUP}" >&2
  exit 1
fi

if [[ ! -f "${ROS_WS_ROOT}/devel/setup.bash" ]]; then
  echo "[simplecar-start] missing workspace setup: ${ROS_WS_ROOT}/devel/setup.bash" >&2
  exit 1
fi

source "${ROS_SETUP}"
source "${ROS_WS_ROOT}/devel/setup.bash"
set +u
source "${CONDA_ACTIVATE}" "${CONDA_ENV_NAME}"
set -u

export SIMPLECAR_HARDWARE_MODE="${SIMPLECAR_HARDWARE_MODE:-simulation}"
export SIMPLECAR_SENSOR_PROFILE="${SIMPLECAR_SENSOR_PROFILE:-dummy}"
export SIMPLECAR_SENSOR_WORKSPACE="${ROS_WS_SRC}"
export SIMPLECAR_SENSOR_BAG_PATH="${SIMPLECAR_SENSOR_BAG_PATH:-${ROS_WS_ROOT}/kitti_data}"
export SIMPLECAR_RECORD_BRIDGE_ENABLED="${SIMPLECAR_RECORD_BRIDGE_ENABLED:-1}"
export SIMPLECAR_PY2_EXECUTABLE="${SIMPLECAR_PY2_EXECUTABLE:-python2.7}"

echo "[simplecar-start] mode=${SIMPLECAR_HARDWARE_MODE} profile=${SIMPLECAR_SENSOR_PROFILE}"
echo "[simplecar-start] ros_workspace=${SIMPLECAR_SENSOR_WORKSPACE}"
echo "[simplecar-start] bag_path=${SIMPLECAR_SENSOR_BAG_PATH}"
echo "[simplecar-start] bridge_enabled=${SIMPLECAR_RECORD_BRIDGE_ENABLED} py2=${SIMPLECAR_PY2_EXECUTABLE}"

exec python "${ROOT_DIR}/main.py"
