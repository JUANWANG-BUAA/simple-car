import type { ProcessInfo, SensorNodeInfo } from '@/types'

export function createStoppedProcess(name: string): ProcessInfo {
  return {
    pid: null,
    pgid: null,
    name,
    alive: false,
    start_time: null
  }
}

export function createDefaultNodes(): Record<string, SensorNodeInfo> {
  return {
    sensorgps: {
      name: 'sensorgps',
      package: 'sensorgps',
      launch: 'sensorgps.launch',
      status: 'stopped',
      process: createStoppedProcess('sensorgps'),
      topics: []
    },
    camera_publisher: {
      name: 'camera_publisher',
      package: 'opencv_camera_publisher',
      launch: 'camera_publisher.launch',
      status: 'stopped',
      process: createStoppedProcess('camera_publisher'),
      topics: []
    },
    zed2: {
      name: 'zed2',
      package: 'zed_wrapper',
      launch: 'zed2.launch',
      status: 'stopped',
      process: createStoppedProcess('zed2'),
      topics: []
    },
    camera_compress: {
      name: 'camera_compress',
      package: 'opencv_camera_publisher',
      launch: 'camera_compress.launch',
      status: 'stopped',
      process: createStoppedProcess('camera_compress'),
      topics: []
    },
    livox: {
      name: 'livox',
      package: 'livox_ros_driver2',
      launch: 'rviz_HAP.launch',
      status: 'stopped',
      process: createStoppedProcess('livox'),
      topics: []
    }
  }
}
