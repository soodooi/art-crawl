# 🚀 Railway.app 部署指南

## 方法一：使用 Railway CLI（推荐）

### 1. 安装 Railway CLI

```bash
# Windows (需要管理员权限)
npm install -g @railway/cli

# 如果 npm 安装失败，下载二进制文件：
# https://github.com/railwayapp/cli/releases
```

### 2. 登录 Railway

```bash
railway login
# 会打开浏览器，完成 GitHub 登录
```

### 3. 初始化项目

```bash
cd art-crawler
railway init
# 选择 "Deploy from GitHub repo" 或创建新项目
```

### 4. 部署

```bash
railway up
# 自动构建并部署
```

### 5. 打开应用

```bash
railway open
```

---

## 方法二：GitHub + Railway Web（最简单）

### 1. 推送代码到 GitHub

```bash
cd art-crawler

# 初始化 Git 仓库
git init
git add .
git commit -m "Initial commit: Art Collection Crawler"

# 创建 GitHub 仓库（网页操作）
# https://github.com/new

# 推送到 GitHub
git remote add origin https://github.com/YOUR_USERNAME/art-crawler.git
git push -u origin main
```

### 2. 在 Railway 上部署

1. 打开 https://railway.app
2. 点击 **"New Project"**
3. 选择 **"Deploy from GitHub repo"**
4. 选择 `art-crawler` 仓库
5. Railway 会自动检测 `Dockerfile`
6. 点击 **"Deploy"**

### 3. 等待部署完成

部署完成后，Railway 会显示类似：
```
✅ Deployed
🔗 https://art-crawler.up.railway.app
```

---

## 方法三：Docker 镜像部署

### 1. 构建镜像

```bash
cd art-crawler
docker build -t art-crawler .
```

### 2. 运行容器

```bash
docker run -p 8080:8080 art-crawler
```

---

## 验证部署

部署完成后，访问以下 URL：

| URL | 说明 |
|-----|------|
| `https://your-app.up.railway.app/` | 首页，显示最近 5 张画作 |
| `https://your-app.up.railway.app/gallery` | 画廊页面 |
| `https://your-app.up.railway.app/api/crawl` | 触发采集 |

---

## 常见问题

### Q: 部署失败怎么办？
A: 查看 Railway 日志：
```bash
railway logs
```

### Q: 如何重新部署？
A:
```bash
railway up
```

### Q: 数据库持久化？
A: Railway 默认提供 1GB 临时磁盘，重启后数据可能丢失。建议使用 Railway PostgreSQL 数据库。

### Q: 添加自定义来源？
A: 编辑 `crawlers/art_crawler.py` 中的 `SOURCES` 列表。
