# ROS Bridge Py2

Python 2.7 ROS publisher sidecar sources for the SimpleCar gimbal/lift bridge.

This directory is kept inside the main repository so the bridge logic can be
versioned together with the Python 3 backend.

Current deployment boundary:

- `simple-car` owns the Python 3 runtime and this Python 2 sidecar
- the industrial PC keeps its existing external catkin workspace
- `kitti_recorder` changes stay in that external workspace instead of being
  vendored into `simple-car`

For the current VM and industrial-PC procedure, read:

- `../ROS_BRIDGE_DEPLOYMENT.md`
- `../docs/ROS_BRIDGE_MIN_DEPLOYMENT.md`
