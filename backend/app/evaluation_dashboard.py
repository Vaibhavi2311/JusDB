import json
from pathlib import Path
from datetime import datetime, timezone
from threading import Lock


RESULTS_FILE = (
    Path(__file__).resolve().parents[2]
    / "evaluation_results.jsonl"
)

file_lock = Lock()


def save_evaluation(result: dict):
    """Save one evaluation result as a JSON Lines record."""

    RESULTS_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with file_lock:
        with RESULTS_FILE.open(
            "a",
            encoding="utf-8"
        ) as file:
            file.write(
                json.dumps(result, ensure_ascii=False) + "\n"
            )


def load_evaluations() -> list:
    """Load all saved evaluation records."""

    if not RESULTS_FILE.exists():
        return []

    records = []

    with file_lock:
        with RESULTS_FILE.open(
            "r",
            encoding="utf-8"
        ) as file:
            for line in file:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    continue

    return records


def get_evaluation_summary() -> dict:
    """Calculate dashboard statistics."""

    records = load_evaluations()

    if not records:
        return {
            "total_questions": 0,
            "average_faithfulness": 0,
            "supported_claims": 0,
            "unsupported_claims": 0,
            "insufficient_claims": 0,
            "average_latency_ms": 0,
            "history": []
        }

    total = len(records)

    average_faithfulness = sum(
        item.get("faithfulness_score", 0)
        for item in records
    ) / total

    average_latency = sum(
        item.get("latency_ms", 0)
        for item in records
    ) / total

    return {
        "total_questions": total,
        "average_faithfulness": round(
            average_faithfulness, 2
        ),
        "supported_claims": sum(
            item.get("supported_claims", 0)
            for item in records
        ),
        "unsupported_claims": sum(
            item.get("unsupported_claims", 0)
            for item in records
        ),
        "insufficient_claims": sum(
            item.get("insufficient_claims", 0)
            for item in records
        ),
        "average_latency_ms": round(
            average_latency, 2
        ),
        "history": records[-50:][::-1]
    }