import requests
import json

url = "http://localhost:1234/v1/chat/completions"
key = "sk-lm-KBiFZJzj:UDgF5ieF5Zl6iL2VAOtI"

payload = {
    "model": "qwen/qwen3.6-35b-a3b",
    "messages": [{"role": "user", "content": "Say hello."}],
    "max_tokens": 10
}

headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

try:
    r = requests.post(url, json=payload, headers=headers, timeout=30)
    with open("C:\\Users\\Rob\\.lmstudio\\chat_test_result.txt", "w") as f:
        f.write(f"Status: {r.status_code}\nResponse: {r.text[:200]}")
except Exception as e:
    with open("C:\\Users\\Rob\\.lmstudio\\chat_test_result.txt", "w") as f:
        f.write(f"Error: {e}")
