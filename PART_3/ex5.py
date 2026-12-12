import ollama

client = ollama.Client(
    host = "http://localhost:11434"
)
SYSTEM_PROM = "Bạn là trợ lý học lập trình thân thiện, trả lời ngắn gọn bằng tiếng Việt."
MODEL_NAME = "llama3.2:3b"
MAX_TURNS = 6


messages : list[dict] = [{"role" : "system", "content" : SYSTEM_PROM}]

#TRUNCATION - cắt lượt cũ. Chỉ giữ system prompt + N lượt gần nhất.
def trim_history(messages : list[dict]) -> list[dict]:
    system = messages[:1]
    history = messages[1:]

    if len(history) > MAX_TURNS*2:
        history = history[-MAX_TURNS*2:]
    while history and history[0]["role"] != "user":
        history = history[1:]
    return system + history

def generator_llm(user_text : str ) -> str:
    global messages
    messages.append(
        {
            "role" : "user",
            "content" : user_text
        }
    )
    messages = trim_history(messages)
    try:
        response = client.chat(
            model= MODEL_NAME,
            messages = messages,
            options= {
                "temperature" : 0.2,
                "top_p" : 0.8,
                "num_predict" : 2048
            },
            stream= True,
            think= False
        )
        full_response = ""
        for resp in response:
            peice = resp["message"]["content"]
            print(peice, end ="", flush = True)
            full_response += peice
        print()
    except Exception as e:
        messages.pop() 
        print(f"\n[Error]")
        return ""
    
    messages.append(
        {
            "role" : "assistant",
            "content" : full_response

        }
    )
    return full_response

if __name__ == "__main__":
    try:
        while True:
            user_text=input("Ban : ").strip()
            if user_text.lower() == "ket thuc":
                print("Bye")
                break
            if not user_text :
                continue
            print("Bot : ", end ="")
            generator_llm(user_text)
    except KeyboardInterrupt:
        print("\n Bye")