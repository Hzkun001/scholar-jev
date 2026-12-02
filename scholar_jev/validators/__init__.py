"""Deterministic zero-LLM academic validators for citations, claims, and thesis structure."""

from .citations import validate_citations
from .claims import validate_numeric_claims
from .thesis_consistency import validate_thesis_alignment

__all__ = [
    "validate_citations",
    "validate_numeric_claims",
    "validate_thesis_alignment",
]
