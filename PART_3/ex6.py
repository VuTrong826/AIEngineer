import time
import ollama

SYSTEM_PROMPT = "Bạn là trợ lý hỗ trợ khách hàng của công ty ABC."

LARGE_KNOWLEDGE_BASE = """
Chính sách đổi trả: ABC
Giờ làm việc: 12:00
Bảng giá: 200$
"""

MODEL_NAME = "llama3.2:3b"

client = ollama.Client(host="http://localhost:11434")


def cache_prompt(question: str) -> str:
    start = time.time()

    response = client.chat(
        model=MODEL_NAME,
        options={
            "num_predict": 2048,
            "temperature": 0.1,
            "num_ctx": 8192,
        },
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT + "\n\n" + LARGE_KNOWLEDGE_BASE,  # prefix cố định
            },
            {"role": "user", "content": question},  # phần thay đổi để ở cuối
        ],
        keep_alive="30m",
    )

    elapsed = time.time() - start
    print(f"Thời gian: {elapsed:.2f}s")
    print(f"prompt_eval_count (token prompt phải xử lý): {response['prompt_eval_count']}")
    print(f"eval_count (token sinh ra): {response['eval_count']}")

    return response["message"]["content"]


if __name__ == "__main__":
    print(cache_prompt("Giờ làm việc của công ty là mấy giờ?"))
    print("-" * 40)
    print(cache_prompt("Bảng giá là bao nhiêu?"))