# Ubuntu 18.04 部署指南

## 问题说明

Ubuntu 18.04 默认软件源的 Node.js 版本过低（v8.x），无法直接运行 Vue 3 + Vite 5 项目。

**解决方案：** 使用 NodeSource 或 NVM 安装 Node.js 16+

---

## 方案一：使用 NodeSource 安装 Node.js 16（推荐）

```bash
# 1. 安装 NodeSource 源
curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -

# 2. 安装 Node.js 16
sudo apt-get install -y nodejs

# 3. 验证版本
node -v  # 应显示 v16.x.x
npm -v   # 应显示 8.x.x
```

---

## 方案二：使用 NVM 安装 Node.js 16

```bash
# 1. 安装 NVM
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# 2. 加载 NVM（或重新登录）
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# 3. 安装 Node.js 16
nvm install 16
nvm use 16
nvm alias default 16

# 4. 验证
node -v
npm -v
```

---

## 方案三：使用 Docker（如果无法升级 Node.js）

```bash
# 使用 Node 16 容器运行前端
docker run -it --rm \
  -v $(pwd)/web_frontend:/app \
  -w /app \
  -p 5173:5173 \
  node:16-alpine \
  sh -c "npm install && npm run dev -- --host"
```

---

## 完整部署步骤

### 1. 系统更新

```bash
sudo apt update && sudo apt upgrade -y
```

### 2. 安装 Python 3.10+

Ubuntu 18.04 默认 Python 3.6，需要升级：

```bash
# 添加 deadsnakes PPA
sudo apt install -y software-properties-common
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update

# 安装 Python 3.10
sudo apt install -y python3.10 python3.10-venv python3.10-dev

# 设置默认 Python（可选）
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1

# 安装 pip
curl -sS https://bootstrap.pypa.io/get-pip.py | python3.10
```

### 3. 安装 Node.js 16

```bash
curl -fsSL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### 4. 克隆项目并安装依赖

```bash
# 克隆项目
git clone <your-repo-url> SimpleCar
cd SimpleCar

# 安装后端依赖
pip3 install -r web_backend/requirements.txt

# 安装前端依赖
cd web_frontend
npm install
cd ..
```

### 5. 配置 CAN 接口（硬件模式）

```bash
# 安装 CAN 工具
sudo apt install -y can-utils

# 设置 CAN 接口（根据实际硬件调整）
sudo bash integrate/setup_can.sh
```

### 6. 运行服务

**终端 1 - 后端：**
```bash
cd web_backend
python3 run.py
```

**终端 2 - 前端：**
```bash
cd web_frontend
npm run dev
```

---

## 常见问题

### Q1: NodeSource 安装失败

```bash
# 尝试使用较新的 NodeSource 脚本
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs
```

### Q2: 端口被占用

```bash
# 查找占用 5173 端口的进程
sudo lsof -i :5173
# 或
sudo netstat -tulpn | grep 5173

# 杀掉进程
kill -9 <PID>
```

### Q3: 权限问题

```bash
# 如果 npm 安装报错，检查权限
sudo chown -R $(whoami) ~/.npm
sudo chown -R $(whoami) ./web_frontend/node_modules
```

### Q4: GLIBC 版本过低

如果运行 Node.js 16 时报 GLIBC 错误，说明 Ubuntu 18.04 的 glibc 版本太低。

**解决方案：**
1. 使用 Node.js 16 的较低版本（16.0.0 - 16.13.0 可能兼容）
2. 或升级到 Ubuntu 20.04+
3. 或使用 Docker 运行

```bash
# 尝试安装 Node.js 16.13.0
wget https://nodejs.org/dist/v16.13.0/node-v16.13.0-linux-x64.tar.xz
tar -xf node-v16.13.0-linux-x64.tar.xz
sudo mv node-v16.13.0-linux-x64 /usr/local/node16
sudo ln -sf /usr/local/node16/bin/node /usr/bin/node
sudo ln -sf /usr/local/node16/bin/npm /usr/bin/npm
```

---

## 替代方案：降级 Vue/Vite 版本（不推荐）

如果确实无法升级 Node.js，可以考虑降级到 Vue 2 + Webpack：

```bash
# 这需要重写前端代码，不推荐
# Vue 2 支持 Node.js 12+
```

**建议：** 优先使用 NodeSource 安装 Node.js 16，这是最简单可靠的方案。
