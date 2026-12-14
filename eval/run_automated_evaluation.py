
import json
import sys
import time
from pathlib import Path

# Add project root to Python path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.graphrag_pipeline import ask_graphrag
from backend.app.evaluation_dashboard import save_evaluation


DATASET = ROOT / "eval" / "questions.jsonl"
RESULTS = ROOT / "eval" / "results.json"


def load_questions():
    questions = []

    with open(DATASET, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                questions.append(json.loads(line))
            except json.JSONDecodeError as error:
                print(f"Invalid JSON at line {line_number}: {error}")

    return questions


def extract_faithfulness(result):
    """
    Adapt this function to your actual pipeline response.
    """

    faithfulness = result.get("faithfulness", {})

    if isinstance(faithfulness, dict):
        score = faithfulness.get("score", 0)
        claims = faithfulness.get("claims", [])
    else:
        score = 0
        claims = []

    return score, claims


def run_evaluation():

    questions = load_questions()

    if not questions:
        print("No questions found in dataset.")
        return

    all_results = []

    print(f"\nRunning evaluation for {len(questions)} questions...\n")

    for index, item in enumerate(questions, start=1):

        question = item["question"]

        print(f"[{index}/{len(questions)}] {question}")

        start_time = time.perf_counter()

        try:
            result = ask_graphrag(question)

            latency = round(
                time.perf_counter() - start_time, 2
            )

            if not isinstance(result, dict):
                raise TypeError(
                    "ask_graphrag() must return a dictionary"
                )

            answer = result.get("answer", "")

            score, claims = extract_faithfulness(result)

            supported = sum(
                1 for claim in claims
                if claim.get("verdict") == "supported"
            )

            unsupported = sum(
                1 for claim in claims
                if claim.get("verdict") == "unsupported"
            )

            insufficient = sum(
                1 for claim in claims
                if claim.get("verdict") == "insufficient"
            )

            record = {
                "question": question,
                "expected_answer": item.get("expected_answer", ""),
                "generated_answer": answer,
                "faithfulness_score": score,
                "supported_claims": supported,
                "unsupported_claims": unsupported,
                "insufficient_claims": insufficient,
                "latency_seconds": latency,
                "status": "success"
            }

            # Save in the dashboard history
            save_evaluation({
                "question": question,
                "faithfulness_score": score,
                "supported_claims": supported,
                "unsupported_claims": unsupported,
                "insufficient_claims": insufficient,
                "latency_seconds": latency
            })

            all_results.append(record)

            print(f"Faithfulness: {score}%")
            print(f"Latency: {latency}s\n")

        except Exception as error:

            print(f"Error: {error}\n")

            all_results.append({
                "question": question,
                "status": "failed",
                "error": str(error)
            })

    RESULTS.parent.mkdir(parents=True, exist_ok=True)

    with open(RESULTS, "w", encoding="utf-8") as file:
        json.dump(
            all_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    successful = [
        item for item in all_results
        if item.get("status") == "success"
    ]

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total questions: {len(questions)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(questions) - len(successful)}")

    if successful:
        average = sum(
            item["faithfulness_score"]
            for item in successful
        ) / len(successful)

        print(f"Average faithfulness: {average:.2f}%")

    print(f"\nResults saved to: {RESULTS}")


if __name__ == "__main__":
    run_evaluation()
