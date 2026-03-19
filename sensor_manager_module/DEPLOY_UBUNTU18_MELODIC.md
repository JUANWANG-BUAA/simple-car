# Ubuntu 18.04 + ROS Melodic 部署指南

## 目录

1. [环境要求](#环境要求)
2. [ROS Melodic 安装](#ros-melodic-安装)
3. [Workspace 编译](#workspace-编译)
4. [传感器管理器部署](#传感器管理器部署)
5. [可视化工具](#可视化工具)
6. [快速启动](#快速启动)
7. [常见问题](#常见问题)

---

## 环境要求

- **系统**: Ubuntu 18.04 (Bionic)
- **ROS版本**: Melodic Morenia
- **Python**: Python 3.6+
- **硬件**: NVIDIA Jetson 或普通PC

---

## ROS Melodic 安装

### 1. 添加ROS软件源

```bash
sudo sh -c 'echo "deb http://packages.ros.org/ros/ubuntu bionic main" > /etc/apt/sources.list.d/ros-latest.list'
sudo apt-key adv --keyserver 'hkp://keyserver.ubuntu.com:80' --recv-key C1CF6E31E6BADE8868B132FD3DBD3D818B7F433
```

### 2. 安装ROS Melodic

```bash
sudo apt update
sudo apt install ros-melodic-desktop-full
```

### 3. 初始化rosdep

```bash
sudo apt install python-rosdep
sudo rosdep init
rosdep update
```

### 4. 设置环境变量

```bash
echo "source /opt/ros/melodic/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

---

## Workspace 编译

### 1. 创建catkin workspace

```bash
mkdir -p ~/camera/src
cd ~/camera/src
catkin_init_workspace
```

### 2. 放入源码

将传感器相关功能包放入 `~/camera/src/`：

```
~/camera/src/
├── sensorgps/
├── opencv_camera_publisher/
├── zed-ros-wrapper/
├── kitti_recorder/
└── ...
```

### 3. 安装依赖

```bash
cd ~/camera
rosdep install --from-paths src --ignore-src -r -y
```

### 4. 编译

```bash
cd ~/camera
source /opt/ros/melodic/setup.bash
catkin build
```

### 5. 验证devel/setup.bash存在

```bash
ls ~/camera/devel/setup.bash
```

---

## 传感器管理器部署

### 1. 复制sensor_manager_module

```bash
cp -r sensor_manager_module ~/camera/src/
```

### 2. 目录结构

```
~/camera/src/sensor_manager_module/
├── __init__.py
├── sensor_manager.py
├── sensor_cli.py
└── README.md
```

### 3. 验证导入

```bash
cd ~/camera
source devel/setup.bash
python3 -c "from sensor_manager_module import manager; print('OK')"
```

---

## 可视化工具

### 1. 安装RViz

RViz已包含在`ros-melodic-desktop-full`中，无需额外安装。

### 2. 安装WebViz

WebViz需要通过rosbridge访问ROS。

#### 2.1 安装rosbridge_suite

```bash
sudo apt install ros-melodic-rosbridge-suite ros-melodic-rosapi
```

#### 2.2 安装webviz

**方式一: Docker (推荐)**

```bash
# 安装Docker
sudo apt install docker.io
sudo usermod -aG docker $USER
# 重新登录使权限生效

# 运行webviz
docker run -p 8080:8080 ghcr.io/cruise-automation/webviz:latest
```

然后浏览器访问: `http://<机器人IP>:8080`

**方式二: 静态构建**

```bash
# 下载webviz
git clone https://github.com/cruise-automation/webviz.git
cd webviz
npm install
npm run build
# 然后用nginx或python serve
```

#### 2.3 启动rosbridge

```bash
# 在机器人上运行
roslaunch rosbridge_server rosbridge_websocket.launch
```

默认端口: `9090`

#### 2.4 WebViz连接

在webviz界面输入: `ws://<机器人IP>:9090`

---

## 快速启动

### 方式一: 使用sensor_manager_module

```bash
cd ~/camera
source devel/setup.bash

# 启动所有传感器（不录制）
python3 -c "from sensor_manager_module import manager; manager.start()"

# 在另一个终端查看状态
python3 -c "from sensor_manager_module import manager; print(manager.status())"
python3 -c "from sensor_manager_module import manager; print(manager.topics())"

# 开始录制
python3 -c "from sensor_manager_module import manager; manager.record()"

# 停止录制
python3 -c "from sensor_manager_module import manager; manager.stop_record()"

# 停止所有
python3 -c "from sensor_manager_module import manager; manager.stop()"
```

### 方式二: 使用命令行CLI

```bash
cd ~/camera
source devel/setup.bash

python3 ~/camera/src/sensor_manager_module/sensor_cli.py start
python3 ~/camera/src/sensor_manager_module/sensor_cli.py status
python3 ~/camera/src/sensor_manager_module/sensor_cli.py topics
python3 ~/camera/src/sensor_manager_module/sensor_cli.py hz /livox/lidar
python3 ~/camera/src/sensor_manager_module/sensor_cli.py record
python3 ~/camera/src/sensor_manager_module/sensor_cli.py stop_record
python3 ~/camera/src/sensor_manager_module/sensor_cli.py stop
```

### 方式三: 启动RViz可视化

```bash
# 终端1: 启动传感器
cd ~/camera
source devel/setup.bash
python3 ~/camera/src/sensor_manager_module/sensor_cli.py start

# 终端2: 启动RViz
source /opt/ros/melodic/setup.bash
rviz

# 在RViz中:
# 1. 点击 "Add" 按钮
# 2. 添加 "PointCloud2" 显示，Topic设为 /livox/lidar
# 3. 添加 "Image" 显示，Topic设为 /camera_publisher/camera/image
# 4. 添加 "Camera" 显示，Topic设为 /left/image_rect_color
```

### 方式四: 启动WebViz可视化

```bash
# 终端1: 启动rosbridge
source /opt/ros/melodic/setup.bash
roslaunch rosbridge_server rosbridge_websocket.launch

# 终端2: 启动传感器
cd ~/camera
source devel/setup.bash
python3 ~/camera/src/sensor_manager_module/sensor_cli.py start

# 终端3: 启动webviz docker
docker run -p 8080:8080 ghcr.io/cruise-automation/webviz:latest

# 浏览器访问: http://localhost:8080
# 连接地址: ws://localhost:9090
```

---

## ROS Topic 管理

### 查看所有Topic

```bash
rostopic list
```

### 查看特定Topic

```bash
rostopic echo /livox/lidar
rostopic echo /camera_publisher/camera/image
```

### 查看Topic信息

```bash
rostopic info /livox/lidar
```

### 查看Topic频率

```bash
rostopic hz /livox/lidar
rostopic hz /camera_publisher/camera/image
```

### 主要Topic列表

| Topic | 类型 | 说明 |
|-------|------|------|
| `/livox/lidar` | PointCloud2 | 激光雷达点云 |
| `/camera_publisher/camera/image` | Image | 前置相机图像 |
| `/camera_publisher/camera/image/compressed` | CompressedImage | 前置相机压缩图像 |
| `/zed2/zed_node/left/image_rect_color` | Image | ZED左目图像 |
| `/zed2/zed_node/right/image_rect_color` | Image | ZED右目图像 |
| `/left/compressed` | CompressedImage | ZED左目压缩图像 |
| `/right/compressed` | CompressedImage | ZED右目压缩图像 |
| `/sensorgps` | NavSatFix | GPS数据 |

---

## 常见问题

### 1. roscore无法启动

```bash
# 检查是否有其他roscore在运行
pgrep -x roscore

# 如果有，杀掉后重试
pkill -9 roscore
roscore
```

### 2. 节点启动失败

```bash
# 检查ROS_PACKAGE_PATH
echo $ROS_PACKAGE_PATH

# 应该包含 ~/camera/devel/share
# 如果没有，重新source
source ~/camera/devel/setup.bash
```

### 3. 权限问题

```bash
# CAN接口需要root权限
sudo chmod 666 /dev/ttyUSB0  # 串口
sudo chmod 666 /dev/can0     # CAN接口
```

### 4. WebViz无法连接

```bash
# 检查rosbridge是否运行
pgrep -f rosbridge

# 检查端口
netstat -tlnp | grep 9090

# 检查防火墙
sudo ufw allow 9090
```

### 5. bag文件录制问题

```bash
# 检查磁盘空间
df -h ~/Documents/camera/kitti_data

# 检查录制进程
pgrep -f rosbag
```

---

## 一键启动脚本

创建 `~/start_sensor.sh`:

```bash
#!/bin/bash
cd ~/camera
source devel/setup.bash

echo "启动传感器管理器..."
python3 ~/camera/src/sensor_manager_module/sensor_cli.py start

echo "启动RViz..."
rviz &
```

添加执行权限并运行:

```bash
chmod +x ~/start_sensor.sh
~/start_sensor.sh
```

---

## 参考链接

- [ROS Melodic安装](http://wiki.ros.org/melodic/Installation/Ubuntu)
- [WebViz GitHub](https://github.com/cruise-automation/webviz)
- [Rosbridge Suite](http://wiki.ros.org/rosbridge_suite)
- [RViz User Guide](http://wiki.ros.org/rviz/UserGuide)
