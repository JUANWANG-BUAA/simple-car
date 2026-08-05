#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
API_BASE="${SIMPLECAR_API_BASE:-http://127.0.0.1:8000}"
MODE="${1:-full}"

usage() {
  cat <<'EOF'
Usage:
  tools/start_vm_ros_record_chain.sh start
  tools/start_vm_ros_record_chain.sh record
  tools/start_vm_ros_record_chain.sh full
  tools/start_vm_ros_record_chain.sh stop-record
  tools/start_vm_ros_record_chain.sh stop

This script assumes the SimpleCar backend is already running and uses the HTTP
API to trigger the backend-managed ROS graph.
EOF
}

call_api() {
  local path="$1"
  local curl_args=(-X POST)
  if [[ -n "${SIMPLECAR_AUTH_TOKEN:-}" ]]; then
    curl_args+=(-H "Authorization: Bearer ${SIMPLECAR_AUTH_TOKEN}")
  fi
  echo "[vm-record] POST ${API_BASE}${path}"
  curl --fail --silent --show-error "${curl_args[@]}" "${API_BASE}${path}"
  echo
}

case "${MODE}" in
  start)
    call_api "/api/sensors/start"
    ;;
  record)
    call_api "/api/sensors/record"
    ;;
  full)
    call_api "/api/sensors/start"
    sleep 2
    call_api "/api/sensors/record"
    ;;
  stop-record)
    call_api "/api/sensors/stop_record"
    ;;
  stop)
    call_api "/api/sensors/stop"
    ;;
  *)
    usage
    exit 1
    ;;
esac
