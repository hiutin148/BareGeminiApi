from client import client
from config import model, cache
import tools
from google.genai import types

print("\n==============================\n")
print("Muốn gì thì phải nói.")
config = types.GenerateContentConfig(
    tools=[
        tools.generate_sub_questions,
        tools.validate_sub_questions,
        tools.answer_sub_questions,
        tools.synthesize_answers
    ],
    tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(
            mode=types.FunctionCallingConfigMode.ANY
        )
    ),
    cached_content=cache.name
)
while True:
    prompt = input()
    if prompt == "exit()":
        print("CÚT!!!")
        break

    response = client.models.generate_content(
        model=model,
        config=config,
    )
    print(f"Response: {response}\n\n")
    print(response.text)
    print("\n==============================\n")
    print("(Muốn dừng thì gõ exit())\n")

