# 安装指南

## 📦 安装 Next.js 项目依赖

### 方法 1: 使用 npm（推荐）

```bash
cd frontend
npm install
```

### 方法 2: 使用 yarn

```bash
cd frontend
yarn install
```

### 方法 3: 使用 pnpm

```bash
cd frontend
pnpm install
```

## ⏱️ 安装时间

首次安装可能需要 2-5 分钟，取决于网络速度。

## ✅ 验证安装

安装完成后，检查是否成功：

```bash
# 检查 node_modules 目录
ls node_modules | head -5

# 检查 Next.js 是否安装
npm list next
```

## 🚀 安装后启动

```bash
# 启动开发服务器
npm run dev
```

应用将在 http://localhost:3000 启动

## 🔧 如果遇到问题

### 问题 1: 权限错误
```bash
# macOS/Linux
sudo npm install

# 或使用 nvm 管理 Node.js 版本
```

### 问题 2: 网络问题
```bash
# 使用国内镜像（淘宝镜像）
npm install --registry=https://registry.npmmirror.com

# 或设置永久镜像
npm config set registry https://registry.npmmirror.com
```

### 问题 3: Node.js 版本过低
```bash
# 检查 Node.js 版本（需要 >= 18.17）
node -v

# 如果版本过低，更新 Node.js
# macOS: brew install node
# 或使用 nvm: nvm install 18
```

### 问题 4: 清理缓存重新安装
```bash
# 删除 node_modules 和锁文件
rm -rf node_modules package-lock.json

# 重新安装
npm install
```

## 📋 系统要求

- **Node.js**: >= 18.17.0
- **npm**: >= 9.0.0（或 yarn/pnpm）
- **操作系统**: macOS, Linux, Windows

## 🎯 完整安装流程

```bash
# 1. 进入前端目录
cd /Users/alexwood/Desktop/python/网页App/TodoList/frontend

# 2. 安装依赖
npm install

# 3. 等待安装完成（约 2-5 分钟）

# 4. 启动开发服务器
npm run dev

# 5. 打开浏览器访问 http://localhost:3000
```

## 💡 提示

- 安装过程中会下载大量依赖包，请保持网络连接
- 如果安装失败，尝试删除 `node_modules` 和锁文件后重新安装
- 建议使用 npm 8+ 或 yarn/pnpm 以获得更好的性能

