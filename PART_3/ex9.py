import ollama 

client = ollama.Client(
    host = "http://localhost:11434"
)
MODEL_NAME = "llama3.2:3b"

def stream_chat(prompt : str ) -> str : 
    response = client.chat(
        model= MODEL_NAME,
        options= {
            "num_predict" : 8000,
            "num_ctx" : 18348
        },
        messages= [ 
            {
            "role" : "user",
            "content" : prompt 
            }
        ],
        stream = True
    )
    full_response = []
    last = None
    for res in response:
        text = res.message.content or ""
        peice = res["message"]["content"]
        print(peice, end ="", flush=True)
        full_response.append(text)
        last = res

    print()
    return {
        "text": "".join(full_response),
        "done_reason": last.done_reason if last else None,
        "input_tokens": last.prompt_eval_count if last else None,
        "output_tokens": last.eval_count if last else None,
    }

if __name__ == "__main__":
    final = stream_chat("Viet mot bai blog dai ve...")

    print("Lý do dừng  :", final["done_reason"])
    print("Input tokens:", final["input_tokens"])
    print("Output tokens:", final["output_tokens"])