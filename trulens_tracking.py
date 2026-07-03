import os

from trulens.apps.app import instrument
from trulens.core import TruSession
from trulens.core.database.connector.default import DefaultDBConnector


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join(BASE_DIR, "results")
TRULENS_DB_PATH = os.path.join(RESULTS_DIR, "trulens.sqlite")


class HomeworkGraderPipeline:
    def __init__(self, prompt_version, grade_function, judge_function):
        self.prompt_version = prompt_version
        self.grade_function = grade_function
        self.judge_function = judge_function

    @instrument
    def run(self, case_label, question, reference_answer, rubric, student_answer):
        grader_result = self.grade_function(
            question,
            reference_answer,
            rubric,
            student_answer,
            self.prompt_version,
        )
        judge_result = self.judge_function(
            question,
            reference_answer,
            rubric,
            student_answer,
            grader_result,
        )

        return {
            "case_label": case_label,
            "grader_result": grader_result,
            "judge_result": judge_result,
        }


def get_trulens_session():
    os.makedirs(RESULTS_DIR, exist_ok=True)
    database_url = f"sqlite:///{TRULENS_DB_PATH}"
    connector = DefaultDBConnector(database_url=database_url)
    return TruSession(connector=connector)


def run_with_trulens(case_data, prompt_version, grade_function, judge_function):
    case_label = f"{case_data['case_id']} | Prompt {prompt_version}"
    app_version = f"prompt_{prompt_version.lower()}"
    session = get_trulens_session()
    pipeline = HomeworkGraderPipeline(prompt_version, grade_function, judge_function)

    recorder = session.App(
        pipeline,
        app_name="HomeworkGrader",
        app_version=app_version,
        metadata={
            "case_id": case_data["case_id"],
            "prompt_version": prompt_version,
        },
    )

    with recorder:
        result = pipeline.run(
            case_label,
            case_data["question"],
            case_data["reference_answer"],
            case_data["rubric"],
            case_data["student_answer"],
        )

    session.force_flush()
    return result
