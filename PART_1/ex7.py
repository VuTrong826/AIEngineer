from typing import Literal
from ollama import Client
from pydantic import BaseModel

MODEL_NAME = "qwen3:1.7b"
client = Client(host="http://localhost:11434")


class OrderInfo(BaseModel):
    order_id: str
    total_usd: float
    status: Literal["pending", "shipped", "delivered", "cancelled"]


def generator():
    text = "Đơn #A-1042 trị giá 59.9 đô, hiện đang được giao."
    response = client.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": (
                    "Trích xuất thông tin đơn hàng. "
                    "status phải là một trong: pending, shipped, delivered, cancelled "
                    "(đang được giao = shipped).\n"
                    f"{text}"
                ),
            }
        ],
        format=OrderInfo.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_predict": 1024},
    )
    order = OrderInfo.model_validate_json(response.message.content)
    print(order.order_id, order.total_usd, order.status)
    return order


if __name__ == "__main__":
    generator()