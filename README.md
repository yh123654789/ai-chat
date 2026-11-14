# AI 聊天助手（Vue 3 + FastAPI + 本地 Ollama）

一个前端 Vue 3、后端 FastAPI 的流式对话 Demo，默认连接本机 Ollama 运行的模型，不依赖任何在线 API，也没有密钥成本。

## 技术栈

| 层 | 技术 |
| --- | --- |
| 前端 | Vue 3 + Vite（SSE 流式接收） |
| 后端 | FastAPI + httpx + python-dotenv |
| 模型 | Ollama（默认 `qwen3:14b-q4_K_M`，可改） |

## 目录结构

```
ai-chat/
├── backend/                后端
│   ├── main.py             FastAPI 主程序（SSE 流式转发）
│   ├── test_api.py         接口连通性测试脚本
│   ├── requirements.txt    依赖
│   └── .env.example        环境变量模板（复制成 .env 使用）
└── frontend/               前端
    ├── src/App.vue         聊天界面
    └── vite.config.js
```

## 运行

### 0. 准备模型

```bash
ollama pull qwen3:14b-q4_K_M
ollama serve
```

### 1. 后端

```bash
cd backend
python -m venv ../venv
../venv/Scripts/activate        # PowerShell: ../venv/Scripts/Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 2. 前端

```bash
cd frontend
npm install
npm run dev
```

浏览器打开 Vite 提示的地址，即可对话。

## 配置

- 模型名、接口地址在 `backend/main.py` 里改：`url` 与 `payload["model"]`。
- 若改用云端 API，把 `backend/.env.example` 复制为 `backend/.env`，填入 `DEEPSEEK_API_KEY`。
- **`.env` 已在 `.gitignore` 中排除，不会进入版本库。**

## 注意

- Ollama 的地址必须写 `127.0.0.1`，写 `localhost` 在部分环境下会解析失败。
- 14B 模型首次加载需要几秒；显存不足时会回落到 CPU，速度会明显变慢。
- 上下文别开太大，12 GB 显存建议控制在 8K 左右。
