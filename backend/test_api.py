import os
import httpx
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("DEEPSEEK_API_KEY")

# 第一步：检查本地读取到的 Key 格式对不对
print("-" * 30)
print(f"1. 读到的 Key 是: '{key}'")
if key:
    print(f"2. Key 的长度是: {len(key)} 个字符 (正常应该是 35 个字符)")
    if len(key) != 35:
         print("⚠️ 警告：长度不对，可能包含多余空格或没填完整！")
else:
    print("⚠️ 警告：根本没有读到 Key，检查 .env 文件是不是建错位置了！")

# 第二步：直接去请求大模型
url = "https://api.deepseek.com/chat/completions"
headers = {
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json"
}
payload = {
    "model": "deepseek-chat",
    "messages": [{"role": "user", "content": "你好"}],
    "stream": False
}

print("-" * 30)
print("正在发送请求...")
try:
    response = httpx.post(url, headers=headers, json=payload, timeout=15)
    print(f"返回状态码: {response.status_code}")
    print(f"返回内容: {response.text}")
except Exception as e:
    print(f"请求报错: {e}")
print("-" * 30)