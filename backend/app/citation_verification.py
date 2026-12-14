from typing import Any


CHUNK_ID_FIELDS = (
    "chunk_id",
    "source_chunk_id",
    "evidence_chunk_id"
)

TEXT_FIELDS = (
    "text",
    "content",
    "evidence_sentence"
)

DOCUMENT_FIELDS = (
    "document_name",
    "filename",
    "document"
)

PAGE_FIELDS = (
    "page",
    "page_number"
)


def get_value(item: Any, field: str):
    """Read a field from either a dictionary or an object."""

    if isinstance(item, dict):
        return item.get(field)

    return getattr(item, field, None)


def collect_evidence(data: Any, evidence=None):
    """
    Recursively collect evidence items from retrieval results.
    Supports dictionaries, lists and Pydantic-style objects.
    """

    if evidence is None:
        evidence = {}

    if isinstance(data, list):
        for item in data:
            collect_evidence(item, evidence)

        return evidence

    if isinstance(data, tuple):
        for item in data:
            collect_evidence(item, evidence)

        return evidence

    if not isinstance(data, dict) and not hasattr(data, "__dict__"):
        return evidence

    chunk_id = None

    for field in CHUNK_ID_FIELDS:
        value = get_value(data, field)

        if value:
            chunk_id = str(value)
            break

    if chunk_id:
        text = ""

        for field in TEXT_FIELDS:
            value = get_value(data, field)

            if isinstance(value, str) and value.strip():
                text = value.strip()
                break

        document = None

        for field in DOCUMENT_FIELDS:
            value = get_value(data, field)

            if isinstance(value, str) and value.strip():
                document = value.strip()
                break

        page = None

        for field in PAGE_FIELDS:
            value = get_value(data, field)

            if value is not None:
                page = value
                break

        # Keep the first useful evidence record for each chunk.
        if chunk_id not in evidence or (
            not evidence[chunk_id]["text"] and text
        ):
            evidence[chunk_id] = {
                "source_id": chunk_id,
                "text": text,
                "document": document,
                "page": page
            }

    if isinstance(data, dict):
        for value in data.values():
            collect_evidence(value, evidence)

    elif hasattr(data, "__dict__"):
        for value in vars(data).values():
            collect_evidence(value, evidence)

    return evidence


def verify_citations(generated_sources, retrieval_data):
    """
    Keep only citation IDs that exist in retrieved evidence.
    Return verified evidence and rejected IDs.
    """

    evidence_index = collect_evidence(retrieval_data)

    verified = []
    rejected = []

    for source in generated_sources or []:

        if isinstance(source, dict):
            source_id = (
                source.get("source_id")
                or source.get("chunk_id")
                or source.get("evidence_chunk_id")
            )
        else:
            source_id = source

        if not source_id:
            rejected.append(str(source))
            continue

        source_id = str(source_id)

        if source_id in evidence_index:
            verified.append(evidence_index[source_id])
        else:
            rejected.append(source_id)

    # Remove duplicate citations.
    unique_verified = {
        item["source_id"]: item for item in verified
    }

    return {
        "citations": list(unique_verified.values()),
        "verified_source_count": len(unique_verified),
        "rejected_sources": list(dict.fromkeys(rejected)),
        "verification_status": (
            "verified" if unique_verified else "no_verified_sources"
        )
    }