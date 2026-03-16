#!/bin/bash
# Ubuntu 18.04 自动部署脚本
# 用于 SimpleCar 项目

set -e  # 遇到错误立即退出

echo "=========================================="
echo "SimpleCar Ubuntu 18.04 部署脚本"
echo "=========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否以 root 运行
if [ "$EUID" -eq 0 ]; then 
   echo -e "${RED}请不要以 root 用户运行此脚本${NC}"
   exit 1
fi

# 获取项目目录
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
echo -e "${GREEN}项目目录: $PROJECT_DIR${NC}"

cd "$PROJECT_DIR"

# ========== 1. 系统更新 ==========
echo ""
echo -e "${YELLOW}[1/6] 更新系统...${NC}"
sudo apt update && sudo apt upgrade -y

# ========== 2. 安装基础工具 ==========
echo ""
echo -e "${YELLOW}[2/6] 安装基础工具...${NC}"
sudo apt install -y \
    curl \
    wget \
    git \
    software-properties-common \
    apt-transport-https \
    ca-certificates \
    gnupg \
    lsb-release

# ========== 3. 安装 Python 3.10 ==========
echo ""
echo -e "${YELLOW}[3/6] 安装 Python 3.10...${NC}"

# 检查是否已安装 Python 3.10
if command -v python3.10 &> /dev/null; then
    echo -e "${GREEN}Python 3.10 已安装${NC}"
else
    echo "添加 deadsnakes PPA..."
    sudo add-apt-repository -y ppa:deadsnakes/ppa
    sudo apt update
    
    echo "安装 Python 3.10..."
    sudo apt install -y python3.10 python3.10-venv python3.10-dev
    
    # 安装 pip
    curl -sS https://bootstrap.pypa.io/get-pip.py | python3.10
fi

PYTHON_VERSION=$(python3.10 --version)
echo -e "${GREEN}Python 版本: $PYTHON_VERSION${NC}"

# ========== 4. 安装 Node.js 16 ==========
echo ""
echo -e "${YELLOW}[4/6] 安装 Node.js 16...${NC}"

# 检查是否已安装 Node.js 16
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -ge 16 ]; then
        echo -e "${GREEN}Node.js $(node --version) 已安装${NC}"
    else
        echo "升级 Node.js 到 16..."
        curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
        sudo apt-get install -y nodejs
    fi
else
    echo "安装 Node.js 16..."
    curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
    sudo apt-get install -y nodejs
fi

echo -e "${GREEN}Node.js 版本: $(node --version)${NC}"
echo -e "${GREEN}npm 版本: $(npm --version)${NC}"

# ========== 5. 安装 Python 依赖 ==========
echo ""
echo -e "${YELLOW}[5/6] 安装 Python 依赖...${NC}"

# 创建虚拟环境（如果不存在）
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3.10 -m venv "$PROJECT_DIR/venv"
fi

# 激活虚拟环境
echo "安装依赖..."
source "$PROJECT_DIR/venv/bin/activate"
pip install --upgrade pip
pip install -r "$PROJECT_DIR/web_backend/requirements.txt"

echo -e "${GREEN}Python 依赖安装完成${NC}"

# ========== 6. 安装前端依赖 ==========
echo ""
echo -e "${YELLOW}[6/6] 安装前端依赖...${NC}"

cd "$PROJECT_DIR/web_frontend"

# 检查 node_modules 是否存在
if [ ! -d "node_modules" ]; then
    echo "安装 npm 依赖..."
    npm install
else
    echo -e "${GREEN}npm 依赖已存在${NC}"
fi

echo -e "${GREEN}前端依赖安装完成${NC}"

# ========== 完成 ==========
echo ""
echo "=========================================="
echo -e "${GREEN}部署完成！${NC}"
echo "=========================================="
echo ""
echo "使用方法:"
echo ""
echo "1. 启动后端服务:"
echo "   cd $PROJECT_DIR"
echo "   source venv/bin/activate"
echo "   cd web_backend && python run.py"
echo ""
echo "2. 启动前端服务（新终端）:"
echo "   cd $PROJECT_DIR/web_frontend"
echo "   npm run dev"
echo ""
echo "3. 浏览器访问:"
echo "   http://localhost:5173"
echo ""
echo "=========================================="
