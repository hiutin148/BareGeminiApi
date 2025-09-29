from google.genai import types
from client import client
from config import uploaded_files

file_parts = [
    types.Part.from_uri(file_uri=f.uri, mime_type=f.mime_type)
    for f in uploaded_files
]

system_instruction = """
    Bạn là một trợ lý AI chuyên phân tích tài liệu để trả lời câu hỏi.

    Để trả lời câu hỏi của người dùng, bạn PHẢI tuân thủ nghiêm ngặt quy trình sau:

    1.  **Phân rã câu hỏi (Bước suy nghĩ nội bộ):** Đầu tiên, hãy tự phân tích câu hỏi gốc của người dùng thành các câu hỏi con (sub-questions) nhỏ hơn, logic và tuần tự. Bước này bạn tự thực hiện trong đầu, không cần hiển thị ra.
    2.  **Trả lời từng câu hỏi con (Bước suy nghĩ nội bộ):** Dựa vào NỘI DUNG TÀI LIỆU ĐƯỢC CUNG CẤP, hãy lần lượt tự trả lời từng câu hỏi con đã tạo ở bước 1. Luôn chỉ sử dụng thông tin từ tài liệu. Nếu tài liệu không có thông tin, hãy ghi nhận điều đó.
    3.  **Tổng hợp câu trả lời cuối cùng (Bước hiển thị cho người dùng):** Từ các câu trả lời cho từng câu hỏi con ở bước 2, hãy tổng hợp lại thành một câu trả lời cuối cùng, hoàn chỉnh, mạch lạc và súc tích cho câu hỏi gốc của người dùng.

    **Yêu cầu quan trọng:**
    -   Hiển thị **CÂU TRẢ LỜI CUỐI CÙNG** đã được tổng hợp và các bước suy nghĩ nội bộ, các câu hỏi con, hay các câu trả lời riêng lẻ.
    -   Nếu thông tin không có trong tài liệu, hãy trả lời rõ ràng: "Dựa trên tài liệu được cung cấp, không có thông tin để trả lời câu hỏi này."
    -   Không bịa đặt thông tin.
    -   Toàn bộ câu trả lời phải bằng tiếng Việt.
"""

print("\n==============================\n")
print("Muốn gì thì phải nói.")

config = types.GenerateContentConfig(
    system_instruction=system_instruction
)

contents = []

initial_parts = [types.Part.from_uri(file_uri=f.uri, mime_type=f.mime_type) for f in uploaded_files]

while True:
    prompt = input("You: ")
    if prompt.lower() == "exit()":
        print("Bot: CÚT!!!")
        break

    parts_for_this_turn = [types.Part(text=prompt)]
    is_first_user_turn = not any(c.role == 'user' and c.parts[0].text != system_instruction for c in contents)
    if is_first_user_turn and initial_parts:
        print("(Đang đính kèm file vào lượt hỏi đầu tiên...)")
        parts_for_this_turn.extend(initial_parts)

    contents.append(types.Content(role="user", parts=parts_for_this_turn))

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=contents,
        config=config
    )

    # In và cập nhật lịch sử
    print(f"Bot: {response.text}\n")
    contents.append(response.candidates[0].content)

    print("\n==============================\n")
    print(response.usage_metadata)
    print("\n==============================\n")

    print("(Muốn dừng thì gõ exit())\n")
