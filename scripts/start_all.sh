#!/bin/bash
# SimpleCar 一键启动脚本
# 同时启动后端和前端服务

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 获取项目目录
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  SimpleCar 一键启动${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 检查 Node.js 版本
echo -e "${BLUE}检查 Node.js 版本...${NC}"
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo -e "${RED}错误: Node.js 版本过低 (当前: $(node --version))${NC}"
    echo -e "${RED}需要 Node.js 16+${NC}"
    echo ""
    echo "请运行: nvm use 16"
    exit 1
fi
echo -e "${GREEN}✓ Node.js $(node --version)${NC}"

# 检查 Python
echo -e "${BLUE}检查 Python 版本...${NC}"
if command -v python3.10 &> /dev/null; then
    PYTHON=python3.10
elif command -v python3 &> /dev/null; then
    PYTHON=python3
else
    echo -e "${RED}错误: 未找到 Python 3${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Python $($PYTHON --version)${NC}"

# 检查虚拟环境
echo -e "${BLUE}检查虚拟环境...${NC}"
if [ ! -d "$PROJECT_DIR/venv" ]; then
    echo -e "${YELLOW}创建虚拟环境...${NC}"
    $PYTHON -m venv "$PROJECT_DIR/venv"
fi

# 激活虚拟环境
source "$PROJECT_DIR/venv/bin/activate"

# 安装/检查依赖
echo -e "${BLUE}检查 Python 依赖...${NC}"
pip install -q -r "$PROJECT_DIR/web_backend/requirements.txt"
echo -e "${GREEN}✓ Python 依赖已安装${NC}"

echo -e "${BLUE}检查前端依赖...${NC}"
cd "$PROJECT_DIR/web_frontend"
if [ ! -d "node_modules" ]; then
    npm install
fi
echo -e "${GREEN}✓ 前端依赖已安装${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  启动服务...${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# 启动后端
echo -e "${YELLOW}启动后端服务 (http://localhost:8000)...${NC}"
cd "$PROJECT_DIR/web_backend"
python run.py &
BACKEND_PID=$!
echo -e "${GREEN}✓ 后端 PID: $BACKEND_PID${NC}"

# 等待后端启动
sleep 2

# 启动前端
echo ""
echo -e "${YELLOW}启动前端服务 (http://localhost:5173)...${NC}"
cd "$PROJECT_DIR/web_frontend"
npm run dev -- --host 0.0.0.0 &
FRONTEND_PID=$!
echo -e "${GREEN}✓ 前端 PID: $FRONTEND_PID${NC}"

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  服务已启动！${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "后端地址: ${BLUE}http://localhost:8000${NC}"
echo -e "前端地址: ${BLUE}http://localhost:5173${NC}"
echo ""
echo "按 Ctrl+C 停止所有服务"
echo ""

# 捕获信号，优雅退出
trap "echo ''; echo -e '${YELLOW}正在停止服务...${NC}'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT

# 等待
wait
