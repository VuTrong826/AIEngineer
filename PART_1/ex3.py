from ollama import Client
import os

client = Client(
    host = "http://localhost:11434"
)
MODEL_NAME = "qwen3:1.7b"
def ask(message, user_query):
    response = client.chat(
        model = MODEL_NAME,
        messages = [
            {
                "role" :"system",
                "content" : message,
            },
            {
                "role" : "user",
                "content" : user_query
            }
        ],
        options= {
            "temperature" : 0.2,
            "top_p" : 0.8,
            "num_predict" : 500
        }
    )
    return response["message"]["content"]
if __name__ == "__main__":
    message = "Bạn là một trợ lý AI hữu ích."

    user_query = "Python là gì?"

    response = ask(message, user_query)

    print(response)