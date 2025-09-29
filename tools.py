import json
from google import genai
from google.genai import types
from config import model, cache

from client import client

generate_sub_questions_declaration = {
    "name": "generate_sub_questions",
    "description": "Phân tích câu hỏi phức tạp thành các sub-questions rõ ràng, tuần tự cần trả lời.",
    "parameters": {
        "type": "object",
        "properties": {
            "parent_question": {
                "type": "string",
                "description": "Câu hỏi gốc phức tạp cần tách thành các câu hỏi nhỏ."
            }
        },
        "required": ["parent_question"]
    }
}
def generate_sub_questions(parent_question: str) -> dict:
    """Generate clear, sequential sub-questions from a complex parent question.

    Args:
        parent_question (str): The original complex question.

    Returns:
        list[str]: A list of sub-questions derived from the parent question.
    """
    system_instruction = """
        Bạn là một trợ lý AI chuyên phân tích câu hỏi phức tạp thành các câu hỏi con nhỏ hơn.
    
        Nhiệm vụ của bạn:
        1. Đọc kỹ câu hỏi gốc do người dùng cung cấp.
        2. Phân tích và tách câu hỏi gốc thành các câu hỏi con (sub-questions) rõ ràng, tuần tự, 
           giúp trả lời từng bước để giải quyết toàn bộ câu hỏi gốc.
        3. Các câu hỏi con cần:
           - Ngắn gọn, dễ hiểu, viết bằng tiếng Việt.
           - Sắp xếp theo trình tự hợp lý (bước nào cần trước thì đưa trước).
        4. Không thêm thông tin ngoài lề hoặc bịa đặt.
        5. Luôn trả về kết quả theo cấu trúc JSON sau:
    
        {
          "parent_question": "<câu hỏi gốc>",
          "sub_questions": [
            "<sub-question 1>",
            "<sub-question 2>",
            "...",
            "<sub-question n>"
          ]
        }
    """
    print("Tool call: generate_sub_questions")

    config = types.GenerateContentConfig(
        system_instruction=system_instruction
    )
    response = client.models.generate_content(
        model=model,
        config=types.GenerateContentConfig(cached_content=cache.name),
        contents=[f"Câu hỏi gốc: {parent_question}"],
    )
    json_text = response.text
    try:
        result = json.loads(json_text)
    except json.JSONDecodeError:
        start = json_text.find("{")
        end = json_text.rfind("}") + 1
        result = json.loads(json_text[start:end])
    print(result)
    return result

validate_sub_questions_declaration = {
    "name": "validate_sub_questions",
    "description": "Kiểm tra danh sách sub-questions. Nếu hợp lý thì xác nhận. Nếu không hợp lý thì hãy tự động gọi lại tool generate_sub_questions để sinh mới.",
    "parameters": {
        "type": "object",
        "properties": {
            "sub_questions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Danh sách sub-questions đã sinh ra."
            },
            "parent_question": {
                "type": "string",
                "description": "Câu hỏi gốc phức tạp cần phân tích."
            }
        },
        "required": ["sub_questions", "parent_question"]
    }
}

def validate_sub_questions(sub_questions: list[str], parent_question: str) -> dict:
    """Validate sub-questions against the parent question.
    Agent đầu não sẽ quyết định có cần gọi lại generate_sub_questions nếu invalid.

    Args:
        sub_questions (list[str]): Candidate sub-questions.
        parent_question (str): The original complex question.

    Returns:
        dict: {
            "parent_question": str,
            "validated_sub_questions": list[str],
            "is_valid": bool,
            "notes": str
        }
    """
    system_instruction = """
    Bạn là một trợ lý AI chuyên kiểm tra danh sách sub-questions.

    Nhiệm vụ:
    1. Đọc kỹ câu hỏi gốc và danh sách sub-questions được cung cấp.
    2. Đánh giá mức độ hợp lý:
       - Có liên quan trực tiếp tới câu hỏi gốc không?
       - Có trùng lặp hoặc sai logic không?
       - Thứ tự sắp xếp có hợp lý không?
    3. Nếu hợp lý: 
       - Đánh dấu "is_valid": true
       - Giữ nguyên hoặc tinh chỉnh nhẹ sub-questions.
    4. Nếu không hợp lý: 
       - Đánh dấu "is_valid": false
       - Có thể gợi ý tinh chỉnh sơ bộ.
       - Agent đầu não sẽ quyết định gọi lại generate_sub_questions.
    5. Luôn trả về JSON với format:

    {
      "parent_question": "<câu hỏi gốc>",
      "validated_sub_questions": [
        "<sub-question 1>",
        "<sub-question 2>",
        "...",
        "<sub-question n>"
      ],
      "is_valid": true/false,
      "notes": "<nhận xét ngắn gọn>"
    }
    """
    print("Tool call: validate_sub_questions")

    config = genai.types.GenerateContentConfig(system_instruction=system_instruction)

    response = client.models.generate_content(
        model=model,
        config=types.GenerateContentConfig(cached_content=cache.name),
        contents=[
            f"Câu hỏi gốc: {parent_question}",
            f"Danh sách sub-questions: {sub_questions}"
        ],
    )

    json_text = response.candidates[0].content.parts[0].text

    try:
        result = json.loads(json_text)
    except json.JSONDecodeError:
        start = json_text.find("{")
        end = json_text.rfind("}") + 1
        result = json.loads(json_text[start:end])
    print(result)

    return result

# Answer the subquestions
answer_sub_questions_declaration = {
    "name": "answer_sub_questions",
    "description": "Trả lời lần lượt các sub-questions để hỗ trợ giải quyết câu hỏi gốc.",
    "parameters": {
        "type": "object",
        "properties": {
            "sub_questions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Danh sách sub-questions cần trả lời."
            }
        },
        "required": ["sub_questions"]
    }
}


def answer_sub_questions(sub_questions: list[str]) -> dict:
    """
    Answer each sub-question independently using Gemini API + sale docs.

    Args:
        sub_questions (list[str]): List of sub-questions.

    Returns:
        dict: {
            "answers": list[str]
        }
    """
    print("Tool call: answer_sub_questions")
    answers = []
    for q in sub_questions:
        response = client.models.generate_content(
            model=model,
            config=types.GenerateContentConfig(cached_content=cache.name),
            contents=[
                types.Content(role="user", parts=[types.Part(text=q)])
            ]
        )
        answers.append(response.text.strip())
    print(answers)

    return {"answers": answers}


# Synthesize the answer
synthesize_answers_declaration = {
    "name": "synthesize_answers",
    "description": "Tổng hợp các câu trả lời từ sub-questions thành một câu trả lời hoàn chỉnh cho câu hỏi gốc.",
    "parameters": {
        "type": "object",
        "properties": {
            "parent_question": {
                "type": "string",
                "description": "Câu hỏi gốc phức tạp cần trả lời."
            },
            "sub_questions": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Danh sách sub-questions đã dùng để phân tích câu hỏi."
            },
            "answers": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Danh sách câu trả lời cho từng sub-question, cùng thứ tự."
            }
        },
        "required": ["parent_question", "sub_questions", "answers"]
    }
}

def synthesize_answers(parent_question: str, sub_questions: list[str], answers: list[str]) -> dict:
    """
    Synthesize multiple sub-answers into a single comprehensive answer.

    Args:
        parent_question (str): The original complex question.
        sub_questions (list[str]): List of sub-questions.
        answers (list[str]): Answers for each sub-question.

    Returns:
        dict: {
            "parent_question": str,
            "final_answer": str
        }
    """
    print("Tool call: synthesize_answers")
    qa_pairs = "\n".join([f"- {q}\n  → {a}" for q, a in zip(sub_questions, answers)])
    response = client.models.generate_content(
        model=model,
        config=types.GenerateContentConfig(cached_content=cache.name),
        contents=[
            types.Content(role="user", parts=[
                types.Part(
                    text=f"Câu hỏi gốc: {parent_question}\n\nCác sub-questions và câu trả lời:\n{qa_pairs}\n\nHãy tổng hợp thành một câu trả lời cuối cùng, rõ ràng, mạch lạc.")
            ])
        ]
    )

    return {
        "parent_question": parent_question,
        "final_answer": response.text.strip()
    }


