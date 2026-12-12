import json
from ollama import Client
from pydantic import BaseModel
from prompt_engineer.prompt import SYSTEM

MODEL_NAME = "qwen3:1.7b"


class DonHang(BaseModel):
    san_pham: str
    so_luong: int
    size: str
    thanh_pho: str


def generator() -> str:
    client = Client(host="http://localhost:11434")
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Tôi muốn đặt 2 áo thun size L, giao về Hà Nội."},
            {
                "role": "assistant",
                "content": '{"san_pham": "áo thun", "so_luong": 2, "size": "L", "thanh_pho": "Hà Nội"}',
            },
            {"role": "user", "content": "Cho mình 1 quần jean size 30, ship Đà Nẵng nhé."},
            {
                "role": "assistant",
                "content": '{"san_pham": "quần jean", "so_luong": 1, "size": "30", "thanh_pho": "Đà Nẵng"}',
            },
            {"role": "user", "content": "Đặt giúp 5 quần jean size 23, gửi vào TP HCM."},
        ],
        format=DonHang.model_json_schema(),  # ép đầu ra theo schema
        think=False,                         # tắt <think> của qwen3
        options={"temperature": 0},          # kết quả ổn định
    )
    return response["message"]["content"]


if __name__ == "__main__":
    raw = generator()
    data = DonHang.model_validate_json(raw)
    print(data)
    print(json.dumps(data.model_dump(), ensure_ascii=False, indent=2))