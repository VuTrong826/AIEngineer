from ollama import Client

MODEL_NAME = "qwen3:1.7b"

tools = [
    {
        "name": "get_stock_price",
        "description": "Lấy giá cổ phiếu hiện tại theo mã. Dùng khi user hỏi về giá cổ phiếu.",
        "input_schema": {
            "type": "object",
            "properties": {
                "symbol": {"type": "string", "description": "Mã cổ phiếu, vd 'ACME'"}
            },
            "required": ["symbol"],
        },
    }
]

def get_stock_price(symbol : str) -> str:

    price = {
        "ACME" : 142.50
    }.get(symbol.upper())
    return f"{price}" if price is not None else "unknown"
messages = [
    {"role" : "user", "content" : "Giá cổ phiếu ACME hiện tại là bao nhiêu USD?"}
]
client = Client(
        host = "http://localhost:11434" )
response = client.chat(
    model = MODEL_NAME,
    tools = tools,
    messages = messages
    , options= {
        "num_predict" : 2048
    }
    )
print(response)
# 2. Model asks to use the tool
if response.stop_reason == "tool_use":
    messages.append({"role": "assistant", "content": response.content})
    tool_results = []
    for block in response.content:
        if block.type == "tool_use":
            result = get_stock_price(**block.input)  # execute the real call
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": result,
            })
    messages.append({"role": "user", "content": tool_results})

    # 3. Send the real data back; the model answers grounded in it
    final = Client.chat(
        model = MODEL_NAME,
        tools = tools,

        messages = messages
        , options= {
            "num_predict" : 2048
        }
        )
    print(next(b.text for b in final.content if b.type == "text"))