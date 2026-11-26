import ollama
MODEL_NAME = "llama3.2:3b"

SYSTEM_PROM = "Bạn là trợ lý học lập trình thân thiện, trả lời ngắn gọn bằng tiếng Việt."
messages : list[dict] = [{"role" : "system", "content" :  SYSTEM_PROM}]

client = ollama.Client(
    host = "http://localhost:11434"
)
def system_prompt_llm(user_text : str) -> str:
    messages.append(
        {
            "role" : "user",
            "content" : user_text 
        }
    )
    response = client.chat(
        model = MODEL_NAME,
        options= {
            "num_predict" : 2048,
            "temperature" : 0.2
        },
        messages= messages,
        stream= True
    )
    full_reposne = ""
    for chunk in response:
        piece = chunk["message"]["content"]
        print(piece, end = "",flush = True)
        full_reposne += piece
    print()

    messages.append({
        "role" : "assistant",
        "content" : full_reposne
    })
    return full_reposne

if __name__ == "__main__":
    system_prompt_llm("Chào bạn, mình tên An.")
    system_prompt_llm("Mình vừa nói tên mình là gì?")
