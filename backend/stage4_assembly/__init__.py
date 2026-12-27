"""Stage 4: Multi-subject mock paper assembly, PDF export, and mobile JSON bundles."""

from backend.stage4_assembly.assembler import AssembledPaper, AssembledSlot, assemble_mock_paper
from backend.stage4_assembly.blueprint import (
    PHYSICS_EXAM_META,
    PHYSICS_SECTIONS,
    SUBJECT_BLUEPRINTS,
    SectionSpec,
    get_blueprint,
)
from backend.stage4_assembly.mobile_exporter import export_mobile_bundle, export_subjects_index
from backend.stage4_assembly.pdf_exporter import export_mock_paper_pdf

__all__ = [
    "AssembledPaper",
    "AssembledSlot",
    "PHYSICS_EXAM_META",
    "PHYSICS_SECTIONS",
    "SUBJECT_BLUEPRINTS",
    "SectionSpec",
    "assemble_mock_paper",
    "export_mobile_bundle",
    "export_mock_paper_pdf",
    "export_subjects_index",
    "get_blueprint",
]
