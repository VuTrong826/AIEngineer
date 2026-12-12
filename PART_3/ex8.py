import ollama

client = ollama.Client(
    host = "http://localhost:11434"
)

MODEL_NAME = "llama3.2:3b"
SYSTEM_PROMPT = "Bạn là trợ lý hữu ích. Khi người dùng hỏi về thời tiết, hãy gọi tool get_weather."


def get_weather(city : str , unit :str = "celsius")-> str:
    return f"{city} : 28 độ C, nắng nhẹ"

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
messages = [
    {
        "role" : "system",
        "content" : SYSTEM_PROMPT
    },
    {
        "role" : "user",
        "content" : "Hà Nội hôm nay thời tiết thế nào?"
    }
]
def func_get_weather():
    response = client.chat(
        model = MODEL_NAME,
        options= {
            "num_predict" :2048,
            "temperature" : 0.1
        },
        messages = messages,
        tools= tools
    )
    if response.message.tool_calls:
        messages.append(response.message)

        for call in response.message.tool_calls:
            result = get_weather(**call.function.arguments)
            messages.append({
                "role" : "tool",
                "tool_name" : call.function.name,
                "content" : result
            })
        final = ollama.chat(model=MODEL_NAME, messages=messages, tools=tools)
        print(final.message.content)
    else:
        print(response.message.content)

if __name__ == "__main__" :
    func_get_weather()