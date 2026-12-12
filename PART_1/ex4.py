
from ollama import Client
import json

client = Client(host="http://localhost:11434")
MODEL_NAME = "qwen3:1.7b"

messages = [
    {
        "role": "system",
        "content": (
            "Trích xuất tên và email từ văn bản. "
            "Trả về đúng một đối tượng JSON có hai trường "
            "name và email. Không giải thích."
        )
    },
    {
        "role": "user",
        "content": "Liên hệ: Lan Anh, email lananh@example.com"
    }
]

try:
    response = client.chat(
        model=MODEL_NAME,
        messages=messages,
        format={
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "email": {"type": "string"}
            },
            "required": ["name", "email"]
        },
        options={
            "temperature": 0.1,
            "num_predict": 200
        }
    )

    # Kiểm tra toàn bộ phản hồi
    print("Done:", response.done)
    print("Done reason:", response.done_reason)
    print("Prompt tokens:", response.prompt_eval_count)
    print("Generated tokens:", response.eval_count)

    result = response.message.content

    print("\nNội dung model trả về:")
    print(repr(result))

    if not result or not result.strip():
        print("Model trả về nội dung rỗng. Hãy kiểm tra model và Ollama.")
    else:
        data = json.loads(result)
        print("\nKết quả JSON:")
        print(json.dumps(data, ensure_ascii=False, indent=2))

except Exception as e:
    print(f"Lỗi: {type(e).__name__}: {e}")
