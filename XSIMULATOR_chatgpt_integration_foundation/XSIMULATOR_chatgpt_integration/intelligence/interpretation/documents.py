from pydantic import BaseModel, Field


class ExtractedFact(BaseModel):
    field: str
    value: str
    unit: str | None = None
    source_file_id: str
    page: int | None = None
    section: str | None = None
    confidence: float = Field(ge=0.0, le=1.0)
    review_required: bool = True


class DocumentInterpretation(BaseModel):
    facts: list[ExtractedFact] = Field(default_factory=list)
    summary: str
    limitations: list[str] = Field(default_factory=list)
    status: str = "partial"


def interpret_plain_text(*, text: str, source_file_id: str) -> DocumentInterpretation:
    \"\"\"Honest baseline: preserve text as a source excerpt; do not invent extracted facts.\"\"\"
    if not text.strip():
        return DocumentInterpretation(
            summary="No extractable text was supplied.",
            limitations=["The input was empty."],
            status="needs_review",
        )
    excerpt = " ".join(text.split())[:1200]
    return DocumentInterpretation(
        facts=[],
        summary=f"Text received for review: {excerpt}",
        limitations=[
            "This baseline does not perform OCR, table extraction or semantic fact extraction.",
            "No engineering parameters have been promoted to authoritative specifications.",
            f"Source reference: {source_file_id}",
        ],
        status="needs_review",
    )
