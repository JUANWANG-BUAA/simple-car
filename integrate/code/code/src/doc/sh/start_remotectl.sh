#!/bin/bash

# 激活conda base环境
#source /home/nvidia/miniconda3/etc/profile.d/conda.sh
#conda activate base

cd /home/nvidia/dataCollVeh/integrate
/home/nvidia/miniconda3/bin/conda run -n base python3 remoteCtl.py

# 保持终端打开
echo "程序已结束，按任意键关闭..."
read -n 1
