# Dummy Sensor Validation

This document describes the isolated ROS dummy sensor package used to validate
SimpleCar's sensor query and stop logic without touching production launches.

## Package Location

- `ros_dummy/simplecar_dummy_sensors/`

## Simulated Nodes

- `sensorgps`
- `camera_publisher`
- `camera_compress`
- `zed2`
- `livox`
- `sensor_health`

## Simulated Topics

- `/gps/fix`
- `/gps/vel`
- `/gps/navsat`
- `/sensorgps`
- `/camera/image_raw`
- `/camera/image_raw/compressed`
- `/camera/camera_info`
- `/camera_publisher/camera/image/compressed`
- `/camera_compress/status`
- `/left/compressed`
- `/right/compressed`
- `/livox/lidar`
- `/livox/imu`
- `/sensor_health`

## WSL Setup

Copy or link the package into a catkin workspace, then build:

```bash
cd ~/catkin_ws/src
ln -s /mnt/f/SimpleCar/ros_dummy/simplecar_dummy_sensors simplecar_dummy_sensors
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## Launch

```bash
roslaunch simplecar_dummy_sensors dummy_sensors.launch
```

The package also provides per-node launches:

- `dummy_gps.launch`
- `dummy_camera_publisher.launch`
- `dummy_camera_compress.launch`
- `dummy_zed2.launch`
- `dummy_livox.launch`
- `dummy_health.launch`

## Frontend Validation Profile

To drive the dummy sensors through the existing frontend Start/Stop buttons,
start the backend in WSL with:

```bash
export SIMPLECAR_SENSOR_PROFILE=dummy
export SIMPLECAR_SENSOR_WORKSPACE=$HOME/catkin_ws/src
export SIMPLECAR_SENSOR_ROS_PATH=/opt/ros/melodic/setup.bash
```

Then launch the backend from the same shell after sourcing ROS and the catkin workspace.
Keep `SIMPLECAR_SENSOR_ROS_PATH` pointed at `setup.bash`: the backend launches
ROS subprocesses through `bash -c`, even when your interactive shell is zsh.
Per-process ROS launch output is written under `log_file/sensor_processes/`.

## Quick Checks

```bash
rosnode list
rostopic list
rostopic hz /gps/fix
rostopic echo -n 1 /sensor_health
```

## Stop Validation

After launching the dummy graph, validate SimpleCar's stop path by checking:

```bash
rosnode list
ps -ef | grep -E "roscore|roslaunch|sensorgps|camera_publisher|zed2|livox|sensor_health" | grep -v grep
```
