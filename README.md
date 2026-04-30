# AI Resume Generator (方案B原型)

这是一个基于本地客户端 + 后端 API 的简历生成原型。

## 目标
- 本地保存求职者个人资料库
- 使用截图 OCR 读取招聘信息
- 通过 API Key / 配额控制远程生成能力
- 后端调用 AI 模型生成针对性简历

## 目录结构
- `backend/`：FastAPI 后端服务
- `client/`：静态前端示例

## 快速启动

1. 进入后端目录

```powershell
cd "d:\VSCode work\vscodeAIJL\backend"
```

2. 安装依赖

```powershell
python -m pip install -r requirements.txt
```

3. 创建配置文件

```powershell
copy ..\.env.example ..\.env
```

4. 启动服务

```powershell
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

5. 启动客户端静态页面

你可以直接打开 `client/index.html`，也可以推荐用本地静态服务器启动，避免浏览器跨域问题：

```powershell
cd client
python -m http.server 5500
```

然后访问 `http://127.0.0.1:5500`。

## 分发说明

- 客户端支持配置后端地址，默认是 `http://127.0.0.1:8000`。
- 如果你希望用户连接你的集中部署后端，只需把你的服务地址填入“后端服务地址”。
- 这样用户只需保留客户端页面即可，而你的后端负责实际 AI 调用与配额控制。

## 管理员面板

管理入口在 `client/admin.html`。管理员可通过管理员令牌：
- 创建新的 API Key
- 查询已有 Key 列表

后台接口：
- `POST /admin/api-keys`
- `GET /admin/api-keys`

## 一键启动

可直接运行仓库根目录下的启动脚本：

- `run_backend.bat`：启动后端 API
- `run_client.bat`：启动本地静态客户端
- `start_all.bat`：同时打开后端与客户端两个窗口

## 重要说明
- 后端 `/api/v1/generate-resume` 需要 `x-api-key` 请求头
- `admin/api-keys` 需要 `x-admin-token` 请求头
- 若未配置 `OPENAI_API_KEY`，后端会返回本地模拟文本
- 你也可以直接使用 `backend/create_api_key.py` 在本机创建 Key

示例：

```powershell
python backend/create_api_key.py
```

## API 示例

生成简历：

```http
POST /api/v1/generate-resume
x-api-key: <your-key>
Content-Type: application/json
```

## 继续开发
- 增加 `client/` 认证与更完整的本地数据管理
- 在后端实现更严格的 Key 管理与审计
- 结合本地 OCR 实现截图识别
