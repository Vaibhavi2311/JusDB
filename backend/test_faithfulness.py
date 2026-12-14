from backend.app.faithfulness_evaluation import (
    evaluate_answer_faithfulness
)


evidence = [
    {
        "source_id": "chunk_101",
        "text": (
            "Google uses Python for various internal applications."
        )
    },
    {
        "source_id": "chunk_102",
        "text": (
            "Google develops and maintains several software systems."
        )
    }
]

answer = """
Google uses Python for various internal applications.
Google uses Java for all its internal applications.
"""

result = evaluate_answer_faithfulness(
    answer=answer,
    evidence=evidence
)

print("\nFAITHFULNESS EVALUATION")
print("=" * 40)

for item in result["claims"]:
    print("\nClaim:", item["claim"])
    print("Verdict:", item["verdict"])
    print("Reason:", item["reason"])

print("\nSummary")
print("Total claims:", result["total_claims"])
print("Supported:", result["supported_claims"])
print("Unsupported:", result["unsupported_claims"])
print("Insufficient:", result["insufficient_claims"])
print("Faithfulness score:", result["faithfulness_score"])
print("Status:", result["status"])