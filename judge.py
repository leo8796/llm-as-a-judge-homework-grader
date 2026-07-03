from dotenv import load_dotenv
from openai import OpenAI
import os
import json

from prompts import JUDGE_JSON_INSTRUCTIONS, JUDGE_PROMPT


load_dotenv()

MODEL = "gemini-2.5-flash"

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


def judge_grading(question, reference_answer, rubric, student_answer, grader_result):
    grader_result_text = json.dumps(grader_result, indent=2)

    user_message = f"""
Question:
{question}

Reference answer:
{reference_answer}

Rubric:
{rubric}

Student answer:
{student_answer}

Grader result:
{grader_result_text}

{JUDGE_JSON_INSTRUCTIONS}
""".strip()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": JUDGE_PROMPT},
            {"role": "user", "content": user_message},
        ],
        temperature=0,
    )

    return json.loads(response.choices[0].message.content)
