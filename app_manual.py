from google.genai.types import File

from tools import generate_sub_questions, validate_sub_questions, answer_sub_questions, synthesize_answers
from config import uploaded_files

def agent_pipeline(parent_question: str, files: list[File]):
    # 1. Tạo sub-questions
    subq_result = generate_sub_questions(parent_question)
    sub_questions = subq_result["sub_questions"]

    # 2. Validate sub-questions
    validation = validate_sub_questions(sub_questions, question)
    if not validation["is_valid"]:
        print("→ Sub-questions không hợp lệ, sinh lại...")
        subq_result = generate_sub_questions(question)
        sub_questions = subq_result["sub_questions"]

    # 3. Trả lời từng sub-question
    answer_result = answer_sub_questions(sub_questions, files)
    answers = answer_result["answers"]

    # 4. Tổng hợp final answer
    synth_result = synthesize_answers(question, sub_questions, answers, files)

    return synth_result["final_answer"]

while True:
    question = input("Nhập câu hỏi: ")
    if question == "exit()":
        break

    final_answer = agent_pipeline(question, uploaded_files)
    print("\n✅ Câu trả lời cuối cùng:\n", final_answer)
