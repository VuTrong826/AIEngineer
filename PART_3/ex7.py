import ollama 

MODEL_NAME = "llama3.2:3b"
client = ollama.Client(
    host = "http://localhost:11434"
)

tools = [
    {
        "type" : "function",
        "function" : {
            "name" : "get_weather",
            "description" : (
                "Lấy thời tiết hiện tại của một thành phố. "
                "Gọi khi người dùng hỏi về nhiệt độ, thời tiết, hoặc trời mưa/nắng."
            ),
            "parameters" : {
                "type" : "object",
                "properties" : {
                    "city": {"type": "string", "description": "Tên thành phố, ví dụ: Hà Nội"},
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Đơn vị nhiệt độ",
                    },
                },
                "required": ["city"],
            },
        },
    }
]
SYSTEM_PROMPT = "Bạn là trợ lý hữu ích. Khi người dùng hỏi về thời tiết, hãy gọi tool get_weather."

# dữ liệu giả
def get_weather(city: str, unit: str = "celsius") -> str:
    return f"{city}: 28°{'C' if unit == 'celsius' else 'F'}, trời nắng nhẹ"  

def function_calling(user_text: str):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]
    response = client.chat(
        model=MODEL_NAME,
        options={"num_predict": 2048, "temperature": 0.1},
        messages=messages,
        tools=tools,
    )
    message = response["message"]

    if message.get("tool_calls"):
        messages.append(message)  # giữ lại lượt gọi tool của model
        for call in message["tool_calls"]:
            result = get_weather(**call["function"]["arguments"])
            messages.append({
                "role": "tool",
                "content": result,
                "tool_name": call["function"]["name"],
            })

        final = client.chat(model=MODEL_NAME, messages=messages, tools=tools)
        print(final["message"]["content"])
    else:
        print(message["content"])
if __name__ == "__main__":
    function_calling("Hà Nội hôm nay thời tiết thế nào?")