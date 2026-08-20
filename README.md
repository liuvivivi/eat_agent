# Eat Agent — AI 角色对话机器人

微信风格的 AI 对话机器人。左侧列表是不同的 AI 角色，点进去即可和该角色聊天。后端 Python，前端 Vue 3 PWA，可安装到手机/电脑桌面，一套代码适配双端。

## 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.11+ · FastAPI · Uvicorn · SQLAlchemy(async) · SQLite |
| 大模型 | DeepSeek（`deepseek-chat`，兼容 OpenAI 协议，流式输出） |
| 前端 | Vue 3 · Vite · TypeScript · Pinia · Vue Router · vite-plugin-pwa |
| 部署 | Nginx + systemd + Let's Encrypt（针对 2核2G 优化） |

## 目录结构

```
eat_agent/
├── backend/            # FastAPI 后端
│   ├── app/
│   │   ├── main.py     # 入口 + 鉴权中间件
│   │   ├── config.py   # 配置（读 .env）
│   │   ├── personas.py # ★ 固定预设角色（改这里加角色）
│   │   ├── models.py   # SQLAlchemy 模型
│   │   ├── schemas.py  # Pydantic 模型
│   │   ├── core/db.py  # SQLite 引擎（WAL）
│   │   ├── llm/deepseek.py  # DeepSeek 流式客户端
│   │   └── api/        # personas / conversations / messages 路由
│   └── requirements.txt
├── frontend/           # Vue 3 PWA
│   └── src/
│       ├── views/      # ChatListView（列表）、ChatView（聊天）
│       ├── components/ # PersonaList / MessageBubble / ChatInput
│       ├── stores/     # Pinia
│       └── api/        # REST + SSE 客户端
└── deploy/             # nginx.conf / systemd 单元 / deploy.sh
```

## 本地开发

### 1. 后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env    # 填入 DEEPSEEK_API_KEY
uvicorn app.main:app --reload --port 8000
```

验证：浏览器打开 `http://localhost:8000/api/health` 应返回 `{"status":"ok"}`。

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

打开 `http://localhost:5173`，前端已配置 `/api` 代理到后端 8000 端口。

## 部署到服务器（2核2G）

```bash
# 1. 把项目上传到服务器（任选其一）
git clone <你的仓库> ~/eat_agent
# 或 scp -r ./eat_agent user@server:~/

# 2. 在服务器上执行部署脚本
cd ~/eat_agent
./deploy/deploy.sh      # 首次运行前先改 deploy.sh 顶部的 DOMAIN

# 3. 填 API Key
nano backend/.env       # 填入 DEEPSEEK_API_KEY
sudo systemctl restart eat-agent

# 4. 申请 HTTPS（PWA 必需）
sudo certbot --nginx -d 你的域名
```

部署脚本会自动完成：装依赖 → 建 Python 虚拟环境 → 构建前端 → 配置 Nginx（含 SSE 流式关键配置）→ 注册 systemd 开机自启。

## 配置说明（backend/.env）

| 变量 | 说明 |
|---|---|
| `DEEPSEEK_API_KEY` | 必填，到 platform.deepseek.com 申请 |
| `DEEPSEEK_MODEL` | 默认 `deepseek-chat`；推理场景可用 `deepseek-reasoner` |
| `ACCESS_TOKEN` | 留空则无需鉴权；填一个随机字符串可保护服务 |
| `MAX_HISTORY_MESSAGES` | 发给模型的历史消息条数（滑动窗口） |

> 若设置了 `ACCESS_TOKEN`，前端需在浏览器里执行一次
> `localStorage.setItem('eat_agent_token', '你的token')` 后刷新。

## 自定义角色

编辑 `backend/app/personas.py` 的 `PERSONAS` 列表，加一条即可：

```python
Persona(
    id="lawyer",                 # 唯一 id
    name="法律顾问",              # 列表显示名
    avatar="⚖️",                 # emoji 头像
    description="法律咨询",        # 列表简介
    system_prompt="你是一名专业法律顾问……",  # 人设
),
```

重启后端后，前端列表会自动出现新角色。

## 常用运维命令

```bash
sudo systemctl status eat-agent    # 查看后端状态
sudo journalctl -u eat-agent -f    # 实时日志
sudo systemctl restart eat-agent   # 重启后端
```
