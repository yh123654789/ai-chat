from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import httpx
import os
from dotenv import load_dotenv
from pathlib import Path

app = FastAPI()

# 配置跨域，允许前端访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 读取环境变量（即使现在用本地模型，保留这段防止报错） ---
BASE_DIR = Path(__file__).resolve().parent
env_path = BASE_DIR / ".env"
load_dotenv(dotenv_path=env_path)
API_KEY = os.getenv("DEEPSEEK_API_KEY")
# -------------------------------------------------------------

async def event_generator(user_prompt: str):
    # 注意 1：这里必须是 127.0.0.1，不能用 localhost
    url = "http://127.0.0.1:11434/v1/chat/completions" 
    
    payload = {
        # 注意 2：这里必须和你 ollama list 里的名字一字不差
        "model": "qwen3:14b-q4_K_M", 
        "messages": [{"role": "user", "content": user_prompt}],
        "stream": True,
    }
    headers = {
        "Authorization": "Bearer ollama",
        "Content-Type": "application/json"
    }
    
    # 注意 3：timeout 改成了 300 秒，给 14B 模型留足加载时间
    async with httpx.AsyncClient(timeout=300.0) as client:
        async with client.stream("POST", url, headers=headers, json=payload) as response:
            
            # 如果 Ollama 报错，这里会把真实原因打印在 VS Code 终端里
            if response.status_code != 200:
                error_data = await response.aread()
                print("\n❌❌❌ 大模型报错啦 ❌❌❌")
                print(f"状态码: {response.status_code}")
                print(f"错误详情: {error_data.decode('utf-8')}")
                print("❌❌❌❌❌❌❌❌❌❌❌❌❌\n")
                yield f"data: 抱歉，AI连接失败: {response.status_code}\n\n"
                return

            # 流式接收并推给前端
            async for line in response.aiter_lines():
                if line.startswith("data:"):
                    data = line[len("data:"):].strip()
                    if data == "[DONE]":
                        break
                    yield f"data: {data}\n\n"

@app.get("/chat")
async def chat(prompt: str):
    return StreamingResponse(event_generator(prompt), media_type="text/event-stream")