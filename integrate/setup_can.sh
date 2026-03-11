#!/bin/bash
# CAN接口配置脚本

echo "🔧 配置CAN接口..."

# 配置can1 (升降系统)
sudo ifconfig can1 down 2>/dev/null
sudo ip link set can1 type can bitrate 250000 2>/dev/null
sudo ifconfig can1 up 2>/dev/null
echo "✅ can1 配置完成 (升降系统, 250000)"

# 配置can2 (车辆控制，原can3)
sudo ifconfig can2 down 2>/dev/null
sudo ip link set can2 type can bitrate 500000 2>/dev/null
sudo ifconfig can2 up 2>/dev/null
echo "✅ can2 配置完成 (车辆控制, 500000)"

# 配置can3 (云台电机，原can4)
sudo ifconfig can3 down 2>/dev/null
sudo ip link set can3 type can bitrate 250000 2>/dev/null
sudo ifconfig can3 up 2>/dev/null
echo "✅ can3 配置完成 (云台电机, 250000)"

echo "🎉 所有CAN接口配置完成!"
echo "现在可以运行: python3 remoteCtl.py"