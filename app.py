import json

import gradio as gr

from grader import grade_answer
from judge import judge_grading


def grade_and_judge(question, reference_answer, rubric, student_answer, prompt_version):
    try:
        grader_result = grade_answer(
            question,
            reference_answer,
            rubric,
            student_answer,
            prompt_version,
        )
        judge_result = judge_grading(
            question,
            reference_answer,
            rubric,
            student_answer,
            grader_result,
        )

        return (
            json.dumps(grader_result, indent=2),
            json.dumps(judge_result, indent=2),
        )
    except Exception as error:
        return f"Error: {error}", ""


with gr.Blocks(title="Homework Grader") as demo:
    gr.Markdown("# Homework Grader")

    question = gr.Textbox(label="Question", lines=2)
    reference_answer = gr.Textbox(label="Reference Answer", lines=4)
    rubric = gr.Textbox(label="Rubric", lines=5)
    student_answer = gr.Textbox(label="Student Answer", lines=5)
    prompt_version = gr.Dropdown(["A", "B"], value="A", label="Prompt Version")

    grade_button = gr.Button("Grade Answer")

    grader_output = gr.Textbox(label="Grader Result", lines=12)
    judge_output = gr.Textbox(label="Judge Result", lines=12)

    grade_button.click(
        grade_and_judge,
        [question, reference_answer, rubric, student_answer, prompt_version],
        [grader_output, judge_output],
    )


if __name__ == "__main__":
    demo.launch()
