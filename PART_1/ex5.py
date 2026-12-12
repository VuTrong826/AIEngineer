# from ollama import Client
# MODEL_NAME = "qwen3:1.7b"
# def generator(system_prompt : str , user_query : str) -> str:
#     client = Client(
#         host = "http://localhost:11434"
#     )
#     response = client.chat(
#         model = MODEL_NAME,
#         messages = [
#             {"role" : "system" , "content" : system_prompt},
#             {"role" : "user" , "content" : user_query}
#         ],
#         options= {
#             "num_predict" : 1024
#         }
#     )
#     answer = response["message"]["content"]
#     print(answer)
#     return answer

# if __name__ == "__main__":
#     system_prompt = "Bạn là trợ lý trả lời ngắn gọn, trung thực."
#     user_query =     '''Trong thư viện Python 'requests', hãy cho biết CHÍNH XÁC tên hàm dùng để 
#     gửi request có tự động retry theo cấp số nhân. Nếu không chắc chắn có hàm như 
#     vậy, hãy nói rõ 'Tôi không chắc' thay vì đoán.'''
#     generator(system_prompt, user_query)

from ollama import AsyncClient
import asyncio

MODEL_NAME = "qwen3:1.7b"
async def generator(system_prompt : str, user_query : str ) -> str:
    client = AsyncClient(
        host = "http://localhost:11434"
    )
    response = await client.chat(
        model = MODEL_NAME,
        messages= [
            {"role" : "systemt", "content" : system_prompt},
            {"role" : "user", "content" : user_query}
        ],
        options= {
            "num_predict" : 1024
        }
    )
    answer = response["message"]["content"]
    print(answer)
    return answer

if __name__ == "__main__":
    system_prompt = "Bạn là trợ lý trả lời ngắn gọn, trung thực."
    user_query = '''Trong thư viện Python 'requests', hãy cho biết CHÍNH XÁC tên hàm dùng để 
     gửi request có tự động retry theo cấp số nhân. Nếu không chắc chắn có hàm như 
     vậy, hãy nói rõ 'Tôi không chắc' thay vì đoán.'''
    asyncio.run(generator(system_prompt, user_query))
