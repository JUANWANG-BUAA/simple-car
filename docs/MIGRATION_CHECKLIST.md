# SimpleCar 迁移检查清单

## 前提条件
- [ ] 目标机器已安装 NVM
- [ ] NVM 已安装 Node.js 16: `nvm install 16`
- [ ] Node.js 16 已设为默认: `nvm alias default 16`
- [ ] Python 3.10+ 已安装
- [ ] pip 可用

---

## 快速迁移步骤

### 1. 复制项目文件
```bash
# 将项目复制到目标机器
scp -r SimpleCar user@ubuntu-server:/home/user/
# 或
rsync -avz --exclude 'node_modules' --exclude '__pycache__' --exclude 'venv' \
  SimpleCar/ user@ubuntu-server:/home/user/SimpleCar/
```

### 2. 验证 Node.js 版本
```bash
node -v  # 应显示 v16.x.x
npm -v   # 应显示 8.x.x
```

### 3. 安装前端依赖
```bash
cd SimpleCar/web_frontend
npm install
```

### 4. 安装后端依赖
```bash
cd SimpleCar
python3.10 -m venv venv
source venv/bin/activate
pip install -r web_backend/requirements.txt
```

### 5. 配置 CAN 接口（如需要硬件）
```bash
sudo bash integrate/setup_can.sh
```

### 6. 启动服务
```bash
# 终端 1 - 后端
cd SimpleCar
source venv/bin/activate
cd web_backend
python run.py

# 终端 2 - 前端
cd SimpleCar/web_frontend
npm run dev -- --host 0.0.0.0
```

---

## 常见问题排查

### 问题 1: `npm install` 报错
```bash
# 清除缓存重试
rm -rf node_modules package-lock.json
npm cache clean --force
npm install
```

### 问题 2: 端口被占用
```bash
# 查找占用 5173 (前端) 或 8000 (后端) 的进程
sudo lsof -i :5173
sudo lsof -i :8000

# 杀掉进程
kill -9 <PID>
```

### 问题 3: 无法访问前端页面
```bash
# Vite 默认只监听 localhost，需要指定 --host
cd web_frontend
npm run dev -- --host 0.0.0.0
```

### 问题 4: WebSocket 连接失败
检查 `web_frontend/vite.config.js` 中的代理配置：
```javascript
server: {
  port: 5173,
  proxy: {
    '/api': 'http://localhost:8000',
    '/ws': {
      target: 'ws://localhost:8000',
      ws: true
    }
  }
}
```

### 问题 5: Python 模块找不到
```bash
# 确保在项目根目录运行
source venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

---

## 文件权限检查

```bash
# 确保脚本可执行
chmod +x scripts/*.sh
chmod +x integrate/*.sh

# 确保日志目录可写
mkdir -p log_file
chmod 755 log_file
```

---

## 验证清单

- [ ] 前端页面能正常打开 (http://server-ip:5173)
- [ ] WebSocket 连接成功（看浏览器控制台无报错）
- [ ] 后端 API 响应正常（看 Network 面板）
- [ ] 日志文件能正常查看
- [ ] 控制命令能正常发送（如云台移动）

---

## 生产环境部署（可选）

### 使用 Gunicorn 运行后端
```bash
pip install gunicorn
cd web_backend
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app -b 0.0.0.0:8000
```

### 使用 PM2 管理前端
```bash
npm install -g pm2
cd web_frontend
pm2 start "npm run dev -- --host 0.0.0.0" --name simplecar-frontend
```

### 使用 Nginx 反向代理
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://localhost:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
    
    location /api {
        proxy_pass http://localhost:8000;
    }
    
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```
