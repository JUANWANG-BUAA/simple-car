# Sensor Manager 模块使用指南

本文档介绍如何在原设备（`/home/nvidia`）上使用 `sensor_manager_module` 模块进行传感器数据采集、录制、回放，以及可视化工具 RViz 和 Webviz 的使用方法。

---

## 目录

1. [环境确认](#1-环境确认)
2. [Sensor Manager 模块使用](#2-sensor-manager-模块使用)
   - [Python API 使用](#21-python-api-使用)
   - [命令行(CLI)使用](#22-命令行cli使用)
3. [RViz 可视化](#3-rviz-可视化)
4. [Webviz 安装与使用](#4-webviz-安装与使用)
5. [Foxglove 安装与使用（Ubuntu 18.04）](#5-foxglove-安装与使用ubuntu-1804)
6. [常见问题](#6-常见问题)

---

## 1. 环境确认

在原设备（`/home/nvidia`）上使用 `sensor_manager_module` 前，请确认以下环境已正确配置：

### 1.1 路径检查

```bash
# 检查 ROS 工作空间
ls /home/nvidia/Documents/camera/src
# 期望输出: sensorgps, opencv_camera_publisher, zed_wrapper, livox_ros_driver2, kitti_recorder 等目录

# 检查 ROS 编译环境
ls /home/nvidia/Documents/camera/devel/setup.bash
# 期望输出: 文件存在

# 检查 ROS 安装
ls /opt/ros/melodic/setup.bash
# 期望输出: 文件存在

# 检查数据存储目录
ls -la /home/nvidia/Documents/camera/kitti_data
# 期望输出: 目录存在且有写权限
```

### 1.2 快速测试

```bash
# 进入 SimpleCar 目录
cd /path/to/SimpleCar

# 激活 Python 环境
conda activate car
# 或: source venv/bin/activate

# 测试模块加载
python3 -c "from sensor_manager_module import manager; print('✅ 模块加载成功')"
```

### 1.3 环境检查清单

| 检查项 | 确认命令 | 期望结果 |
|--------|---------|---------|
| ROS工作空间存在 | `ls /home/nvidia/Documents/camera/src` | 显示目录内容 |
| ROS已编译 | `ls /home/nvidia/Documents/camera/devel/setup.bash` | 文件存在 |
| ROS环境可用 | `ls /opt/ros/melodic/setup.bash` | 文件存在 |
| 传感器驱动包已安装 | `ls /home/nvidia/Documents/camera/src/` | 包含 sensorgps、zed_wrapper 等 |
| 数据目录可写 | `ls -la /home/nvidia/Documents/camera/kitti_data` | 目录存在且有写权限 |

---

## 2. Sensor Manager 模块使用

### 2.1 Python API 使用

#### 基础使用

```python
from sensor_manager_module import manager

# 启动传感器（不录制）
manager.start()

# 启动传感器（含 kitti_recorder，会自动录制）
manager.start(include_recorder=True)

# 查看状态
print(manager.status())

# 停止所有
manager.stop()
```

#### 录制与回放

```python
from sensor_manager_module import manager

# 启动传感器
manager.start()

# 开始录制（使用默认topic列表）
manager.record()

# 开始录制（指定自定义名称）
manager.record(name="my_recording")

# 停止录制
manager.stop_record()

# 回放（自动使用最新的bag文件）
manager.replay()

# 回放指定文件
manager.replay("/home/nvidia/Documents/camera/kitti_data/2024-01-01-12-00-00.bag")

# 停止回放
manager.stop_replay()
```

#### Topic 查询

```python
from sensor_manager_module import manager

# 查看所有topic
all_topics = manager.topics()
print(all_topics)

# 查看指定节点的topic
zed_topics = manager.topics("zed2")
print(zed_topics)

# 查看topic频率
hz = manager.hz("/livox/lidar")
print(f"/livox/lidar 频率: {hz:.2f} Hz")

# 查看topic详情
info = manager.info("/livox/lidar")
print(f"类型: {info['type']}")
print(f"发布者: {info['publishers']}")
print(f"订阅者: {info['subscribers']}")
```

#### 状态查询

```python
from sensor_manager_module import manager

status = manager.status()
print(f"roscore: {'运行中' if status['roscore'] else '未运行'}")
print("节点状态:")
for node, running in status['nodes'].items():
    print(f"  {node}: {'✓' if running else '✗'}")
print(f"录制状态: {'录制中' if status['recording'] else '未录制'}")
print(f"回放状态: {'回放中' if status['replaying'] else '未回放'}")
if status['bag_files']:
    print(f"最近bag文件: {status['bag_files'][-1]}")
```

### 2.2 命令行(CLI)使用

模块提供了命令行接口 `sensor_cli.py`，方便在终端直接操作。

#### 基本语法

```bash
python3 sensor_manager_module/sensor_cli.py <命令> [参数]
```

#### 命令列表

| 命令 | 说明 | 示例 |
|------|------|------|
| `start` | 启动传感器发布 | `python3 sensor_manager_module/sensor_cli.py start` |
| `start+rec` | 启动传感器（含录制） | `python3 sensor_manager_module/sensor_cli.py start+rec` |
| `stop` | 停止所有传感器 | `python3 sensor_manager_module/sensor_cli.py stop` |
| `status` | 查看状态 | `python3 sensor_manager_module/sensor_cli.py status` |
| `topics [node]` | 查看topic列表 | `python3 sensor_manager_module/sensor_cli.py topics zed2` |
| `hz <topic>` | 查看topic频率 | `python3 sensor_manager_module/sensor_cli.py hz /livox/lidar` |
| `info <topic>` | 查看topic详情 | `python3 sensor_manager_module/sensor_cli.py info /livox/lidar` |
| `record [name]` | 开始录制 | `python3 sensor_manager_module/sensor_cli.py record my_recording` |
| `stop_record` | 停止录制 | `python3 sensor_manager_module/sensor_cli.py stop_record` |
| `replay [file]` | 回放bag文件 | `python3 sensor_manager_module/sensor_cli.py replay` |
| `stop_replay` | 停止回放 | `python3 sensor_manager_module/sensor_cli.py stop_replay` |
| `kill` | 强制停止所有 | `python3 sensor_manager_module/sensor_cli.py kill` |
| `help` | 显示帮助 | `python3 sensor_manager_module/sensor_cli.py help` |

#### 使用示例

```bash
# 进入项目目录
cd /path/to/SimpleCar

# 激活环境
conda activate car

# 1. 启动传感器
python3 sensor_manager_module/sensor_cli.py start

# 2. 查看状态
python3 sensor_manager_module/sensor_cli.py status
# 输出示例:
# roscore: ✓
#   sensorgps: ✓
#   camera_publisher: ✓
#   zed2: ✓
#   camera_compress: ✓
#   livox: ✓
# 录制: ✗
# 回放: ✗
# 最近bag: 2024-01-01-10-30-00.bag

# 3. 查看所有topic
python3 sensor_manager_module/sensor_cli.py topics

# 4. 查看特定节点的topic
python3 sensor_manager_module/sensor_cli.py topics zed2

# 5. 查看topic频率
python3 sensor_manager_module/sensor_cli.py hz /livox/lidar
# 输出: /livox/lidar: 10.00 Hz

# 6. 开始录制
python3 sensor_manager_module/sensor_cli.py record

# 7. 停止录制
python3 sensor_manager_module/sensor_cli.py stop_record

# 8. 回放最新的bag文件
python3 sensor_manager_module/sensor_cli.py replay

# 9. 停止所有
python3 sensor_manager_module/sensor_cli.py stop
```

---

## 3. RViz 可视化

RViz 是 ROS 官方提供的3D可视化工具，可以实时显示传感器数据。

### 3.1 启动 RViz

```bash
# 方式1: 直接启动（使用默认配置）
source /opt/ros/melodic/setup.bash
rosrun rviz rviz

# 方式2: 启动并加载配置文件
source /opt/ros/melodic/setup.bash
rosrun rviz rviz -d /path/to/your/config.rviz

# 方式3: 使用 roslaunch 启动（推荐）
roslaunch zed_wrapper zed2.launch  # 启动相机
roslaunch livox_ros_driver2 rviz_HAP.launch  # Livox 雷达可视化
```

### 3.2 常用配置

#### 显示点云数据 (Livox LiDAR)

1. 启动 RViz
2. 点击左下角 "Add" 按钮
3. 选择 "By topic" 标签
4. 选择 `/livox/lidar` 下的 `PointCloud2`
5. 设置 `Fixed Frame` 为 `livox_frame`

#### 显示相机图像 (ZED2)

1. 点击 "Add" 按钮
2. 选择 "By topic" 标签
3. 选择 `/zed2/zed_node/rgb/image_rect_color` 下的 `Image`

#### 显示 GPS 轨迹

1. 点击 "Add" 按钮
2. 选择 "By topic" 标签
3. 选择 `/sensorgps` 下的 `Path` 或 `Marker`

### 3.3 常用快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + S` | 保存配置 |
| `Ctrl + O` | 打开配置 |
| `F` | 聚焦到选中物体 |
| `1` | 轨道视角模式 |
| `2` | 第一人称视角模式 |
| `3` | 第三人称视角模式 |
| `G` | 显示/隐藏网格 |

---

## 4. Webviz 安装与使用

Webviz 是 Cruise 开发的基于 Web 的 ROS 可视化工具，提供类似 RViz 的功能但运行在浏览器中。

### 4.1 安装 Webviz

#### 方式1: 使用 Docker（推荐）

```bash
# 安装 Docker（如未安装）
sudo apt-get update
sudo apt-get install -y docker.io

# 拉取 Webviz 镜像
docker pull cruise/webviz:latest

# 运行 Webviz 容器
docker run -p 8080:8080 cruise/webviz:latest
```

#### 方式2: 从源码安装

```bash
# 安装 Node.js 14+ 和 Yarn
curl -sL https://deb.nodesource.com/setup_14.x | sudo -E bash -
sudo apt-get install -y nodejs
npm install -g yarn

# 克隆 Webviz 仓库
cd ~/
git clone https://github.com/cruise-automation/webviz.git
cd webviz

# 安装依赖并构建
yarn install
yarn build

# 启动开发服务器
yarn run webviz
```

#### 方式3: 使用预编译版本

```bash
# 下载预编译版本
wget https://github.com/cruise-automation/webviz/releases/download/v0.14.0/webviz.tar.gz
tar -xzf webviz.tar.gz
cd webviz

# 启动 HTTP 服务器
python3 -m http.server 8080
```

### 4.2 启动 Webviz

#### 使用 Docker 启动

```bash
# 启动 Webviz 服务
docker run -d --name webviz -p 8080:8080 cruise/webviz:latest

# 查看日志
docker logs webviz

# 停止服务
docker stop webviz
docker rm webviz
```

#### 使用本地安装启动

```bash
# 如果通过源码安装
cd ~/webviz
yarn run webviz

# 或使用 Python HTTP 服务器
cd ~/webviz
python3 -m http.server 8080
```

### 4.3 连接 ROS 数据

Webviz 支持多种数据源连接方式：

#### 方式1: Rosbridge（实时数据）

```bash
# 安装 rosbridge
sudo apt-get install ros-melodic-rosbridge-suite

# 启动 rosbridge
roslaunch rosbridge_server rosbridge_websocket.launch
```

然后在 Webviz 界面中：
1. 打开浏览器访问 `http://localhost:8080`
2. 点击 "Open data source"
3. 选择 "Rosbridge"
4. 输入 WebSocket URL: `ws://localhost:9090`

#### 方式2: 加载 Bag 文件

1. 打开浏览器访问 `http://localhost:8080`
2. 点击 "Open data source"
3. 选择 "Local file" 或 "Remote file (URL)"
4. 选择 bag 文件上传或输入 URL

#### 方式3: 使用 Foxglove Bridge（推荐，性能更好）

```bash
# 安装 Foxglove
wget https://github.com/foxglove/ros-foxglove-bridge/releases/download/v0.7.3/ros-foxglove-bridge_0.7.3_amd64.deb
sudo dpkg -i ros-foxglove-bridge_0.7.3_amd64.deb

# 启动 Foxglove Bridge
roslaunch foxglove_bridge foxglove_bridge.launch
```

在 Webviz 中连接 `ws://localhost:8765`

### 4.4 常用面板配置

#### 添加 3D 面板（显示点云和图像）

1. 点击右上角 "+" 添加面板
2. 选择 "3D Panel"
3. 在面板设置中添加 Topic:
   - `/livox/lidar` (PointCloud2)
   - `/zed2/zed_node/rgb/image_rect_color` (Image)
   - `/tf` (TF)

#### 添加图像面板

1. 点击 "+" 添加面板
2. 选择 "Image Panel"
3. 选择 Topic: `/zed2/zed_node/rgb/image_rect_color`

#### 添加原始消息面板

1. 点击 "+" 添加面板
2. 选择 "Raw Messages"
3. 选择要查看的 Topic

### 4.5 保存和加载布局

```bash
# 在 Webviz 界面中配置好布局后
# 点击右上角菜单 → "Export layout"
# 保存为 JSON 文件

# 加载布局
# 点击右上角菜单 → "Import layout"
# 选择保存的 JSON 文件
```

---

## 5. Foxglove 安装与使用（Ubuntu 18.04）

Foxglove 是现代化的 ROS 数据可视化和调试平台，相比 RViz 和 Webviz 具有更好的性能、更丰富的面板和更友好的用户界面。

### 5.1 Foxglove 架构说明

Foxglove 由两部分组成：

| 组件 | 作用 | 运行位置 |
|------|------|---------|
| **Foxglove Studio** | 可视化客户端（桌面应用或浏览器） | 本地电脑/工控机 |
| **Foxglove Bridge** | ROS 数据桥接服务 | 工控机（与 ROS 同机） |

### 5.2 安装 Foxglove Studio

#### 方式1: 桌面应用（推荐，功能最全）

```bash
# 下载 Foxglove Studio AppImage
wget https://github.com/foxglove/studio/releases/download/v1.76.0/foxglove-studio-1.76.0-linux-amd64.AppImage \
    -O ~/foxglove-studio.AppImage

# 添加执行权限
chmod +x ~/foxglove-studio.AppImage

# 运行（首次运行可能需要安装 FUSE）
~/foxglove-studio.AppImage

# 如果提示 FUSE 错误，安装 libfuse2
sudo apt-get update
sudo apt-get install -y libfuse2

# 或者使用 --appimage-extract-and-run 模式（无需 FUSE）
~/foxglove-studio.AppImage --appimage-extract-and-run
```

#### 方式2: 创建桌面快捷方式

```bash
# 创建桌面入口文件
cat > ~/.local/share/applications/foxglove.desktop << 'EOF'
[Desktop Entry]
Name=Foxglove Studio
Comment=Robotics data visualization
Exec=/home/nvidia/foxglove-studio.AppImage
Icon=foxglove
Type=Application
Categories=Development;Science;Robotics;
Terminal=false
EOF

# 更新桌面数据库
update-desktop-database ~/.local/share/applications/
```

#### 方式3: 使用浏览器版本（无需安装）

直接访问: https://studio.foxglove.dev

> ⚠️ 注意：浏览器版本功能略有限制，桌面应用功能最全。

### 5.3 安装 Foxglove Bridge（ROS 端）

Foxglove Bridge 是连接 ROS 和 Foxglove Studio 的桥梁，必须在工控机上与 ROS 一起运行。

#### 方法1: 使用预编译 deb 包（推荐）

```bash
# 下载 Ubuntu 18.04 专用版本
cd ~/
wget https://github.com/foxglove/ros-foxglove-bridge/releases/download/v0.8.3/ros-foxglove-bridge_0.8.3-ubuntu-18.04_amd64.deb

# 安装
sudo dpkg -i ros-foxglove-bridge_0.8.3-ubuntu-18.04_amd64.deb

# 如果提示依赖错误，修复依赖
sudo apt-get install -f

# 或者使用 gdebi 自动处理依赖
sudo apt-get install -y gdebi
sudo gdebi ros-foxglove-bridge_0.8.3-ubuntu-18.04_amd64.deb
```

#### 方法2: 从源码编译（如果 deb 包不可用）

```bash
# 安装依赖
sudo apt-get update
sudo apt-get install -y build-essential cmake libboost-all-dev libwebsocketpp-dev

# 创建工作空间
cd ~/
mkdir -p foxglove_ws/src
cd foxglove_ws/src

# 克隆源码
git clone https://github.com/foxglove/ros-foxglove-bridge.git

# 编译
cd ~/foxglove_ws
source /opt/ros/melodic/setup.bash
catkin_make

# 添加到 bashrc
echo "source ~/foxglove_ws/devel/setup.bash" >> ~/.bashrc
```

#### 方法3: 使用 Docker 运行

```bash
# 拉取镜像
docker pull ghcr.io/foxglove/ros-foxglove-bridge:latest

# 运行（需要 privileged 模式访问 ROS）
docker run -d --name foxglove-bridge \
    --network host \
    --privileged \
    -e ROS_MASTER_URI=http://localhost:11311 \
    ghcr.io/foxglove/ros-foxglove-bridge:latest
```

### 5.4 启动 Foxglove Bridge

#### 基本启动

```bash
# 确保 ROS 环境已加载
source /opt/ros/melodic/setup.bash

# 如果使用源码编译的 bridge
source ~/foxglove_ws/devel/setup.bash

# 启动 Foxglove Bridge（默认端口 8765）
roslaunch foxglove_bridge foxglove_bridge.launch
```

#### 自定义配置启动

```bash
# 指定端口和 Topic 白名单
roslaunch foxglove_bridge foxglove_bridge.launch \
    port:=8765 \
    address:=0.0.0.0 \
    topic_whitelist:="[/livox/lidar,/zed2/zed_node/rgb/image_rect_color,/tf,/sensorgps]"

# 或使用 rosrun
rosrun foxglove_bridge foxglove_bridge \
    _port:=8765 \
    _address:=0.0.0.0 \
    _topic_whitelist:="[.*]"  # 允许所有 topic
```

#### 常用参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `port` | 8765 | WebSocket 服务端口 |
| `address` | 0.0.0.0 | 监听地址（0.0.0.0 表示所有网卡） |
| `topic_whitelist` | [".*"] | 允许传输的 Topic 正则列表 |
| `service_whitelist` | [".*"] | 允许调用的 Service 正则列表 |
| `param_whitelist` | [".*"] | 允许读取的 Parameter 正则列表 |
| `max_qos_depth` | 10 | QoS 队列深度 |
| `num_threads` | 0 | 处理线程数（0=自动） |

### 5.5 连接 Foxglove Studio

#### 本地连接（Studio 和 Bridge 在同一机器）

1. **启动 Bridge**:
   ```bash
   roslaunch foxglove_bridge foxglove_bridge.launch
   ```

2. **启动 Foxglove Studio**:
   ```bash
   ~/foxglove-studio.AppImage
   ```

3. **在 Studio 中连接**:
   - 点击左上角的 "Open connection"
   - 选择 "Foxglove WebSocket"
   - URL 填写: `ws://localhost:8765`
   - 点击 "Open"

#### 远程连接（Studio 在本地电脑，Bridge 在工控机）

1. **工控机上启动 Bridge**（监听所有网卡）:
   ```bash
   roslaunch foxglove_bridge foxglove_bridge.launch address:=0.0.0.0
   ```

2. **检查工控机 IP**:
   ```bash
   ip addr show
   # 假设工控机 IP 为 192.168.1.100
   ```

3. **本地电脑上启动 Foxglove Studio**:
   - 下载并运行 Foxglove Studio: https://foxglove.dev/download

4. **在 Studio 中连接**:
   - 点击 "Open connection"
   - 选择 "Foxglove WebSocket"
   - URL 填写: `ws://192.168.1.100:8765`
   - 点击 "Open"

> ⚠️ **注意**: 确保防火墙允许 8765 端口通信:
> ```bash
> # 工控机上执行
> sudo ufw allow 8765/tcp
> ```

### 5.6 Foxglove 面板配置

#### 添加 3D 面板（显示点云和图像）

1. 点击左侧 "+" 或按 `Ctrl+Shift+P` 打开面板选择
2. 搜索并选择 "3D"
3. 在 3D 面板设置中:
   - **Fixed Frame**: 设置为 `livox_frame` 或 `map`
   - **Topics**: 勾选需要显示的数据:
     - `/livox/lidar` (sensor_msgs/PointCloud2) - 点云
     - `/zed2/zed_node/rgb/image_rect_color` (sensor_msgs/Image) - 图像
     - `/tf` (tf2_msgs/TFMessage) - 坐标变换

#### 添加图像面板

1. 点击 "+" 添加面板
2. 选择 "Image"
3. 在面板设置中选择 Topic:
   - `/zed2/zed_node/rgb/image_rect_color` - RGB 图像
   - `/zed2/zed_node/depth/depth_registered` - 深度图
   - `/camera_publisher/camera/image/compressed` - 压缩图像

#### 添加原始数据面板

1. 点击 "+" 添加面板
2. 选择 "Raw Message"
3. 选择要查看的 Topic
4. 可以展开查看消息字段详情

#### 添加绘图面板（Plot）

1. 点击 "+" 添加面板
2. 选择 "Plot"
3. 添加要绘制的数据路径，例如:
   - `/sensorgps/latitude`
   - `/sensorgps/longitude`
   - `/sensorgps/speed`

#### 添加地图面板（Map）- 需要 GPS

1. 点击 "+" 添加面板
2. 选择 "Map"
3. 设置 Topic: `/sensorgps` (sensor_msgs/NavSatFix)
4. 选择地图提供商（OpenStreetMap 或 Satellite）

### 5.7 导入/导出布局

#### 保存布局

1. 配置好所有面板后
2. 点击左上角菜单 → "Layout" → "Export layout to file..."
3. 保存为 `.json` 文件

#### 加载布局

1. 点击左上角菜单 → "Layout" → "Import layout from file..."
2. 选择之前保存的 `.json` 文件

#### 布局文件示例

```bash
# 保存常用布局到项目目录
cp ~/layout.json /path/to/SimpleCar/configs/foxglove_default_layout.json

# 团队成员可以共享此布局文件
```

### 5.8 录制和回放 MCAP 文件

Foxglove 支持 MCAP 格式（比 bag 更高效）：

#### 使用 Foxglove CLI 录制

```bash
# 安装 Foxglove CLI
npm install -g @foxglove/cli

# 录制（连接到正在运行的 Bridge）
foxglove-cli record ws://localhost:8765 -o output.mcap

# 录制特定 Topic
foxglove-cli record ws://localhost:8765 \
    --topics /livox/lidar,/zed2/zed_node/rgb/image_rect_color \
    -o sensors.mcap
```

#### 在 Studio 中回放 MCAP

1. 点击 "Open local file"
2. 选择 `.mcap` 或 `.bag` 文件
3. 使用底部控制栏播放/暂停/跳转

### 5.9 完整使用流程示例

#### 场景: 工控机采集 + 本地电脑可视化

**工控机（Ubuntu 18.04）:**

```bash
# 终端1: 启动传感器
source /opt/ros/melodic/setup.bash
cd /path/to/SimpleCar
conda activate car
python3 sensor_manager_module/sensor_cli.py start

# 终端2: 启动 Foxglove Bridge
source /opt/ros/melodic/setup.bash
roslaunch foxglove_bridge foxglove_bridge.launch address:=0.0.0.0

# 检查 IP 地址
ip addr show eth0
# 假设 IP 是 192.168.1.100
```

**本地电脑（Windows/Mac/Linux）:**

```bash
# 下载并启动 Foxglove Studio
# https://foxglove.dev/download

# 或者使用浏览器版本
# https://studio.foxglove.dev
```

**Foxglove Studio 配置:**

1. 点击 "Open connection"
2. 选择 "Foxglove WebSocket"
3. 输入: `ws://192.168.1.100:8765`
4. 添加 3D 面板，配置显示 `/livox/lidar` 点云
5. 添加 Image 面板，显示相机图像

### 5.10 常见问题

#### Q1: Foxglove Studio 无法启动

**问题**: 双击 AppImage 无反应或报错

**解决**:
```bash
# 检查 FUSE 支持
dpkg -l | grep fuse

# 安装 FUSE
sudo apt-get install -y libfuse2

# 或使用解压模式运行
~/foxglove-studio.AppImage --appimage-extract-and-run
```

#### Q2: Bridge 启动失败

**问题**: `roslaunch foxglove_bridge foxglove_bridge.launch` 报错

**解决**:
```bash
# 检查是否安装了 bridge
rospack find foxglove_bridge

# 如果没有，重新安装
sudo dpkg -i ros-foxglove-bridge_*.deb

# 检查端口占用
sudo lsof -i :8765

# 如果端口被占用，更换端口
roslaunch foxglove_bridge foxglove_bridge.launch port:=8766
```

#### Q3: Studio 无法连接 Bridge

**问题**: 显示 "Disconnected" 或连接超时

**解决**:
```bash
# 1. 检查 Bridge 是否运行
rosnode list | grep foxglove

# 2. 检查端口监听
netstat -tlnp | grep 8765
# 或: ss -tlnp | grep 8765

# 3. 检查防火墙
sudo ufw status
sudo ufw allow 8765/tcp

# 4. 测试本地连接
# 在工控机上打开浏览器，访问 http://localhost:8765
# 应该显示 "Foxglove Bridge"

# 5. 测试网络连通性（从本地电脑）
ping 192.168.1.100
telnet 192.168.1.100 8765
```

#### Q4: Topic 数据不显示

**问题**: 连接成功但面板中没有数据

**解决**:
```bash
# 1. 检查 Topic 是否存在
rostopic list | grep livox

# 2. 检查 Topic 是否有数据
rostopic hz /livox/lidar

# 3. 检查 Topic 白名单
# 如果 Bridge 配置了白名单，确保需要的 Topic 在其中
roslaunch foxglove_bridge foxglove_bridge.launch topic_whitelist:="[.*]"

# 4. 检查 Fixed Frame 设置
# 在 3D 面板中，确保 Fixed Frame 与数据的 frame_id 匹配
rostopic echo /livox/lidar | grep frame_id
```

#### Q5: 图像显示延迟或卡顿

**问题**: 图像流不流畅

**解决**:
```bash
# 1. 降低图像分辨率（在相机驱动中设置）
rosparam set /zed2/zed_node/general/resolution 2  # HD720

# 2. 使用压缩图像传输
# 在 Foxglove 中订阅 /camera/image/compressed 而不是 /camera/image

# 3. 增加 Bridge 线程数
roslaunch foxglove_bridge foxglove_bridge.launch num_threads:=4

# 4. 检查网络带宽
# 使用有线连接代替 WiFi
```

---

## 6. 常见问题

### Q1: 模块导入失败

**问题**: `ModuleNotFoundError: No module named 'sensor_manager_module'`

**解决**:
```bash
# 确保在项目根目录运行，或添加 PYTHONPATH
export PYTHONPATH=/path/to/SimpleCar:$PYTHONPATH

# 或安装为可编辑模式
cd /path/to/SimpleCar
pip install -e .
```

### Q2: ROS 工作空间未编译

**问题**: `FileNotFoundError: devel/setup.bash`

**解决**:
```bash
cd /home/nvidia/Documents/camera
source /opt/ros/melodic/setup.bash
catkin build
```

### Q3: 录制时提示权限不足

**问题**: 无法写入 bag 文件

**解决**:
```bash
# 检查目录权限
ls -la /home/nvidia/Documents/camera/kitti_data

# 修改权限
sudo chown -R $USER:$USER /home/nvidia/Documents/camera/kitti_data
chmod 755 /home/nvidia/Documents/camera/kitti_data
```

### Q4: RViz 无法显示点云

**问题**: 点云 Topic 已选择但无数据显示

**解决**:
1. 确认 `Fixed Frame` 设置正确（通常为 `livox_frame` 或 `map`）
2. 检查 Topic 是否有数据: `rostopic hz /livox/lidar`
3. 确认时间戳同步: `rostopic echo /livox/lidar | head`

### Q5: Webviz 无法连接 ROS

**问题**: Webviz 界面显示 "Disconnected"

**解决**:
```bash
# 检查 rosbridge 是否运行
rosnode list | grep rosbridge

# 检查端口是否监听
netstat -tlnp | grep 9090

# 检查防火墙设置
sudo ufw allow 9090
sudo ufw allow 8080
```

### Q6: 如何修改默认路径

**问题**: 需要将模块部署到其他机器

**解决**:
```python
from sensor_manager_module import manager

# 在导入后立即设置路径
manager.set_path(
    workspace="/new/path/to/camera/src",
    bag_path="/new/path/to/kitti_data",
    ros_path="/opt/ros/noetic/setup.bash"  # 或 melodic
)

# 然后正常使用
manager.start()
```

---

## 附录: 完整工作流程示例

### 场景1: 采集数据

```bash
# 1. 进入项目目录
cd /path/to/SimpleCar
conda activate car

# 2. 启动传感器
python3 sensor_manager_module/sensor_cli.py start

# 3. 检查状态
python3 sensor_manager_module/sensor_cli.py status

# 4. 开始录制
python3 sensor_manager_module/sensor_cli.py record my_dataset

# 5. 采集完成后停止录制
python3 sensor_manager_module/sensor_cli.py stop_record

# 6. 停止传感器
python3 sensor_manager_module/sensor_cli.py stop
```

### 场景2: 回放数据并可视化（Foxglove）

```bash
# 工控机终端1: 启动 Foxglove Bridge
source /opt/ros/melodic/setup.bash
roslaunch foxglove_bridge foxglove_bridge.launch address:=0.0.0.0

# 工控机终端2: 回放数据
python3 sensor_manager_module/sensor_cli.py replay

# 本地电脑: 启动 Foxglove Studio 并连接 ws://<工控机IP>:8765
```

### 场景3: Python 脚本自动化

```python
#!/usr/bin/env python3
"""自动化数据采集脚本"""

from sensor_manager_module import manager
import time

def main():
    # 启动传感器
    print("启动传感器...")
    manager.start()
    
    # 等待传感器稳定
    time.sleep(5)
    
    # 检查状态
    status = manager.status()
    if not all(status['nodes'].values()):
        print("警告: 部分传感器未启动")
        print(status)
    
    # 开始录制
    print("开始录制...")
    manager.record(name="auto_session")
    
    # 录制 60 秒
    time.sleep(60)
    
    # 停止录制
    print("停止录制...")
    manager.stop_record()
    
    # 停止传感器
    print("停止传感器...")
    manager.stop()
    
    print("完成!")

if __name__ == "__main__":
    main()
```

---

*文档版本: 1.1*  
*最后更新: 2026-03-19*
