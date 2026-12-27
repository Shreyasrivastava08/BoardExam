"""Stage 3: Sentence-BERT clustering, 2027 probability scoring, and gap-filling."""

from backend.stage3_scoring.embedder import build_embeddings, cluster_question_texts
from backend.stage3_scoring.exporter import export_clusters
from backend.stage3_scoring.gap_filler import find_underrepresented_units, generate_gap_questions
from backend.stage3_scoring.scorer import UNIT_WEIGHTAGE, classify_tier, score_cluster

__all__ = [
    "UNIT_WEIGHTAGE",
    "build_embeddings",
    "classify_tier",
    "cluster_question_texts",
    "export_clusters",
    "find_underrepresented_units",
    "generate_gap_questions",
    "score_cluster",
]
