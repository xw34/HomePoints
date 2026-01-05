# 家庭积分管理系统 (Family Points System)

这是一个基于 Web 的家庭积分管理系统，旨在帮助家长通过数字化积分的方式，引导孩子养成良好的行为习惯。系统支持多角色（家长/孩子）管理、积分申请与审批、规则配置及月度结算等功能。

## 🛠 技术栈

### 后端 (Backend)
- **语言**: Python 3.x
- **框架**: Flask 3.0.0
- **数据库**: SQLite (通过 SQLAlchemy ORM 管理)
- **任务调度**: APScheduler (用于月度自动结算)
- **接口规范**: RESTful API

### 前端 (Frontend)
- **框架**: Vue 3 + Uni-app
- **构建工具**: Vite 4.x
- **UI 组件库**: uView Plus 3.0
- **路由模式**: Hash 模式 (适配纯静态 Web 部署)

## ✨ 主要功能

### 1. 角色权限体系
- **家长 (管理员)**:
  - 拥有系统最高权限。
  - 管理家庭成员账号（创建/编辑/删除）。
  - 配置积分奖惩规则。
  - 审批孩子的积分申请。
  - 手动调整积分（奖惩）。
  - 查看所有日志与报表。
- **孩子**:
  - 查看个人积分余额及变动历史。
  - 提交积分申请（如完成家务、取得好成绩），支持上传凭证图片。
  - 查看当前的奖惩规则。

### 2. 核心业务流程
- **积分变动**: 支持手动加减分和申请审批流。
- **申请审批**: 孩子发起申请 -> 家长收到待办 -> 家长审批(通过/驳回) -> 积分实时更新。
- **月度结算**: 系统每月1日自动进行月度结算，生成月度报表（支持手动触发）。
- **规则管理**: 灵活配置加分项（如做家务）和减分项（如不良行为）。

## 🚀 快速开始

### 后端启动

1. 进入后端目录:
   ```bash
   cd backend
   ```

2. 安装依赖:
   ```bash
   pip install -r requirements.txt
   ```

3. 启动服务 (默认端口 5001):
   ```bash
   python run.py
   ```
   *服务启动后，API 地址为: `http://localhost:5001/api`*

### 前端启动 (开发模式)

1. 进入前端目录:
   ```bash
   cd frontend
   ```

2. 安装依赖:
   ```bash
   npm install
   ```

3. 启动开发服务器:
   ```bash
   npm run dev:h5
   ```

### 生产环境部署

1. **前端打包**:
   ```bash
   cd frontend
   npm run build:h5
   ```
   构建产物位于 `frontend/dist/build/h5` 目录。

2. **Nginx 配置参考**:
   将构建产物上传至服务器，并配置 Nginx 反向代理以解决跨域问题。

   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       root /path/to/frontend/dist/build/h5;
       index index.html;

       # 静态资源处理
       location / {
           try_files $uri $uri/ /index.html;
       }

       # 后端 API 反向代理
       location /api {
           proxy_pass http://127.0.0.1:5001;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## 📂 目录结构

```
family_system/
├── backend/                # 后端源码
│   ├── app/                # 应用核心逻辑 (Models, Routes)
│   ├── instance/           # 数据库文件 (family_points.db)
│   ├── uploads/            # 上传的文件存储
│   └── run.py              # 启动脚本
├── frontend/               # 前端源码
│   ├── src/                # 源码目录 (Pages, Components)
│   │   ├── pages/          # 页面文件
│   │   ├── static/         # 静态资源
│   │   └── common/         # 公共工具 (Request等)
│   └── dist/               # 构建产物
└── README.md               # 项目说明文档
```
