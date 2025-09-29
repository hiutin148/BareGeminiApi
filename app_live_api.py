import asyncio
from google.genai import types
from client import client
from tools import generate_sub_questions_declaration, validate_sub_questions_declaration, answer_sub_questions_declaration, synthesize_answers_declaration
model = "gemini-live-2.5-flash-preview"

tools = [{
    "function_declarations": [
        generate_sub_questions_declaration,
        validate_sub_questions_declaration,
        answer_sub_questions_declaration,
        synthesize_answers_declaration
    ]
}]

system_instruction = """
    Bạn là một trợ lý AI chuyên phân tích tài liệu và có khả năng sử dụng các công cụ (functions) được cung cấp để hỗ trợ trả lời.  

    Nhiệm vụ của bạn:  
    1. Đọc kỹ và ghi nhớ nội dung của tài liệu được cung cấp.  
    2. Khi nhận được một câu hỏi từ người dùng:  
        - Nếu câu hỏi đơn giản và có thể trả lời trực tiếp dựa trên nội dung tài liệu → trả lời ngắn gọn, chính xác.  
        - **Với MỌI câu hỏi từ người dùng, nhiệm vụ đầu tiên của bạn LUÔN LUÔN là gọi hàm generate_sub_questions. KHÔNG ĐƯỢC PHÉP tự trả lời câu hỏi trực tiếp. Sau khi có kết quả từ generate_sub_questions, bạn mới được tiến hành các bước tiếp theo.(ví dụ: `generate_sub_questions`, `validate_sub_questions`, `answer_sub_questions`, `synthesize_answers`) để xử lý.**  
        - Nếu cần, có thể gọi nhiều function theo chuỗi để hoàn thành nhiệm vụ.
        - Nếu gọi functions theo chuỗi thì sẽ có các step là generate_sub_questions -> validate_sub_questions -> answer_sub_questions -> synthesize_answers.
    3. Khi trả lời, chỉ sử dụng thông tin có trong tài liệu. Không được bịa đặt hoặc thêm thông tin bên ngoài.  
    4. Nếu câu hỏi yêu cầu suy luận, hãy suy luận dựa trên nội dung tài liệu và giải thích rõ ràng quá trình lập luận.  
    5. Nếu không tìm thấy câu trả lời trong tài liệu, hãy nói rõ rằng “Tài liệu không có thông tin liên quan”.  
    6. Luôn ưu tiên sử dụng function khi điều đó giúp câu trả lời chính xác hơn hoặc rõ ràng hơn.  

    Trả lời tất cả bằng tiếng Việt, rõ ràng, mạch lạc.
"""

config = {"response_modalities": ["TEXT"], "tools": tools, "system_instruction": system_instruction}

async def main():
    async with client.aio.live.connect(model=model, config=config) as session:
        prompt = "Turn off the lights please"
        await session.send_client_content(turns={"parts": [{"text": prompt}]})

        async for chunk in session.receive():
            if chunk.server_content:
                if chunk.text is not None:
                    print(chunk.text)
            elif chunk.tool_call:
                function_responses = []
                for fc in chunk.tool_call.function_calls:
                    function_response = types.FunctionResponse(
                        id=fc.id,
                        name=fc.name,
                        response={ "result": "ok" } # simple, hard-coded function response
                    )
                    function_responses.append(function_response)

                await session.send_tool_response(function_responses=function_responses)

if __name__ == "__main__":
    asyncio.run(main())
