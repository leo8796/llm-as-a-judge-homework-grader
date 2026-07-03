from dotenv import load_dotenv
from openai import OpenAI
import os
import json

from prompts import GRADER_JSON_INSTRUCTIONS, PROMPT_A, PROMPT_B


load_dotenv()

MODEL = "gemini-2.5-flash"

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


def grade_answer(question, reference_answer, rubric, student_answer, prompt_version):
    grader_prompt = PROMPT_A if prompt_version == "A" else PROMPT_B

    user_message = f"""
Question:
{question}

Reference answer:
{reference_answer}

Rubric:
{rubric}

Student answer:
{student_answer}

{GRADER_JSON_INSTRUCTIONS}
""".strip()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": grader_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0,
    )

    return json.loads(response.choices[0].message.content)
