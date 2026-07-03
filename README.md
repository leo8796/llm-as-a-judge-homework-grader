# Phase 3 Homework Grader

This is a beginner-friendly LLM-as-a-Judge project.

The project does four things:

1. A Grader LLM grades a student answer with a rubric.
2. A Judge LLM evaluates whether the Grader result is fair.
3. `run_evaluation.py` compares Prompt A and Prompt B on a small dataset.
4. TruLens records the Grader -> Judge pipeline in `results/trulens.sqlite`.

## Files

```text
app.py                 Gradio demo
grader.py              Calls Gemini to grade one student answer
judge.py               Calls Gemini to judge the grading result
prompts.py             Stores Prompt A, Prompt B, and JSON instructions
run_evaluation.py      Runs the Prompt A vs Prompt B experiment
trulens_tracking.py    Records each Grader -> Judge run with TruLens
view_trulens.py        Opens the TruLens dashboard
data/eval_dataset.json Evaluation dataset
results/               CSV results, conclusion, and TruLens database
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env`:

```bash
cp .env.example .env
```

Fill in:

```text
GEMINI_API_KEY=your_real_key_here
```

The model is set directly in `grader.py` and `judge.py`:

```python
MODEL = "gemini-2.5-flash"
```

## Run The Demo

```bash
python app.py
```

The demo lets you enter:

- Question
- Reference Answer
- Rubric
- Student Answer
- Prompt Version

Then it shows the Grader JSON and Judge JSON.

## Run The Experiment

```bash
python run_evaluation.py
```

By default:

```python
SMALL_TEST_MODE = True
```

This runs only the first 3 cases, using both Prompt A and Prompt B.

To run all 10 cases, change it to:

```python
SMALL_TEST_MODE = False
```

## Outputs

The experiment writes:

```text
results/detailed_prompt_results.csv
results/prompt_summary.csv
results/conclusion.md
results/trulens.sqlite
```

`detailed_prompt_results.csv` has one row per case and prompt.

`prompt_summary.csv` has one row for Prompt A and one row for Prompt B.

`conclusion.md` states the winner or a tie based on Judge average scores.

## API Quota Note

For 10 cases, the full experiment makes about 40 Gemini API calls:

```text
10 cases x 2 prompts x 2 LLM calls = 40 calls
```

Use `SMALL_TEST_MODE = True` first.

## TruLens

TruLens records the pipeline:

```text
Grader LLM -> Judge LLM
```

Open the dashboard with:

```bash
python view_trulens.py
```
