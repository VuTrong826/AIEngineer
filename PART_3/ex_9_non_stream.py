import httpx
import ollama

client = ollama.Client(
    host="http://localhost:11434",
    timeout=600,   # giây; non-stream phải chờ model viết xong nên đặt lớn
)
MODEL_NAME = "llama3.2:3b"


def chat(prompt: str) -> dict:
    response = client.chat(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        options={
            "num_predict": 4096,
            "num_ctx": 16384,
        },
        stream=False,   # mặc định là False, ghi ra cho rõ
    )

    return {
        "text": response.message.content,
        "done_reason": response.done_reason,
        "input_tokens": response.prompt_eval_count,
        "output_tokens": response.eval_count,
    }


if __name__ == "__main__":
    try:
        final = chat("Viết một bài blog bằng tiếng Việt về cách học lập trình.")
    except httpx.TimeoutException:
        print("Quá thời gian chờ! Hãy tăng timeout hoặc giảm num_predict.")
    except ConnectionError:
        print("Không kết nối được. Ollama đã chạy chưa?")
    except ollama.ResponseError as e:
        print(f"Lỗi từ Ollama ({e.status_code}): {e.error}")
    else:
        print(final["text"])
        print("Lý do dừng  :", final["done_reason"])
        print("Input tokens:", final["input_tokens"])
        print("Output tokens:", final["output_tokens"])