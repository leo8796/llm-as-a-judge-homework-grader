import csv
import json
from pathlib import Path

from grader import grade_answer
from judge import judge_grading
from trulens_tracking import run_with_trulens


SMALL_TEST_MODE = False

BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "eval_dataset.json"
RESULTS_DIR = BASE_DIR / "results"
DETAILED_CSV = RESULTS_DIR / "detailed_prompt_results.csv"
SUMMARY_CSV = RESULTS_DIR / "prompt_summary.csv"
CONCLUSION_MD = RESULTS_DIR / "conclusion.md"


def average(values):
    return round(sum(values) / len(values), 2) if values else ""


def main():
    with DATA_PATH.open("r", encoding="utf-8") as data_file:
        examples = json.load(data_file)

    if SMALL_TEST_MODE:
        examples = examples[:3]

    print(f"Loaded {len(examples)} cases")

    rows = []

    for case_data in examples:
        for prompt_version in "AB":
            print(f"Running {case_data['case_id']} Prompt {prompt_version}")

            try:
                result = run_with_trulens(
                    case_data,
                    prompt_version,
                    grade_answer,
                    judge_grading,
                )
                grader_result = result["grader_result"]
                judge_result = result["judge_result"]

                rows.append(
                    {
                        "case_id": case_data["case_id"],
                        "case_description": case_data["case_description"],
                        "prompt_version": prompt_version,
                        "grader_total_score": grader_result.get("total_score", ""),
                        "grader_max_score": grader_result.get("max_score", ""),
                        "grader_feedback": grader_result.get("feedback", ""),
                        "judge_grading_accuracy": judge_result.get(
                            "grading_accuracy", ""
                        ),
                        "judge_rubric_adherence": judge_result.get(
                            "rubric_adherence", ""
                        ),
                        "judge_feedback_helpfulness": judge_result.get(
                            "feedback_helpfulness", ""
                        ),
                        "judge_tone": judge_result.get("tone", ""),
                        "judge_overall_score": judge_result.get("overall_score", ""),
                        "judge_is_grading_reasonable": judge_result.get(
                            "is_grading_reasonable", ""
                        ),
                        "judge_issues_found": json.dumps(
                            judge_result.get("issues_found", [])
                        ),
                        "judge_explanation": judge_result.get("explanation", ""),
                        "error": "",
                    }
                )
            except Exception as error:
                rows.append(
                    {
                        "case_id": case_data["case_id"],
                        "case_description": case_data["case_description"],
                        "prompt_version": prompt_version,
                        "grader_total_score": "",
                        "grader_max_score": "",
                        "grader_feedback": "",
                        "judge_grading_accuracy": "",
                        "judge_rubric_adherence": "",
                        "judge_feedback_helpfulness": "",
                        "judge_tone": "",
                        "judge_overall_score": "",
                        "judge_is_grading_reasonable": "",
                        "judge_issues_found": "",
                        "judge_explanation": "",
                        "error": str(error),
                    }
                )

    RESULTS_DIR.mkdir(exist_ok=True)

    with DETAILED_CSV.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("Saved detailed CSV")

    metrics = [
        "grading_accuracy",
        "rubric_adherence",
        "feedback_helpfulness",
        "tone",
        "overall_score",
    ]

    summary_rows = []

    for prompt_version in "AB":
        prompt_rows = [row for row in rows if row["prompt_version"] == prompt_version]
        successful_rows = [row for row in prompt_rows if row["error"] == ""]

        summary_row = {
            "prompt_version": prompt_version,
            "num_cases": len(prompt_rows),
            "successful_cases": len(successful_rows),
        }

        for metric in metrics:
            summary_row[f"avg_{metric}"] = average(
                [float(row[f"judge_{metric}"]) for row in successful_rows]
            )

        summary_rows.append(summary_row)

    with SUMMARY_CSV.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=summary_rows[0].keys())
        writer.writeheader()
        writer.writerows(summary_rows)

    print("Saved summary CSV")

    prompt_a_score = summary_rows[0]["avg_overall_score"]
    prompt_b_score = summary_rows[1]["avg_overall_score"]

    if not prompt_a_score or not prompt_b_score:
        conclusion = """# Prompt Comparison Conclusion

## Winner
The result is inconclusive because at least one prompt had no successful Judge scores.

## Evidence
- Prompt A average overall score: unavailable
- Prompt B average overall score: unavailable

## Interpretation
Check detailed_prompt_results.csv for the API or JSON error.
"""
    elif abs(prompt_a_score - prompt_b_score) < 0.10:
        difference = abs(prompt_a_score - prompt_b_score)

        conclusion = f"""# Prompt Comparison Conclusion

## Winner
No meaningful difference was found.

## Evidence
- Prompt A average overall score: {prompt_a_score:.2f} / 5
- Prompt B average overall score: {prompt_b_score:.2f} / 5
- Difference: {difference:.2f} points

## Interpretation
The numerical difference is too small to claim a meaningful practical advantage on this small dataset.
"""
    else:
        winner = "A" if prompt_a_score > prompt_b_score else "B"
        difference = abs(prompt_a_score - prompt_b_score)

        conclusion = f"""# Prompt Comparison Conclusion

## Winner
Prompt {winner} performed better overall.

## Evidence
- Prompt A average overall score: {prompt_a_score:.2f} / 5
- Prompt B average overall score: {prompt_b_score:.2f} / 5
- Difference: {difference:.2f} points

## Interpretation
Prompt {winner} had the higher average Judge overall score in this run.
"""

    with CONCLUSION_MD.open("w", encoding="utf-8") as conclusion_file:
        conclusion_file.write(conclusion)

    print("Saved conclusion")


if __name__ == "__main__":
    main()
