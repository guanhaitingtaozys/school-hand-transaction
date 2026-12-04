# 校园二手物品交易平台

> Campus Second-hand Trading Platform  
> 25-26-2 学期《Web程序设计》课程设计 · 主题1  
> Vue 3 + Flask + SQL Server Express 全栈 Web 应用

![首页](docs/screenshot-home.png)

---

## 目录

- [项目简介](#项目简介)
- [功能特性](#功能特性)
- [环境要求](#环境要求)
- [项目依赖](#项目依赖)
- [移植到新设备（先读这一节）](#移植到新设备先读这一节)
- [快速开始](#快速开始)
- [配置说明](#配置说明)
- [项目结构](#项目结构)
- [API 接口文档](#api-接口文档)
- [数据库设计](#数据库设计)
- [演示账号与演示数据](#演示账号与演示数据)
- [常见问题](#常见问题)

---

## 项目简介

一个为高校学生打造的**安全、便捷、智能、可管理**的校园二手物品在线交易平台。平台覆盖从用户注册、商品发布（AI 文生图）、搜索筛选、下单购买、**支付宝沙箱真实支付**、双向评价到后台管理的完整业务闭环。

- **后端**：45 个 RESTful API 端点
- **数据库**：11 张表，完整外键约束 + 过滤唯一索引
- **前端**：10 个页面视图，5 个通用组件，11 条路由
- **演示数据**：`web_app\uploads\` 内附 57 张商品图 + 3 张头像；数据库记录需现场初始化（默认只有 admin 一个账号）

---

## 功能特性

### 核心功能

| 模块 | 功能 |
|------|------|
| **用户模块** | 注册（学号+手机号+邮箱）、5 种凭据登录（ID/用户名/手机号/邮箱/学号）、JWT 24h 认证、个人中心、修改密码 |
| **商品模块** | 发布/编辑/下架、AI 文生图、AI 分类、多图上传、四维度搜索筛选（关键词+价格区间+类别+成色）+ 分页 |
| **交易模块** | 下单 → 确认 → 支付宝沙箱支付（RSA2签名验签）→ 收货 → 双向评价，严格订单状态机 |
| **社交模块** | 商品留言区、买卖双方私聊咨询（消息持久化）、商品收藏 |
| **评价模块** | 双向 1-5 星评价、信用分自动累计 |
| **管理模块** | ECharts 数据仪表盘（折线图+柱状图）、用户管理（封禁/解封/删除/角色编辑）、商品管理（违规下架）、订单管理 |

### 扩展功能

| 扩展项 | 实现方式 |
|--------|---------|
| **AI 文生图** | 通义万相 wan2.6-t2i 模型，文本描述生成商品图片 |
| **AI 分类** | 5 类 50+ 关键词库匹配 + 置信度评分 |
| **智能推荐** | 基于浏览/收藏历史的协同过滤，同类热门 Top 12 |
| **数据可视化** | ECharts 订单趋势折线图 + 信用分布柱状图 |
| **外部天气 API** | OpenWeatherMap 实时天气 + 降级兜底 |
| **权限控制** | 三级权限（公开/登录用户/管理员），前端路由守卫 + 后端装饰器 |
| **高级搜索** | 四维度组合筛选 + 多级排序 + 分页 |
| **即时通讯** | 买卖双方 1v1 私聊，消息持久化 |
| **支付宝支付** | RSA2 签名验签 + ngrok 内网穿透 + 异步回调 |
| **双模式部署** | 开发模式（Vite+Flask）/ 生产模式（Tomcat+Flask） |

---

## 环境要求

| 依赖项 | 最低版本 | 说明 |
|--------|---------|------|
| **操作系统** | Windows 10/11 | 开发与测试均在 Windows 上进行 |
| **Python** | 3.11+ | 建议 3.11~3.13 稳定版本；不要用 Microsoft Store 占位版 python |
| **Node.js** | **20.19+ 或 22.12+** | **不能用 Node 18**：vite 8 的 `engines` 是 `^20.19.0 \|\| >=22.12.0`，版本不够 `npm run dev` 直接报错 |
| **npm** | 9+ | 随 Node.js 安装 |
| **SQL Server** | 2019 Express 或更高 | 数据库服务，需启用 TCP/IP 协议 |
| **ODBC Driver** | 17 for SQL Server | Python 连接 SQL Server 的桥梁 |
| **ngrok** | 3.x | （可选）内网穿透工具，仅支付宝支付功能需要 |
| **Java** | 8+ | （可选）仅 Tomcat 生产模式需要 |
| **Tomcat** | 9.x | （可选）仅 Tomcat 生产模式需要 |

### 环境检验

```powershell
python --version     # 应显示 Python 3.11 或更高
node --version       # 应显示 v20.19+ 或 v22.12+
npm --version        # 应显示 9 或更高
sqlcmd -?            # SQL Server 命令行工具
ngrok version        # 应显示 3.x（可选）
java -version        # 应显示 1.8 或更高（可选，仅 Tomcat 模式）
```

> **`python --version` 若输出 `Python was not found; run without arguments to install from the Microsoft Store...`**
> 说明 PATH 命中了 Windows 的“应用执行别名”占位程序（`%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe`，实际是 0 字节）。两种处理任选：
> 1. 设置 → 应用 → 高级应用设置 → 应用执行别名 → 关掉 `python.exe` / `python3.exe`；
> 2. 把真实解释器目录（例如 `%LOCALAPPDATA%\Python\bin`）加到 PATH 最前面。
>
> 这个占位程序退出码是 9009，症状是“脚本一跑就退出、日志里连报错都没有”。

> **`ngrok version` 提示找不到命令但你确定装过**：winget 安装的 ngrok 不会自动进 PATH，文件在
> `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Ngrok.Ngrok_*\ngrok.exe`，可直接写全路径调用。

---

## 项目依赖

### Python 依赖（后端）

| 包名 | 版本 | 用途 |
|------|------|------|
| **Flask** | 3.0.0 | Web 框架，提供路由、请求处理、JSON 响应 |
| **Flask-CORS** | 4.0.0 | 跨域资源共享，允许前端 3000 端口访问后端 5000 端口 |
| **Flask-JWT-Extended** | 4.6.0 | JWT 认证，生成/验证 Token，保护 API 端点 |
| **pyodbc** | >=5.0.0 | SQL Server 数据库驱动，执行 SQL 查询 |
| **Pillow** | >=10.0.0 | 预留依赖，当前版本上传只校验扩展名，未真正做图片处理 |
| **Werkzeug** | 3.0.1 | Flask 底层依赖（`secure_filename` 已导入，当前未调用） |
| **requests** | >=2.31.0 | HTTP 客户端，调用天气 API、AI 文生图 API |
| **python-dotenv** | >=1.0.0 | 自动读取 `web_app\backend\.env` 里的环境变量 |
| **cryptography** | >=41.0.0 | RSA2 非对称加密，支付宝签名/验签 |

> **注意**：`cryptography` 之前漏在依赖清单外，现已补进 `requirements.txt`，`pip install -r requirements.txt` 会一起装好。若你拿到的是更早的包，需要单独 `pip install cryptography`，否则 `app.py` 一启动就 `ModuleNotFoundError`。

一键安装所有 Python 依赖：

```powershell
cd web_app\backend
pip install Flask==3.0.0 Flask-CORS==4.0.0 Flask-JWT-Extended==4.6.0 pyodbc Pillow Werkzeug==3.0.1 requests python-dotenv cryptography
```

或者直接用依赖清单（推荐，一步装齐）：

```powershell
pip install -r requirements.txt
```

### Node.js 依赖（前端）

| 包名 | 版本 | 用途 |
|------|------|------|
| **vue** | ^3.5.34 | 前端框架（Composition API） |
| **vue-router** | ^4.6.4 | 前端路由，页面导航与路由守卫 |
| **axios** | ^1.16.1 | HTTP 客户端（各组件手动在请求头里带 `Authorization`） |
| **echarts** | ^6.1.0 | 数据可视化图表库 |
| **vue-echarts** | ^8.0.1 | ECharts 的 Vue 3 封装组件 |

**开发依赖：**

| 包名 | 版本 | 用途 |
|------|------|------|
| **vite** | ^8.0.12 | 构建工具，开发服务器 + HMR 热更新 |
| **@vitejs/plugin-vue** | ^6.0.6 | Vite 的 Vue 3 单文件组件插件 |
| **tailwindcss** | ^3.4.19 | 原子化 CSS 框架 |
| **postcss** | ^8.5.15 | CSS 后处理器（Tailwind 依赖） |
| **autoprefixer** | ^10.5.0 | 自动添加浏览器前缀 |

一键安装：

```powershell
cd web_app\frontend
npm install
```

### 第三方服务依赖

| 服务 | 用途 | 注册地址 | 是否必须 |
|------|------|---------|---------|
| **ngrok** | 内网穿透，支付宝回调公网可达 | https://ngrok.com | 仅支付功能需要 |
| **OpenWeatherMap** | 首页实时天气 | https://openweathermap.org/api | 否（有降级兜底） |
| **阿里云 DashScope** | AI 文生图（通义万相） | https://dashscope.aliyun.com | 仅种子数据生成需要 |
| **支付宝开放平台** | 沙箱支付 | https://open.alipay.com | 仅支付功能需要 |

---

## 移植到新设备（先读这一节）

> 本仓库是**源码仓库**：不含数据库数据、不含启动脚本、不含支付宝密钥。换一台电脑部署，请按下面顺序操作，跳过任何一步都会卡住。

### 必须先改的三处

1. **`web_app\backend\config.py` 里的数据库实例名**。把文件开头的 `DB_SERVER` 改成**你自己机器**的实例名（`SQL_SERVER_CONFIG` 会自动引用它，不用另改），例如 `localhost\SQLEXPRESS`、`.\SQLEXPRESS` 或 `你的计算机名\SQLEXPRESS`（`hostname` 命令可查计算机名）。不改会直接连不上，报 `pyodbc.InterfaceError: Data source name not found`。
2. **设置 JWT 密钥**。`config.py` 里 `JWT_SECRET_KEY` 的默认值是公开示例串，不改它，任何人都能自己签一个 admin 的 Token 登进后台。生成后写进环境变量或 `.env`，详见[第二步补充](#第二步补充设置-jwt-密钥必做30-秒)。
3. **支付宝密钥文件路径**。`config.py` 里的 `ALIPAY_PRIVATE_KEY_PATH` / `ALIPAY_PUBLIC_KEY_PATH` 指向的密钥文件**不在包内**，需自己申请后填入（见[支付宝沙箱支付配置](#支付宝沙箱支付配置如需使用支付功能)）；不做支付可以不管，它不影响启动，只有点“支付”时才抛 `FileNotFoundError`。

### 仓库里有什么、没有什么

| 内容 | 是否随仓库提供 | 说明 |
|------|---------|------|
| 后端源码（`app.py` / `config.py` / `database.py` / `alipay_pay.py`） | ✅ | `web_app\backend\`；**`config.py` 中所有密钥类字段均为占位值，需自行填写** |
| 前端源码 + `package.json` | ✅ | `web_app\frontend\`；`node_modules` 需自己 `npm install` 重建 |
| 商品图片 + 头像（60 个文件，约 64.6 MB） | ✅ | `web_app\uploads\`，占了仓库体积的绝大部分 |
| `requirements.txt` | ✅ | 9 项依赖，已含 `cryptography` |
| 数据库表结构（11 张表） | ✅ | 由 `python database.py` 现场创建 |
| **数据库里的数据（用户/商品/订单）** | ❌ | 没有 `.bak`，也没有 `.sql` 备份 |
| **`seed_30_products.py` / `migrate_student_id.py`** | ❌ | 下文提到时会标注【未提供】 |
| **`start_dev.ps1` / `start_tomcat.ps1` 一键脚本** | ❌ | 需手动开两个终端，或用 Tomcat 模式 |
| **支付宝应用私钥 / 支付宝公钥文件** | ❌ | 个人凭据，需自己申请；`web_app\backend\keys\` 目录已建好，放入即可 |
| `node_modules`、`.env` | ❌ | 体积 / 隐私原因 |

### 移植 8 步

1. 装 SQL Server Express + ODBC Driver 17，记下实例名
2. 建库：SSMS 里 `CREATE DATABASE SchoolHandTransaction;`
3. 改 `config.py` 开头的 `DB_SERVER`（数据库实例名）；要用支付的再改 `ALIPAY_APP_ID` 并把两个密钥文件放进 `keys\`
4. `cd web_app\backend` → `pip install -r requirements.txt`（已含 `cryptography`）→ 设环境变量 `JWT_SECRET_KEY`（见[第二步补充](#第二步补充设置-jwt-密钥必做30-秒)）
5. `python database.py` → 建 11 张表 + admin + 5 个分类（**此时库里只有 admin 一个账号**）
6. `cd web_app\frontend` → `npm install`（Node 必须 20.19+ 或 22.12+）
7. 两个终端：`python app.py`（→ 5000）、`npm run dev`（→ 3000）
8. 打开 `http://localhost:3000`；需要支付宝再加 ngrok（见配置说明）

### 换机器最常踩的 4 个坑

- `pyodbc.InterfaceError ... Data source name not found`：实例名写错，或 SQL Server 的 TCP/IP 协议没启用
- `ModuleNotFoundError: No module named 'cryptography'`：装依赖时断网/跳步导致没装上，补 `pip install cryptography`
- `npm run dev` 报 `vite requires Node.js version 20.19+`：Node 版本不够
- 页面能开但商品区没图：新库里没有商品记录，`uploads` 里的图片成了“孤儿文件”，见[演示账号与演示数据](#演示账号与演示数据)

---

## 快速开始

### 第一步：数据库准备

**1. 安装 SQL Server Express**

从微软官网下载安装 SQL Server 2019 Express 或更高版本：
https://www.microsoft.com/zh-cn/sql-server/sql-server-downloads

安装时注意：
- 选择"基本"安装类型
- 实例名保持默认 `SQLEXPRESS`
- 混合模式认证（sa 账号），记住密码
- 确保 **TCP/IP 协议已启用**（SQL Server 配置管理器 → SQL Server 网络配置 → MSSQLSERVER 的协议 → TCP/IP → 启用）

**2. 安装 ODBC Driver 17**

从微软官网下载：
https://learn.microsoft.com/zh-cn/sql/connect/odbc/download-odbc-driver-for-sql-server

**3. 创建数据库**

打开 **SQL Server Management Studio (SSMS)** 或使用 `sqlcmd`：

```sql
CREATE DATABASE SchoolHandTransaction;
```

### 第二步：修改配置文件

> ⚠️ **`config.py` 里的数据库实例名是占位值 `localhost\SQLEXPRESS`**，如果和你本机不一致，必须改，否则一启动就报 `pyodbc.InterfaceError: Data source name not found`。

编辑 `web_app\backend\config.py`，只改开头这两个变量即可（下面的配置会自动引用它们）：

```python
DB_SERVER = r'localhost\SQLEXPRESS'      # ← 改成你自己的实例名
DB_NAME   = 'SchoolHandTransaction'      # 数据库名，按第一步创建的保持一致

SQL_SERVER_CONFIG = {
    'driver': '{ODBC Driver 17 for SQL Server}',
    'server': DB_SERVER,
    'database': DB_NAME,
    'trusted_connection': 'yes'           # Windows 集成认证
}

# 本项目直接用 pyodbc 执行 SQL，未引入 SQLAlchemy，
# 因此 config.py 里不再有 SQLALCHEMY_DATABASE_URI（改 DB_SERVER 即可）
```

**怎么看实例名**：`hostname` 命令输出计算机名，命名实例的全名就是 `计算机名\SQLEXPRESS`；也可以在 SSMS 连接窗口的“服务器名称”里直接复制。如果安装时选的是默认实例（没有命名实例），写成 `localhost` 即可。

> 如果使用 SQL Server 账号密码认证，改为：
> ```python
> SQL_SERVER_CONFIG = {
>     'driver': '{ODBC Driver 17 for SQL Server}',
>     'server': DB_SERVER,
>     'database': DB_NAME,
>     'username': 'sa',
>     'password': '你的密码'
> }
> ```
> （`config.py` 里已有这段的注释示例，取消注释即可。）

### 第二步补充：设置 JWT 密钥（必做，30 秒）

`config.py` 里 `JWT_SECRET_KEY` 的默认值是公开的示例串。**不改它等于把后台钥匙挂在门上**——任何人拿到这个串，就能自己签一个 admin 的 Token 直接登进后台。

```powershell
# 1. 生成一个随机串
python -c "import secrets; print(secrets.token_hex(32))"
```

```powershell
# 2. 任选一种方式注入，不必改代码
#    A) 当前 PowerShell 会话有效
$env:JWT_SECRET_KEY = "粘贴上一步生成的串"

#    B) 长期生效：在 web_app\backend\ 下新建 .env 文件，写一行（python-dotenv 会自动读取）
JWT_SECRET_KEY=粘贴上一步生成的串
```

没设置也能启动，但控制台会打印 `[WARNING] JWT_SECRET_KEY 仍是默认示例值`，正式使用时务必设置。

#### 启动相关环境变量一览

| 变量 | 作用 | 默认值 |
|------|------|--------|
| `JWT_SECRET_KEY` | JWT 签名密钥 | 示例串（不安全，必须改） |
| `FLASK_DEBUG` | `1` 开启调试器 | `0`（关闭） |
| `FLASK_HOST` | 监听地址 | `127.0.0.1`（仅本机） |
| `FLASK_PORT` | 监听端口 | `5000` |
| `CORS_ORIGINS` | 允许跨域的来源，逗号分隔 | `http://localhost:3000,http://127.0.0.1:3000,http://localhost:8088,http://127.0.0.1:8088` |
| `ALLOW_INIT_DB` | `1` 才允许用 HTTP 调 `/api/init-db` | 关闭（推荐直接跑 `database.py`） |
| `NGROK_URL` | 支付回调用的公网地址 | 占位域名 |
| `ADMIN_INIT_PASSWORD` | 初始化时 admin 的初始口令 | `admin123`（仅建库那一次生效） |

把根目录的 `.env.example` **复制为仓库根目录的 `.env`**，或复制到 `web_app\backend\.env`，再逐行填值；**两处都会被读取（`web_app\backend\.env` 优先）**，`.env` 已被 `.gitignore` 排除，不会进仓库。
>
> 只想让手机/别的电脑访问演示，把 `FLASK_HOST` 设成 `0.0.0.0`；对外网开放时**不要**同时开 `FLASK_DEBUG`。

### 第三步：初始化数据库

```powershell
cd web_app\backend

# 安装 Python 依赖（9 项，已含 cryptography）
pip install -r requirements.txt

# 初始化数据库（创建 11 张表 + 默认 admin 账号 + 5 个分类）
python database.py
```

> ⚠️ `database.py` **只建表、不建库**，必须先执行第一步的 `CREATE DATABASE`，否则会报“无法打开登录所请求的数据库”。
>
> ⚠️ `requirements.txt` 共 9 项：`Flask / Flask-CORS / Flask-JWT-Extended / pyodbc / Pillow / Werkzeug / requests / python-dotenv / cryptography`。最后一项是早期版本漏掉的，`app.py` 会经 `alipay_pay.py` 间接 `import cryptography`，漏装的表现是 Flask 一启动就 `ModuleNotFoundError`。
>
> 初始化完成后库里只有 **admin** 一个账号（口令 `admin123`）和 5 个分类，**没有商品、没有 user1~user4**，这两样是靠种子脚本生成的，而种子脚本未提供 —— 详见[演示账号与演示数据](#演示账号与演示数据)。

### 第四步：启动项目

**方式一：开发模式（推荐，HMR 热更新）**

```powershell
# 终端 1 — 启动 Flask 后端
cd web_app\backend
python app.py
# 后端运行在 http://localhost:5000

# 终端 2 — 启动 Vite 前端
cd web_app\frontend
npm install    # 首次运行需要
npm run dev
# 前端运行在 http://localhost:3000
```

浏览器访问 **http://localhost:3000**

**方式二：一键启动脚本（本仓库未提供）**

> 本仓库里**没有** `start_dev.ps1`（开发模式）和 `start_tomcat.ps1`（Tomcat 模式），所以没有“双击即跑”的入口。请直接按方式一手动开两个终端，或用下面的 Tomcat 模式。

**方式三：Tomcat 生产模式（可选）**

需要 JDK 8+ 和 Tomcat 9：

```powershell
cd web_app\frontend
npm run build                       # 产物在 dist\

# 把 dist\ 里的全部内容复制到 %TOMCAT_HOME%\webapps\ROOT\
# 端口按 conf\server.xml 里的 Connector 配置（例如改成 8088）
# Flask 后端仍然要单独跑：cd web_app\backend; python app.py
```

访问 `http://localhost:8088`。注意前端调用后端的地址是各组件里写死的绝对地址 `http://localhost:5000`，Flask 必须继续跑在 5000。

> `public\WEB-INF\rewrite.config` 和 `web.xml` 是给 Tomcat 做前端路由回退用的（刷新子页面不 404），需要在 `%TOMCAT_HOME%\conf\context.xml` 的 `<Context>` 中启用 `RewriteValve` 才生效；不启用只影响刷新，首次进入仍可正常访问。

### 第五步：生成种子数据（可选）

```powershell
cd web_app\backend
python seed_30_products.py
```

> ⚠️ **该脚本【未提供】**，本仓库里没有 `seed_30_products.py`，也没有 `migrate_student_id.py`。想还原“30 件商品 + 多个测试账号”的演示效果，只能按[演示账号与演示数据](#演示账号与演示数据)里的办法手动造数据。
>
> 脚本本身会调用阿里云 DashScope（通义万相）为商品生成 AI 图片，需要有效的 API Key。**不需要 AI 生成图的话可以完全跳过这一步** —— `uploads` 目录里已经随仓库提供了 57 张现成商品图，用法见下一节。

---

## 配置说明

### 支付宝沙箱支付配置（如需使用支付功能）

> 不做支付演示可以整节跳过。但注意：`config.py` 里的密钥路径是占位值，**指向不存在的文件也不影响启动**，只有用户点“立即支付”时才会抛 `FileNotFoundError`。

#### 1. 密钥从哪来

1. 打开 https://open.alipay.com ，用支付宝账号登录 → 控制台 → **研发服务 / 沙箱环境**
2. 进入“沙箱应用”，页面顶部能看到 **APPID**（形如 `9021xxxxxxxxxxxx`），这就是要填进 `config.py` 的 `ALIPAY_APP_ID`
3. 在“开发信息 → 接口加签方式”里选 **RSA2（2048 位）**，点“设置/查看”，用沙箱页面提供的**支付宝开放平台密钥工具**（或自己用 `openssl`）生成一对密钥
4. 从工具里导出**两样东西**，别搞混：
   - **应用私钥**（PKCS#8，即 `-----BEGIN PRIVATE KEY-----` 那种）→ 对应 `ALIPAY_PRIVATE_KEY_PATH`
   - **支付宝公钥**（不是“应用公钥”！）→ 对应 `ALIPAY_PUBLIC_KEY_PATH`
5. 把应用公钥填到沙箱应用里完成“加签方式”设置（页面会让你粘贴公钥）

> 私钥/公钥文件都必须是**纯 Base64 文本**，不要保留 `-----BEGIN ...-----`、`-----END ...-----` 头尾，也不要有 BOM。代码 `alipay_pay.py` 会自己补 PEM 头尾：`_load_private_key` 拼 `BEGIN PRIVATE KEY`（即 PKCS#8），`_load_alipay_public_key` 拼 `BEGIN PUBLIC KEY`。

#### 2. 文件放在哪

仓库里已建好 `web_app\backend\keys\` 目录（内含一个说明文件），直接把两个密钥文件放进去，**不要用绝对路径**：

```
web_app\backend\keys\app_private_key.txt      ← 应用私钥（纯 Base64）
web_app\backend\keys\alipay_public_key.txt    ← 支付宝公钥（纯 Base64）
```

> 文件名可以自定，但要和下一节 `config.py` 里的文件名保持一致。

#### 3. config.py 里怎么填

`config.py` 已经用 `BASE_DIR` 拼好路径，你**只需要改 APPID**：

```python
ALIPAY_APP_ID = '你的沙箱APPID'        # ← 换成沙箱应用的真实 APPID

# 下面两行保持原样即可，文件按上一节的名字放进 keys\ 目录
ALIPAY_PRIVATE_KEY_PATH = os.path.join(BASE_DIR, 'keys', 'app_private_key.txt')
ALIPAY_PUBLIC_KEY_PATH  = os.path.join(BASE_DIR, 'keys', 'alipay_public_key.txt')

# 沙箱网关，别改成正式网关
ALIPAY_GATEWAY = 'https://openapi-sandbox.dl.alipaydev.com/gateway.do'
```

#### 4. 公网回调地址（ngrok）

异步通知（`/api/pay/notify`）必须能被支付宝访问到，本地 5000 端口得穿透出去：

```powershell
# 安装（winget 安装的 ngrok 不会自动进 PATH，实际路径在
# %LOCALAPPDATA%\Microsoft\WinGet\Packages\Ngrok.Ngrok_*\ngrok.exe）
winget install ngrok
ngrok config add-authtoken <你的 token>          # token 在 dashboard.ngrok.com 获取
ngrok http --url=<你的固定域名> 5000              # 固定域名需先在自己账号里预留
```

`config.py` 里对应：

```python
_DEFAULT_NGROK = 'https://你的固定域名.ngrok-free.dev'   # 换成你自己 ngrok 账号的固定域名
```

`ALIPAY_PUBLIC_BASE` 优先读环境变量 `NGROK_URL`，没设就退回 `_DEFAULT_NGROK`。**本包不含启动脚本**，所以手动启动时先设环境变量再跑 Flask：

```powershell
$env:NGROK_URL = "https://你的固定域名.ngrok-free.dev"
python app.py
```

**域名不一致的直接后果：付款成功但订单一直停在 `pending`**，因为支付宝异步回调打不进来。

#### 5. 沙箱买家账号

沙箱环境左侧“沙箱账号”里能查到**买家账号**（邮箱 + 登录密码 + 支付密码），付款时用这个账号登录。沙箱收银台不支持扫码，用“账号登录”方式。

#### 6. 自测顺序

1. 普通账号下单 → 卖家在自己订单里“确认” → 买家点“支付”
2. 应跳转到沙箱收银台，用买家账号登录付款
3. 付款后回到本站，订单状态应变为已支付；若一直 pending，先看 ngrok 域名、再看 `/api/pay/notify` 是否可达

#### 7. 常见报错对照

| 报错 | 原因 |
|------|------|
| 收银台或返回页提示 `invalid-app-id` / 应用不存在 | APPID 与密钥不是同一套沙箱环境，或用了正式环境的配置 |
| `ValueError: Could not deserialize key data` | 私钥是 PKCS#1（`BEGIN RSA PRIVATE KEY`）。用 `openssl pkcs8 -topk8 -inform PEM -in 旧.pem -outform PEM -nocrypt -out 新.pem` 转成 PKCS#8，或直接在密钥工具里选“非 Java 语言”的 PKCS#8 版本导出 |
| 支付成功但回调验签失败（日志里 `[Alipay-verify]` 打印了内容但返回 False） | `ALIPAY_PUBLIC_KEY_PATH` 填成了“应用公钥”，应填**支付宝公钥** |
| `FileNotFoundError: ...应用私钥...` | `keys\` 下没有放密钥文件，或文件名与 `config.py` 里的不一致 |
| 付款成功但订单不更新 | ngrok 没起 / 域名与 `ALIPAY_PUBLIC_BASE` 不一致 / 防火墙拦截 |

### 天气 API 配置

天气功能使用 OpenWeatherMap 免费 API。`config.py` 里 `WEATHER_API_KEY` 默认为**空字符串**，此时接口直接返回内置兜底数据（`temp: 22` 等），页面不会报错，只是天气不会变化。要用真实天气，去 https://openweathermap.org/api 注册免费 Key 填进去即可。免费版 60 次/分钟。

### AI 文生图配置

种子数据生成脚本 `seed_30_products.py` 需要 DashScope API Key：

1. 访问 https://dashscope.aliyun.com 注册并获取 API Key
2. 在 `seed_30_products.py` 中设置：
   ```python
   DASHSCOPE_API_KEY = '你的API Key'
   ```

---

## 项目结构

```
School_hand_transaction/
├── web_app/
│   ├── backend/                        # Flask 后端
│   │   ├── app.py                      # 主应用，45 个 API 路由
│   │   ├── config.py                   # 数据库、JWT、支付宝、天气配置
│   │   ├── database.py                 # pyodbc 连接 + 数据库初始化（11 张表）
│   │   ├── alipay_pay.py               # 支付宝 RSA2 签名/验签/支付URL构建
│   │   ├── seed_30_products.py         # 【未提供】30 件种子商品 + AI 图片生成
│   │   ├── migrate_student_id.py       # 【未提供】学号字段迁移脚本
│   │   ├── keys/                       # 存放应用私钥 / 支付宝公钥（纯 Base64 文本，含说明文件，密钥需自己放）
│   │   └── requirements.txt            # Python 依赖清单（9 项，含 cryptography）
│   ├── frontend/                       # Vue 3 前端
│   │   ├── src/
│   │   │   ├── views/                  # 页面视图（10 个）
│   │   │   │   ├── Home.vue            # 首页（搜索/分类/推荐/天气）
│   │   │   │   ├── ProductDetail.vue   # 商品详情（轮播/咨询/收藏/留言）
│   │   │   │   ├── Publish.vue         # 发布商品（AI分类/文生图）
│   │   │   │   ├── Profile.vue         # 个人中心（导航/设置/订单/收藏）
│   │   │   │   ├── Orders.vue          # 订单页面（支付/确认收货/评价）
│   │   │   │   ├── Chat.vue            # 私聊会话
│   │   │   │   ├── Admin.vue           # 后台管理（ECharts 仪表盘）
│   │   │   │   ├── Login.vue           # 登录页（5 种凭据）
│   │   │   │   ├── Register.vue        # 注册页
│   │   │   │   └── Favorites.vue       # 收藏页
│   │   │   ├── components/             # 通用组件（5 个）
│   │   │   │   ├── Navbar.vue          # 导航栏（登录/登出/角色切换）
│   │   │   │   ├── ProductCard.vue     # 商品卡片
│   │   │   │   ├── SearchFilter.vue    # 搜索筛选栏
│   │   │   │   ├── Pagination.vue      # 分页组件
│   │   │   │   └── WeatherInline.vue   # 天气组件
│   │   │   ├── App.vue                 # 根组件
│   │   │   ├── main.js                 # 路由（11 条）+ 路由守卫
│   │   │   └── style.css               # 全局样式
│   │   ├── public/                     # 静态资源
│   │   │   ├── favicon.svg
│   │   │   ├── icons.svg
│   │   │   └── WEB-INF/                # Tomcat 部署用（rewrite.config / web.xml，需启用 RewriteValve）
│   │   ├── index.html                  # HTML 入口
│   │   ├── package.json                # Node.js 依赖清单
│   │   ├── vite.config.js              # Vite 配置（代理到 Flask :5000）
│   │   ├── tailwind.config.js          # Tailwind CSS 配置（品牌色 #159857）
│   │   └── postcss.config.js           # PostCSS 配置
│   └── uploads/                        # 商品图 + 头像，60 个文件（57 商品图 + 3 头像，约 64.6 MB）
└── README.md                           # 本文件
```

> 本仓库里**没有**根目录的 `start_dev.ps1` / `start_tomcat.ps1`（一键启动脚本）、`seed_30_products.py`、`migrate_student_id.py`、`node_modules`、数据库备份文件。
> **打包时请排除 `__pycache__` 与 `*.pyc`**：Python 一运行就会重建这些缓存，而字节码里会原样保留源码中的字符串常量，等于把配置值又存了一份；`web_app\database` 是个空目录，可忽略。

---

## API 接口文档

### 认证模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | `/api/register` | 否 | 用户注册（学号+手机号+邮箱+密码） |
| POST | `/api/login` | 否 | 多凭据登录（ID/用户名/手机号/邮箱/学号），返回 JWT Token |

### 用户模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | `/api/user/profile` | JWT | 获取当前用户完整资料 |
| PUT | `/api/user/profile` | JWT | 更新个人资料（含头像上传） |
| PUT | `/api/user/change-password` | JWT | 修改密码（旧密码校验，新密码>=6位） |
| GET | `/api/users/<id>/profile` | 否 | 获取指定用户公开资料 |
| GET | `/api/users/<id>/reviews` | 否 | 获取指定用户收到的评价列表 |

### 商品模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | `/api/categories` | 否 | 获取全部分类（教材/数码/生活用品/服饰/运动器材） |
| GET | `/api/products` | 否 | 商品列表（支持关键词+价格区间+类别+成色筛选 + 排序 + 分页） |
| POST | `/api/products` | JWT | 发布商品（multipart/form-data，含多图上传） |
| GET | `/api/products/<id>` | 否 | 商品详情（含图片集+留言+浏览量自增） |
| PUT | `/api/products/<id>` | JWT | 编辑商品（仅卖家本人） |
| DELETE | `/api/products/<id>` | JWT | 下架商品（软删除，卖家或管理员） |
| GET | `/api/my-products` | JWT | 我的商品（卖家视角，含各状态） |

### 订单与支付模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | `/api/orders` | JWT | 下单购买（含自购检测） |
| GET | `/api/orders?role=buyer\|seller` | JWT | 我的订单列表（含评价状态） |
| PUT | `/api/orders/<id>/status` | JWT | 更新订单状态（含 valid_transitions + 角色权限双校验） |
| GET | `/api/pay/<id>` | JWT | 获取支付宝支付 URL（RSA2 签名） |
| POST | `/api/pay/notify` | 否(验签) | 支付宝异步通知回调（RSA2 验签 + 自动更新 paid） |
| GET | `/api/pay/return` | 否 | 支付宝同步跳转页面（HTML 支付结果） |

### 社交模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | `/api/products/<id>/favorite` | JWT | 收藏/取消收藏（toggle 模式） |
| GET | `/api/products/<id>/favorite` | JWT | 检查当前用户是否已收藏 |
| GET | `/api/favorites` | JWT | 我的收藏列表 |
| POST | `/api/products/<id>/messages` | JWT | 发送商品留言 |
| GET | `/api/products/<id>/messages` | 否 | 获取商品留言列表 |
| POST | `/api/consultations` | JWT | 发起私聊咨询（同一商品同一买家唯一会话） |
| GET | `/api/consultations/<id>` | JWT | 获取咨询详情（含消息列表） |
| POST | `/api/consultations/<id>/messages` | JWT | 发送咨询消息（已售/下架商品禁发） |
| GET | `/api/user/consultations` | JWT | 我的咨询列表（含最后消息预览） |

### 评价与推荐模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| POST | `/api/reviews` | JWT | 创建评价（仅completed订单，自动更新信用分） |
| POST | `/api/browse` | JWT | 记录浏览历史 |
| GET | `/api/recommend` | JWT | 个性化推荐（基于浏览+收藏，Top 12，同类热门） |
| POST | `/api/ai-classify` | 否 | AI 分类（关键词匹配 + 置信度） |

### 后台管理模块

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | `/api/admin/stats` | admin | 仪表盘统计（用户数/商品数/订单数/营收 + ECharts 图表数据） |
| GET | `/api/admin/users` | admin | 全平台用户列表 |
| PUT | `/api/admin/users/<id>` | admin | 编辑用户信息 |
| DELETE | `/api/admin/users/<id>` | admin | 删除用户（先清理关联数据，admin 不可删） |
| PUT | `/api/admin/users/<id>/ban` | admin | 封禁/解封用户（admin 不可封） |
| GET | `/api/admin/orders` | admin | 全平台订单列表 |
| GET | `/api/admin/products` | admin | 管理商品列表（支持 status 筛选） |
| PUT | `/api/admin/products/<id>/violate` | admin | 标记违规下架 |

### 基础设施

| 方法 | 路径 | 认证 | 说明 |
|------|------|------|------|
| GET | `/` | 否 | 服务信息 |
| POST | `/api/init-db` | 否 | 初始化表结构（**默认关闭**，需在服务器设 `ALLOW_INIT_DB=1` 才可用；只建 11 表 + admin + 5 分类，不含商品） |
| GET | `/uploads/<filename>` | 否 | 上传文件静态访问 |
| GET | `/api/weather` | 否 | 获取天气（OpenWeatherMap，默认北京，有降级兜底） |

---

## 数据库设计

### 表结构总览（11 张表）

```
users ──1:N──► products ──1:N──► product_images (CASCADE)
  │                 │
  ├──1:N──► favorites      ├──1:N──► messages
  ├──1:N──► orders ──1:N──► reviews
  ├──1:N──► consultations ──1:N──► consultation_messages
  └──1:N──► browse_history

categories ──1:N──► products
```

### 各表说明

| 表名 | 核心字段 | 关联关系 |
|------|---------|---------|
| `users` | id, username, student_id, phone, email, password_hash, role, credit_score, is_banned, avatar, signature, gender, birthday, address, created_at | 用户主表，被所有子表引用 |
| `categories` | id, name, icon | 5 个分类（教材/数码/生活用品/服饰/运动器材） |
| `products` | id, seller_id, category_id, title, price, original_price, condition, description, location, status, view_count, created_at | seller_id→users, category_id→categories |
| `product_images` | id, product_id, image_path, is_primary | product_id→products (ON DELETE CASCADE) |
| `orders` | id, product_id, buyer_id, seller_id, status, total_price, created_at, updated_at | product_id→products, buyer_id→users, seller_id→users |
| `favorites` | id, user_id, product_id, created_at, UNIQUE(user_id, product_id) | user_id→users, product_id→products |
| `messages` | id, product_id, sender_id, content, created_at | product_id→products, sender_id→users |
| `reviews` | id, order_id, reviewer_id, target_user_id, rating, content, created_at | order_id→orders, reviewer_id→users, target_user_id→users |
| `browse_history` | id, user_id, product_id, created_at | user_id→users, product_id→products |
| `consultations` | id, product_id, buyer_id, seller_id, created_at | product_id→products, buyer_id→users, seller_id→users |
| `consultation_messages` | id, consultation_id, sender_id, content, created_at | consultation_id→consultations, sender_id→users |

### 设计要点

- **过滤唯一索引**：`student_id`、`phone`、`email` 使用 `CREATE UNIQUE INDEX ... WHERE column IS NOT NULL`，允许多个 NULL 值共存
- **商品软删除**：`products.status` 控制商品可见性（active/removed/inactive/sold/reserved），不物理删除记录
- **订单状态机**：`pending → confirmed → paid → completed`，任意状态可 cancelled，`valid_transitions` 字典严格约束

---

## 演示账号与演示数据

先明确一件事：**本包不附带数据库数据**。所以演示账号取决于你走哪条路：

- **只跑过 `python database.py`（空库）** → 库里只有 `admin` 一个账号，其余账号需自己注册，见第 1、3 节
- **另外拿到了数据库备份并还原** → 库里会多出一批已有账号，见第 2 节

两套账号不要混着看。

### 1. 初始化脚本会自动创建什么

`python database.py` 只写两样东西：

- 管理员账号 **`admin` / `admin123`**（`users` 表 id=1，role=admin）
- 5 个商品分类：教材 / 数码 / 生活用品 / 服饰 / 运动器材

**它不会创建 user1~user4**。旧版本说明里写的“演示账号在数据库初始化时自动创建”不准确 —— 那 4 个普通账号是 `seed_30_products.py` 的产物，而该脚本【未提供】。

### 2. 如果另外拿到了数据库备份

还原后库里会有一批现成账号，可直接用于演示：

| id | 用户名 | 密码 | 角色 | 商品数 | 头像文件 |
|----|--------|------|------|--------|---------|
| 1 | admin | admin123 | 管理员 | 56 | `avatar_1_72726efe.jpg` |
| 2 | user1 | 12345678 | 普通用户 | 1 | `avatar_2_94649970.png` |
| 7 | user2 | 123456 | 普通用户 | 1 | `avatar_7_e5933f9d.jpg` |
| 13 | testuser_video | 需重置 | 普通用户（学号 2024001） | 1 | 无 |
| 14 | buyer_demo | 需重置 | 普通用户（学号 2025001） | 5 | 无 |

> 前三个账号可直接登录（注意 `user1` 是 `12345678`，不是 `123456`）；第 13、14 号口令未记录，用 admin 在后台重置为已知密码即可，也可以直接删掉重建。

### 3. 新设备上怎么凑齐演示账号

新库只有 admin，普通账号要自己注册：

| 用途 | 建议账号 | 密码 | 来源 |
|------|---------|------|------|
| 后台管理、商品审核 | admin | admin123 | 自动创建，无需操作 |
| 卖家（发布商品、确认订单） | seller1 | 123456 | http://localhost:3000/register |
| 买家（下单、支付、评价） | buyer1 | 123456 | 同上 |
| 双向评价/私聊的第二位 | buyer2 | 123456 | 同上；**要演示互评和私聊，至少需要 2 个普通账号** |

- 注册表单只强制 **用户名 + 密码（≥6 位）**；学号、手机号、邮箱都是选填，但填了就不能与其他账号重复（走的是过滤唯一索引）
- 登录支持 5 种凭据：ID / 用户名 / 手机号 / 邮箱 / 学号
- 账号建好后头像默认是空的，要显示头像按第 5 条挂文件名或直接上传

### 4. 商品图片：放在哪、怎么显示、不要怎么办

**存放路径**：`web_app\uploads\`（相对项目根目录，不含任何机器相关路径）

- 仓库内共 **60 个文件、约 64.6 MB**：57 张商品图（`p*.png` / `p*.jpg`）+ 3 张头像（`avatar_*`）
- 数据库里**不存完整路径**，`product_images.image_path` 只存文件名，例如 `p10_8ddf3e9d.png`
- 访问链路：Flask 路由 `GET /uploads/<filename>` 直接返回文件；前端把地址**写死**成 `http://localhost:5000/uploads/<文件名>`（`ProductCard.vue`、`Orders.vue`、`Chat.vue`）。**所以 Flask 必须跑在本机 5000 端口，改端口或换后端主机，所有图片都会裂**
- 新上传的图片按 `p{商品id}_{8位随机}.{扩展名}` 命名，头像按 `avatar_{用户id}_{8位随机}.{扩展名}`；允许 png / jpg / jpeg / gif / webp

**为什么空库时这些图一张都不显示**：`p1_xxx.jpg` 对应的是原数据库 `product_id=1` 那条商品，新库里没有这条记录，于是图片文件成了“孤儿”——文件在磁盘上，但没有任何商品引用它。

三种处理方式：

**① 手动发布商品（推荐，最省事）**
用 admin 或 seller 账号登录 → 发布商品 → 上传自己的图。文件会自动落到 `uploads` 并按新规则命名、写入 `product_images`，页面立刻正常。**不传图也能发布**：卡片会用商品标题首字当占位（`ProductCard.vue` 里有 `v-else` 兜底），不会出现裂图。

**② 复用仓库里的现成图**
`image_path` 只认文件名、不校验 `p{id}` 前缀，所以任意图都能挂到任意商品上：

```sql
USE SchoolHandTransaction;

-- 先看新发布的商品 id
SELECT id, title, seller_id FROM products ORDER BY id DESC;

-- 把仓库里的老图挂到某个商品上（is_primary=1 表示封面）
INSERT INTO product_images (product_id, image_path, is_primary)
VALUES (5, 'p10_8ddf3e9d.png', 1);
```

每件商品只应保留一张封面，需要换封面时：

```sql
UPDATE product_images SET is_primary = 0 WHERE product_id = 5;
UPDATE product_images SET is_primary = 1 WHERE product_id = 5 AND image_path = 'p10_8ddf3e9d.png';
```

**③ 完全不要图片**
```powershell
Remove-Item "web_app\uploads\*" -Force
```
`config.py` 启动时有 `os.makedirs(UPLOAD_FOLDER, exist_ok=True)`，目录会被自动重建，后续发布商品时按需上传即可。顺手的好处是仓库能从 64 MB 降到 200 KB 级别，交作业/传输更轻。

### 5. 头像怎么对上号

`users.avatar` 同样只存文件名。仓库内 3 张头像的文件名与 `users.id` 对应关系为 1 / 2 / 7：

```sql
UPDATE users SET avatar = 'avatar_1_72726efe.jpg' WHERE id = 1;   -- admin
UPDATE users SET avatar = 'avatar_2_94649970.png' WHERE id = 2;   -- user1
UPDATE users SET avatar = 'avatar_7_e5933f9d.jpg' WHERE id = 7;   -- user2
```

新库里 id 是按注册顺序递增的，对不上就把文件名换到实际 id 上。也可以在“个人中心 → 编辑资料”里重新上传，会生成 `avatar_{新id}_{随机}.png`；旧文件不会自动删除，可以手动清。

### 6. 不需要演示数据时怎么清

| 想清掉什么 | 做法 |
|-----------|------|
| 只要图片 | `Remove-Item "web_app\uploads\*" -Force` |
| 只要商品 | 先按下方依赖顺序清子表再删 `products`，或直接重建库 |
| 只要普通账号 | 先清子表再删 `users`，或直接用后台“删除用户”按钮 |
| 整个库重来 | DROP 全部表后重跑 `python database.py` |

干净重建（会把数据全部清掉，只留表结构和 admin）：

```sql
USE SchoolHandTransaction;
DROP TABLE consultation_messages, consultations, browse_history, reviews, messages,
           favorites, orders, product_images, products, categories, users;
```

```powershell
cd web_app\backend
python database.py
```

**删单个账号时的依赖顺序**（顺序错了会报 `DELETE 语句与 REFERENCE 约束冲突`）：
`reviews → consultation_messages → browse_history → messages → favorites → consultations → orders → products → users`

后台管理里的“删除用户”按钮内部就是按这个顺序清理的，走 UI 删最省事；`admin` 不允许被删除或封禁。

### 7. 建议的 5 分钟演示顺序

1. `admin` 登录 → 进后台看 ECharts 仪表盘（空库时图表数据为 0，可先用第 4 条②的办法造几件商品）
2. 卖家账号发布 2 件商品（每件带 1~3 张图）→ 首页能看到卡片
3. 买家账号搜索/筛选/排序 → 进商品详情 → 下单
4. 切回卖家 → 我的订单 → 确认订单
5. 买家 → 支付（配了支付宝会跳沙箱收银台；没配就演示到“确认”这一步）
6. 买家确认收货 → 双方互评 → 信用分变化
7. 买家发起私聊 / 收藏商品 → 回 admin 后台看用户管理、商品下架

---

## 常见问题

### Q1: 启动 Flask 后端时报错 `pyodbc.InterfaceError` / `Data source name not found`

**原因**：ODBC Driver 17 未安装，或 SQL Server 实例名配置不正确。**这是首次部署最常见的一条**，因为 `config.py` 里的实例名是占位值，必须改成本机的。

**解决**：
1. 确认已安装 ODBC Driver 17 for SQL Server
2. 改 `config.py` 开头的 `DB_SERVER`（`localhost\SQLEXPRESS` / `.\SQLEXPRESS` / `计算机名\SQLEXPRESS`），其余配置会自动引用它
3. 确认 SQL Server 的 TCP/IP 协议已启用
4. 确认数据库 `SchoolHandTransaction` 已创建（`database.py` 只建表不建库）

### Q2: 前端页面能打开但数据加载为空

**原因**：后端 Flask 未启动，或端口被占用，或 CORS 未配置。

**解决**：
1. 确认 Flask 后端已启动（访问 http://localhost:5000/api/categories 验证）
2. 检查 `vite.config.js` 中的代理配置是否正确
3. 确认 `Flask-CORS` 已安装并正确初始化

### Q3: 支付宝支付功能无法使用

**原因**：支付宝沙箱未配置，或 ngrok 内网穿透未启动。

**解决**：
1. 按上方"支付宝沙箱支付配置"章节完成配置
2. 确认 ngrok 已启动且固定域名可访问
3. 检查 `config.py` 中密钥路径是否存在且文件格式正确（纯 Base64，无 PEM 头尾）
4. 支付时在支付宝沙箱页面使用"账号登录"方式（非扫码）

### Q4: 图片上传失败

**原因**：`web_app\uploads\` 目录不存在或权限不足。

**解决**：程序启动时会自动创建 `uploads` 目录。如仍失败，手动创建：

```powershell
mkdir web_app\uploads
```

### Q5: 修改了 Vue 文件但不生效

**原因**：Vite HMR 可能未检测到文件变更。

**解决**：重启 Vite 开发服务器（Ctrl+C 后重新 `npm run dev`），或清除浏览器缓存后刷新。

### Q6: 删除用户时报错"DELETE 语句与 REFERENCE 约束冲突"

**说明**：此 Bug 已在最新代码中修复。`admin_delete_user` 函数会在删除用户前先按依赖顺序清理所有子表关联数据（reviews → consultation_messages → browse_history → messages → favorites → consultations → orders → products → users），并加了 try/except 异常回滚。

### Q7: 如何重置数据库？

`/api/init-db` 接口**默认是关闭的**：不带任何鉴权就能重建库，风险太大。

- 常规做法（推荐）：在 SSMS 里删表，然后回到命令行重新初始化
  ```sql
  DROP TABLE consultation_messages, consultations, browse_history, reviews, messages, favorites, orders, product_images, products, categories, users;
  ```
  ```powershell
  cd web_app\backend
  python database.py
  ```
- 确需通过 HTTP 调用：先在服务器上设 `ALLOW_INIT_DB=1` 再重启 Flask，用完记得改回 `0`。

### Q8: Flask 启动报 `ModuleNotFoundError: No module named 'cryptography'`

**原因**：`cryptography` 是启动期依赖（`app.py` → `alipay_pay.py` 顶层 `import`）。现版本已写入 `requirements.txt`，正常安装不会再缺；出现这条通常是装了旧包，或 `pip install` 中途失败。

**解决**：`pip install cryptography`，然后重新 `python app.py`。

### Q9: `npm run dev` 报 `vite requires Node.js version 20.19+`

**原因**：`vite 8` 的 `engines` 是 `^20.19.0 || >=22.12.0`，用 Node 18 直接拒绝启动。旧文档写的“Node 18+”是错的。

**解决**：升到 Node 20.19+ 或 22.12+（`node -v` 确认），再删掉 `node_modules` 和 `package-lock.json` 重装：`npm install`。

### Q10: 页面能打开，但商品图全是裂图 / `/uploads/xxx` 返回 404

按顺序排查：
1. **新库没商品**：这是最常见的原因。`uploads` 里的 57 张图对应的是原始数据库里的商品，新库里没有对应记录 → 图片没人引用。参见[演示账号与演示数据](#演示账号与演示数据)第 4 条。
2. **Flask 不在 5000**：前端把图片地址写死成 `http://localhost:5000/uploads/...`，后端换端口或换机器就全裂。
3. **文件名对不上**：`product_images.image_path` 只存文件名，去 `web_app\uploads\` 里核对有没有这个文件。
4. **直接访问验证**：浏览器打开 `http://localhost:5000/uploads/<某个已存在的文件名>`，能出图说明服务正常，问题在数据侧。

### Q11: 找不到 `start_dev.ps1`；或者 Python 脚本“一运行就退出、日志里什么都没有”

- 前者：一键脚本**不在仓库中**，请手动开两个终端（见“快速开始 第四步”）。
- 后者：多半是 `python` 命中了 Microsoft Store 的占位程序（`%LOCALAPPDATA%\Microsoft\WindowsApps\python.exe`，0 字节，退出码 9009）。用 `where python` 看解析结果，处理方法见[环境检验](#环境检验)下方的提示。

### Q12: 想连数据一起搬到另一台机器

仓库里没有数据库备份，两种做法：

1. **备份/还原（最稳）**：在已有数据的机器上，SSMS 右键数据库 → 任务 → 备份，得到 `.bak`；拷到新机器后还原（需同版本或更高版本的 SQL Server，且新建同名库）。还原后把 `uploads` 目录一并拷过去，图片就能对上。
2. **只导数据脚本**：SSMS 右键数据库 → 任务 → 生成脚本（选“架构和数据”），到新机器执行，再跑 `database.py` 补齐缺失对象。

> 直接拷 `.mdf` / `.ldf` 文件容易因权限和实例名不匹配打不开，不建议。

---

## 技术栈总览

| 层次 | 技术 | 版本 |
|------|------|------|
| 前端框架 | Vue 3 (Composition API) | 3.5.x |
| 构建工具 | Vite | 8.x |
| CSS 框架 | Tailwind CSS | 3.4.x |
| HTTP 客户端 | Axios | 1.16.x |
| 图表 | ECharts + vue-echarts | 6.x / 8.x |
| 路由 | Vue Router | 4.6.x |
| 后端框架 | Python Flask | 3.0.0 |
| 认证 | Flask-JWT-Extended | 4.6.0 |
| 跨域 | Flask-CORS | 4.0.0 |
| 数据库 | SQL Server Express | 2019+ |
| 数据库驱动 | pyodbc + ODBC Driver 17 | 5.x |
| 密码安全 | hashlib SHA256 | — |
| RSA 加解密 | cryptography | 41.x |
| AI 文生图 | 阿里云 DashScope (通义万相) | wan2.6-t2i |
| 支付 | 支付宝沙箱 (alipay.trade.page.pay) | RSA2 |
| 内网穿透 | ngrok | 3.x |
| 天气 API | OpenWeatherMap | 2.5 |
| 图片处理 | Pillow | 10.x |
| 部署 | PowerShell 5 + Tomcat 9 | — |

---

> **文档最后更新**：2026-12-04（补充移植说明、演示账号/图片/支付宝密钥配置；上一版 2026-06-02）
> **项目作者**：25-26-2 学期《Web程序设计》课程设计 · 主题1

---

## 许可证

本项目基于 [MIT License](LICENSE) 发布：可自由使用、修改、再分发，请保留原始版权与许可声明。