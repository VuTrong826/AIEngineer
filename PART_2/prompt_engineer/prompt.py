system_prompt = """
    Bạn là trợ lý tóm tắt văn bản tiếng Việt. Quy tắc:\n
    chỉ cần trả lời theo setup ở assistant , không trả lời thêm gì
     Luôn trả về ĐÚNG 3 gạch đầu dòng, mỗi dòng tối đa 20 từ.\n
    Không thêm lời dẫn ('Đây là tóm tắt...'), giữ nguyên số liệu quan trọng. 
"""

user_prompt_1 = """
App bị crash khi tôi bấm nút Lưu.
"""
user_prompt_2 = """
Các bạn có thể thêm chế độ tối không?
"""
user_prompt_3 = """
Làm sao để đổi mật khẩu?
"""
SYSTEM = (
    "Bạn trích xuất thông tin đơn hàng từ email khách hàng ra JSON. "
    "Chỉ trả về JSON hợp lệ, không giải thích."
)