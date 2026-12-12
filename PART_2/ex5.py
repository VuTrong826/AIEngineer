from ollama import Client
from prompt_engineer.prompt import *

MODEL_NAME = "qwen3:1.7b"

def generator():
    client = Client(
        host = "http://localhost:11434"
    )
    response = client.chat(
        model = MODEL_NAME,
        messages = [
            {
                "role" : "system",
                "content" : system_prompt
            },
            {
                "role" : "user",
                "content" : user_prompt_1,
            },
            {
                "role" : "assistant",
                "content" : "BUG"
            },
            {
                "role" : "user",
                "content" : user_prompt_2,
            },
            {
                "role" : "assistant",
                "content" : "FEATURE"
            },
                        {
                "role" : "user",
                "content" : user_prompt_3,
            },
            {
                "role" : "assistant",
                "content" : "QUESTION"
            },
            {"role" : "user", "content" : "Các bạn có thể thêm chế độ tối không?"}

        ]
    )
    return response["message"]["content"]
if __name__ == "__main__":
    print(generator())
