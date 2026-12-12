import ollama

client = ollama.Client(
    host = "http://localhost:11434"
)

MODEL_NAME = "llama3.2:3b"

KNOWLEGD_BASE = [
    "Gói Enterprise được hoàn tiền 100% trong vòng 30 ngày kể từ ngày kích hoạt.",
    "Gói Pro chỉ được hoàn tiền trong vòng 14 ngày và trừ 10% phí xử lý.",
    "Hỗ trợ kỹ thuật của gói Enterprise phản hồi trong vòng 2 giờ, 24/7.",
    "Gói Free không hỗ trợ hoàn tiền vì đây là gói miễn phí.",
]

def retrieve(query : str , k : int = 2) -> list[str]:
    query_words = set(query.lower().split())
    scored = []
    for chunk in KNOWLEGD_BASE:
        overlaps = len(query_words & set(query.lower().split()))
        scored.append((overlaps, chunk)) # lưu cặp (điểm, đoạn văn)

    scored.sort(reverse = True, key = lambda pair: pair[0])
    return [chunk for score, chunk in scored[:k] if score > 0]

def answer_with_rag(question :str) -> str:

    # 1.RETRIEVE
    context_chunks = retrieve(question)
    context = "\n".join(f"- {c}" for c in context_chunks)

    #2.AUGMENT 
    prompt = (
        "Chỉ dựa vào TÀI LIỆU dưới đây để trả lời. "
        "Nếu tài liệu không chứa câu trả lời, hãy nói 'Tôi không tìm thấy thông tin.'\n\n"
        f"TÀI LIỆU:\n{context}\n\n"
        f"CÂU HỎI: {question}"
    )
    #3. GENERATE 
    response = client.chat(
        model = MODEL_NAME,
        options= {
            "num_predict" : 10000,
            "temperature" : 0.2
        },
        messages= [
            {
                "role" : "system",
                "content" : "Bạn là một chuyên gia thanh chăm sóc khách hàng !"
            },
            {
                "role" : "user",
                "content" : prompt
            }
        ]
    )
    return response["message"]["content"]

if __name__ == "__main__":
    print(answer_with_rag(input("Nhap query user : ")))