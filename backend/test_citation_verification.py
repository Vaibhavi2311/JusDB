from backend.app.citation_verification import verify_citations


retrieved_data = {
    "vector_results": [
        {
            "chunk_id": "chunk_101",
            "text": "Google uses Python for various applications.",
            "document_name": "technology.pdf",
            "page_number": 3
        },
        {
            "chunk_id": "chunk_102",
            "text": "Google uses distributed computing systems.",
            "document_name": "architecture.pdf",
            "page_number": 5
        }
    ]
}

generated_sources = [
    "chunk_101",
    "chunk_999"
]

result = verify_citations(
    generated_sources,
    retrieved_data
)

print("\nCITATION VERIFICATION RESULT")
print(result)

assert result["verified_source_count"] == 1
assert result["rejected_sources"] == ["chunk_999"]

print("\nAll citation verification tests passed!")